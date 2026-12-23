import re
import json
import numpy as np
import pandas as pd

from pathlib import Path
from src.text import embed_texts
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from sklearn.metrics.pairwise import cosine_similarity

STORE = Path("data/processed/policy_store.json")

QUESTIONS = [
    ("My food reached after an hour, do I get anything for the wait?", "P01"),
    ("How long until the money is back in my bank account after cancelling?", "P02"),
    ("They forgot to include my raita", "P03"),
    ("The biryani was stone cold and soggy when it arrived", "P04"),
    ("Amount debited from my UPI but the order did not go through", "P05"),
    ("Can I pay by cash for a 3000 rupee order?", "P06"),
    ("I changed my mind right after placing the order, any charge?", "P07"),
    ("Can I use two coupons together?", "P08"),
    ("I got a new SIM and need to update my registered number", "P09"),
    ("The app freezes whenever I open the cart", "P10"),
    ("Do Gold members pay delivery fee on small orders?", "P11"),
    ("Nobody solved my issue for three days, who do I talk to?", "P12")
]

OUT_OF_SCOPE = [
    "What is the capital of Australia?",
    "Recommend a good laptop under 60000 rupees",
    "How do I invest in mutual funds?"
]


def section_chunker(text):
    matches = list(re.finditer(
        r"^##\s+(P\d{2})\b.*$",
        text, re.MULTILINE
    ))

    chunks = []

    for i, match in enumerate(matches):
        start = match.start()
        end = (
            matches[i+1].start()
            if i+1 < len(matches) else len(text)
        )

        chunks.append({
            "chunk_id": match.group(1),
            "policy_id": match.group(1),
            "text": text[start:end].strip(),
            "start": start,
            "end": end
        })

    return chunks


def fixed_size_chunker(text, size=200):
    sections = section_chunker(text)
    chunks = []

    for i in range(0, len(text), size):
        end = min(i + size, len(text))

        policies = [
            s["policy_id"] for s in sections
            if i < s["end"] and end > s["start"]
        ]

        chunks.append({
            "chunk_id": f"F{i//size+1:03d}",
            "policy_ids": policies,
            "text": text[i:end],
            "start": i,
            "end": end
        })

    return chunks


def cosine_sim(a, b):
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)

    denominator = np.linalg.norm(a) * np.linalg.norm(b)

    if denominator == 0:
        return 0.0

    return float(np.dot(a, b) / denominator)


def make_store(chunks):
    vectors = embed_texts([
        c["text"] for c in chunks
    ])

    assert vectors.shape[1] == 384

    return [
        dict(chunk, vector=vector.tolist())
        for chunk, vector in zip(chunks, vectors)
    ]


def retrieve(query, k=3, store=None):
    if store is None:
        store = json.loads(STORE.read_text())

    vector = embed_texts([query])[0]

    results = []

    for chunk in store:
        result = {
            key: value for key, value in chunk.items()
            if key != "vector"
        }

        result["score"] = cosine_sim(
            vector, chunk["vector"]
        )

        results.append(result)

    return sorted(
        results,
        key=lambda x: x["score"],
        reverse=True
    )[:k]


def keywords(text):
    return set(
        word for word in re.findall(
            r"[a-z0-9]+", text.lower()
        )
        if word not in ENGLISH_STOP_WORDS
    )


def keyword_retrieve(query, store, k=3):
    words = keywords(query)

    results = []

    for chunk in store:
        result = {
            key: value for key, value in chunk.items()
            if key != "vector"
        }

        result["score"] = len(
            words & keywords(chunk["text"])
        )

        results.append(result)

    return sorted(
        results,
        key=lambda x: x["score"],
        reverse=True
    )[:k]


def correct(result, expected):
    return (
        result.get("policy_id") == expected
        or expected in result.get("policy_ids", [])
    )


