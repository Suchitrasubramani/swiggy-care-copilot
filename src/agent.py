import re
import json

from src.text import classify_ticket
from src.memory import Memory
from src.llm import build_prompt, mock_llm, MIN_SCORE

from src.tools import (
    get_order_details,
    check_delay_compensation,
    predict_refund_risk,
    search_policy
)


def run_agent(message, session):
    trace = []
    recalled = []
    chunks = []
    memory_source = None

    def use_tool(function, value, reason):
        observation = function(value)

        trace.append({
            "thought": reason,
            "action": function.__name__,
            "action_input": value,
            "observation": observation
        })

        return observation

    def reject(answer):
        return {
            "answer": answer,
            "trace": trace,
            "error": True
        }

    if not isinstance(message, str) or not message.strip():
        return reject(
            "Sorry, please enter a non-empty message."
        )

    candidates = [
        item for item in re.findall(
            r"\b(?:ORD[A-Z0-9]*|(?i:ord\d\w*))\b",
            message
        )
        if item not in ("ORDER", "ORDERS")
    ]

    if any(
        not re.fullmatch(r"ORD\d{6}", item.upper())
        for item in candidates
    ):
        return reject(
            "Sorry, please provide a valid order ID "
            "with ORD followed by six digits."
        )

    explicit_id = (
        candidates[0].upper() if candidates else None
    )

    category, confidence = classify_ticket(message)

    perception = {
        "message": message,
        "order_id": explicit_id,
        "category": category,
        "confidence": confidence
    }

    lower = message.lower()

    order_id = explicit_id

    if not order_id and re.search(
        r"\blate\b|lateness|delay|compensation|long wait",
        lower
    ):
        order_id = session.key_facts.get(
            "last_order_id", None
        )

        if order_id:
            memory_source = "key facts: remembered order"

    if order_id:
        details = use_tool(
            get_order_details,
            order_id,
            "Validate that the referenced order exists."
        )

        if "error" in details:
            return reject(
                f"Sorry, order {order_id} was not found. "
                "Please check the order ID."
            )

        compensation = use_tool(
            check_delay_compensation,
            order_id,
            "Apply the P01 delay thresholds."
        )

        chunks.append({
            "policy_id": "P01",
            "text": (
                f"Order {order_id} had a delay of "
                f'{compensation["delay_min"]} minutes. '
                "The applicable wallet compensation is "
                f'INR {compensation["compensation_inr"]}.'
            )
        })

        chunks.append({
            "chunk_id": "ORDER",
            "text": json.dumps(details)
        })

        if "risk" in lower:
            risk = use_tool(
                predict_refund_risk,
                order_id,
                "Estimate refund risk using model v2."
            )

            chunks.append({
                "chunk_id": "MODEL",
                "text": json.dumps(risk)
            })

    recalled = session.recall(message, k=2)
    session.add_user(message)

    if "what did i ask" in lower and recalled:
        best = recalled[0]

        chunks.insert(0, {
            "chunk_id": "MEMORY",
            "text": (
                f'In turn {best["turn"]}, you asked: '
                f'{best["text"]}'
            )
        })

        memory_source = "vector memory"

    elif any(
        phrase in lower for phrase in [
            "remind me",
            "what is my name",
            "which order i complained"
        ]
    ):
        name = session.key_facts.get(
            "name", "unknown"
        )

        last_order = session.key_facts.get(
            "last_order_id", "unknown"
        )

        city = session.key_facts.get(
            "city", "unknown"
        )

        chunks.insert(0, {
            "chunk_id": "MEMORY",
            "text": (
                f"Your name is {name}. "
                f"Your order was {last_order}. "
                f"Your city is {city}."
            )
        })

        memory_source = "key facts"

    elif not order_id and re.match(
        r"^(hi|hello|hey)\b", lower
    ):
        name = session.key_facts.get(
            "name", "customer"
        )

        chunks.append({
            "chunk_id": "MEMORY",
            "text": f"Hello {name}! How can I help you?"
        })

        memory_source = "key facts"

    elif not order_id or re.search(
        r"policy|refund timeline|cancellation fee|promo code",
        lower
    ):
        policy = use_tool(
            search_policy,
            message,
            f"Retrieve policy for category {category}."
        )

        results = policy["results"]

        if results and results[0]["score"] >= MIN_SCORE:
            chunks.extend(results)

    history = {
        "key_facts": session.key_facts,
        "buffer": session.history_for_prompt(),
        "recalled": recalled
    }

    prompt = build_prompt(message, chunks, history)
    response = mock_llm(prompt)

    session.add_ai(response)

    return {
        "answer": response,
        "trace": trace,
        "perception": perception,
        "buffer_tokens": session.buffer_tokens(),
        "older_turns_dropped": (
            len(session.history_for_prompt())
            < len(session.buffer)
        ),
        "recalled": recalled,
        "memory_source": memory_source
    }


if __name__ == "__main__":
    session = Memory()

    for message in [
        "Hi, I am Aarav from Pune.",
        "My order ORD000266 was very late.",
        "Will I get any compensation for it?"
    ]:
        result = run_agent(message, session)

        print("\nUser:", message)
        print("Answer:", result["answer"])
        print("Tools:", [
            t["action"] for t in result["trace"]
        ])
