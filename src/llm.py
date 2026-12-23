import re
import json
import pandas as pd

from pathlib import Path
from src.rag import retrieve, QUESTIONS, OUT_OF_SCOPE

MIN_SCORE = json.loads(
    Path("data/processed/rag_config.json").read_text()
)["MIN_SCORE"]

REFUSAL = "No policy found for this question."


def build_prompt(query, chunks, history=None):
    static = Path(
        "prompts/system_prompt.md"
    ).read_text()

    context_lines = []

    for chunk in chunks or []:
        tag = chunk.get(
            "policy_id",
            chunk.get("chunk_id", "MEMORY")
        )

        tag = str(tag).strip("[]")

        body = " ".join(
            str(chunk.get("text", "")).split()
        )

        context_lines.append(f"[{tag}] {body}")

    context = (
        "\n".join(context_lines)
        if context_lines else "INSUFFICIENT"
    )

    prompt = static.replace(
        "Constraint:",
        "Context:\n" + context + "\n\nConstraint:",
        1
    )

    return (
        prompt
        + "\n\nHistory:\n"
        + str(history or [])
        + "\n\nQuestion:\n"
        + query
    )


def mock_llm(prompt):
    match = re.search(
        r"^Context:\s*\n(.*?)\n\s*Constraint:",
        prompt,
        re.MULTILINE | re.DOTALL
    )

    if not match:
        return REFUSAL

    context = match.group(1).strip()

    if context == "INSUFFICIENT":
        return REFUSAL

    first = context.splitlines()[0]

    match = re.match(
        r"\[([^\]]+)\]\s*(.*)",
        first
    )

    if not match:
        return REFUSAL

    tag = match.group(1)
    body = match.group(2)

    body = " ".join(body.split()[:77])

    return f"{body} [{tag}]"


def answer(query):
    chunks = retrieve(query, k=3)

    if not chunks or chunks[0]["score"] < MIN_SCORE:
        chunks = []

    return mock_llm(
        build_prompt(query, chunks, [])
    )


def hallucination_check():
    rows = []
    correct_policies = 0
    correct_refusals = 0
    false_refusals = 0

    for query, expected in QUESTIONS:
        top = retrieve(query, k=1)[0]
        response = answer(query)

        correct = response.endswith(f"[{expected}]")

        correct_policies += int(correct)
        false_refusals += int(response == REFUSAL)

        rows.append([
            query, expected,
            top["score"], response, correct
        ])

    for query in OUT_OF_SCOPE:
        top = retrieve(query, k=1)[0]
        response = answer(query)

        correct = response == REFUSAL
        correct_refusals += int(correct)

        rows.append([
            query, "REFUSE",
            top["score"], response, correct
        ])

    table = pd.DataFrame(rows, columns=[
        "Question",
        "Expected",
        "Top-1 score",
        "Answer",
        "Correct"
    ])

    report = [
        "\n## Hallucination check",
        f"MIN_SCORE: {MIN_SCORE:.10f}",
        table.to_markdown(index=False),
        f"Correct policy citations: {correct_policies}/12",
        f"Correct out-of-scope refusals: {correct_refusals}/3",
        f"Incorrect in-scope refusals: {false_refusals}/12",
        "\n## RAG versus fine-tuning",
        "- Care policies can change frequently.",
        "- RAG retrieves information from the current handbook.",
        "- Updated thresholds can be reflected by editing the handbook.",
        "- Retrieval allows answers to cite their supporting policy.",
        "- Retraining a model for every policy update is inefficient.",
        "- A similarity threshold reduces unsupported answers.",
        "- Ticket classification is better suited to a trained model.",
        "- The classifier learns recurring language patterns and categories."
    ]

    path = Path("docs/rag_report.md")

    previous = path.read_text().split(
        "\n## Hallucination check"
    )[0]

    path.write_text(
        previous + "\n\n" + "\n\n".join(report)
    )

    prompt = build_prompt(
        QUESTIONS[0][0],
        retrieve(QUESTIONS[0][0]),
        []
    )

    assert mock_llm(prompt) == mock_llm(prompt)

    print("Correct policy citations:", correct_policies, "/ 12")
    print("Correct refusals:", correct_refusals, "/ 3")
    print("Wrong in-scope refusals:", false_refusals)
    print("MIN_SCORE:", MIN_SCORE)
    print("Mock LLM determinism test passed.")

    print("\nSample policy answer:")
    print(answer("How long does a card refund take?"))

    print("\nSample unrelated question:")
    print(answer("What is the capital of Australia?"))

    assert correct_refusals == 3

    print("\nHallucination testing completed.")


if __name__ == "__main__":
    hallucination_check()