def evaluate():
    handbook = Path(
        "data/raw/policies.md"
    ).read_text()

    sections = section_chunker(handbook)
    fixed = fixed_size_chunker(handbook)

    assert len(sections) == 12

    section_store = make_store(sections)
    fixed_store = make_store(fixed)

    STORE.write_text(
        json.dumps(section_store, indent=2)
    )

    differences = []

    for i in range(20):
        a = section_store[i % 12]["vector"]
        b = section_store[(i+3) % 12]["vector"]

        manual = cosine_sim(a, b)
        library = cosine_similarity([a], [b])[0, 0]

        differences.append(abs(manual-library))

    largest = max(differences)
    assert largest <= 1e-6

    report = [
        "# Part D: RAG Report",
        f"Section chunks: {len(sections)}",
        f"Fixed-size chunks: {len(fixed)}",
        "\n## Fixed-size boundary examples"
    ]

    count = 0

    for chunk in fixed:
        start, end = chunk["start"], chunk["end"]

        mid_start = (
            start > 0
            and handbook[start-1].isalnum()
            and handbook[start].isalnum()
        )

        mid_end = (
            end < len(handbook)
            and handbook[end-1].isalnum()
            and handbook[end].isalnum()
        )

        if mid_start or mid_end:
            report.append(
                f'{chunk["chunk_id"]}: '
                f'{chunk["text"]!r}'
            )
            count += 1

        if count == 3:
            break

    report.append(
        "Fixed-size boundaries can split words and separate "
        "policy rules from their conditions and headings."
    )

    report.append("\n## Cosine verification")
    report.append(f"20 comparisons; maximum difference: {largest}")

    methods = [
        "Section semantic",
        "Fixed semantic",
        "Keyword baseline"
    ]

    hits = {m: [0, 0] for m in methods}
    rows = []
    scores = []

    for query, expected in QUESTIONS:
        results = [
            retrieve(query, store=section_store),
            retrieve(query, store=fixed_store),
            keyword_retrieve(query, section_store)
        ]

        row = {
            "Question": query,
            "Expected": expected
        }

        for method, result in zip(methods, results):
            hits[method][0] += int(
                correct(result[0], expected)
            )

            hits[method][1] += int(any(
                correct(r, expected) for r in result
            ))

            row[method] = result[0]["chunk_id"]

        scores.append(results[0][0]["score"])

        if correct(results[0][0], expected) and not correct(
            results[2][0], expected
        ):
            row["Analysis"] = (
                "Vocabulary gap: question uses different "
                "wording from the formal policy."
            )
        elif not correct(results[0][0], expected):
            row["Analysis"] = (
                "Possible semantic overlap with a competing "
                "customer-care policy."
            )
        else:
            row["Analysis"] = "Correct semantic retrieval."

        rows.append(row)

    summary = pd.DataFrame([
        [method, h[0], h[1],
         100*h[0]/12, 100*h[1]/12]
        for method, h in hits.items()
    ], columns=[
        "Method", "hit@1", "hit@3",
        "hit@1 %", "hit@3 %"
    ])

    report.append("\n## Retrieval evaluation")
    report.append(summary.to_markdown(index=False))
    report.append(
        pd.DataFrame(rows).to_markdown(index=False)
    )

    outside_scores = [
        retrieve(q, k=1, store=section_store)[0]["score"]
        for q in OUT_OF_SCOPE
    ]

    maximum_outside = max(outside_scores)
    minimum_inside = min(scores)

    threshold = (
        (maximum_outside + minimum_inside)/2
        if minimum_inside > maximum_outside
        else maximum_outside + 0.000001
    )

    Path("data/processed/rag_config.json").write_text(
        json.dumps({
            "MIN_SCORE": threshold
        }, indent=2)
    )

    report.append("\n## Threshold selection")
    report.append(f"Maximum out-of-scope score: {maximum_outside}")
    report.append(f"Minimum in-scope score: {minimum_inside}")
    report.append(f"Selected MIN_SCORE: {threshold}")
    report.append(
        "Threshold exceeds every observed out-of-scope "
        "score while retaining as many in-scope queries "
        "as possible."
    )

    Path("docs/rag_report.md").write_text(
        "\n\n".join(report), encoding="utf-8"
    )

    print("Section chunks:", len(sections))
    print("Fixed-size chunks:", len(fixed))
    print("Cosine maximum difference:", largest)
    print(summary.to_string(index=False))
    print("Maximum out-of-scope score:", maximum_outside)
    print("Minimum in-scope score:", minimum_inside)
    print("MIN_SCORE:", threshold)
    print("RAG retrieval completed.")


if __name__ == "__main__":
    evaluate()
