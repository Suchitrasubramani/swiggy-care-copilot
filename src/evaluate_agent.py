import json
import pandas as pd

from pathlib import Path
from src.agent import run_agent
from src.memory import Memory

messages = [
    "Hi, I am Aarav from Pune.",
    "My order ORD000266 was very late.",
    "Will I get any compensation for it?",
    "Also what is the refund timeline for UPI?",
    "Can I use two promo codes next time?",
    "How do I change my registered mobile number?",
    "Do Gold members get free delivery?",
    "The app freezes on the cart page.",
    "What is the cancellation fee after the restaurant accepts?",
    "Is Cash on Delivery allowed for a 2500 rupee order?",
    "Remind me which order I complained about and what is my name?",
    "What did I ask earlier about changing my number?"
]

report = [
    "# Part E: Care Agent Report",
    "\n## Agent routing rules",
    "| Condition | Action |",
    "|---|---|",
    "| Empty message | Polite refusal; no tools |",
    "| Malformed order ID | Polite refusal; no tools |",
    "| Well-formed unknown order | Get order details once; refuse |",
    "| Valid order ID | Get details and calculate compensation |",
    "| Lateness or compensation follow-up | Recall order ID from key facts |",
    "| Explicit refund-risk request with order ID | Predict refund risk |",
    "| Policy question without order ID | Search policy |",
    "| Request for remembered name or order | Use key facts |",
    "| Request for earlier question | Vector-memory recall |",
    "| Greeting | Respond using remembered name |",
    "\n## Scripted 12-turn session"
]

session = Memory()
results = []

for number, message in enumerate(messages, 1):
    result = run_agent(message, session)
    results.append(result)

    tools = [
        item["action"] for item in result["trace"]
    ]

    report.extend([
        f"\n### Turn {number}",
        f"User: {message}",
        f'Answer: {result["answer"]}',
        f"Tools: {tools}",
        f'Buffer tokens: {result.get("buffer_tokens", 0)}',
        f'Older turns dropped: {result.get("older_turns_dropped", False)}',
        f'Memory component: {result.get("memory_source")}',
        "Recalled turns:",
        json.dumps(result.get("recalled", []), indent=2),
        "Tool trace:",
        json.dumps(result["trace"], indent=2)
    ])

    print(
        f"Turn {number}: "
        f'{result.get("buffer_tokens", 0)} tokens'
    )

report.append("\n## Memory acceptance checks")

checks = {
    "Turn 3 remembered order and compensation":
        all(x in results[2]["answer"]
            for x in ["ORD000266", "104", "INR 100"]),

    "Turn 11 remembers name and order":
        all(x in results[10]["answer"]
            for x in ["Aarav", "ORD000266"]),

    "Older turns dropped by turn 11":
        results[10]["older_turns_dropped"],

    "Turn 12 recalled turn 6":
        bool(results[11]["recalled"])
        and results[11]["recalled"][0]["turn"] == 6,

    "Buffer stays within 150 tokens":
        all(r["buffer_tokens"] <= 150 for r in results)
}

for name, passed in checks.items():
    report.append(f"- {name}: {passed}")
    print(name, ":", passed)

print("\nTurn 11:", results[10]["answer"])
print("Turn 12:", results[11]["answer"])
print("Recalled:", results[11]["recalled"])

scenarios = [
    ("ORD000266 was delivered so late, what do I get?", 104, 100),
    ("Order ORD000047 arrived late", 58, 50),
    ("ORD000009 reached after a long wait", 30, 50),
    ("ORD000001 was a bit late", 29, 0),
    ("ORD000002 was fine, just checking the status", 8, 0),
    ("ORD999999 never reached me", None, None),
    ("Where is ORD00026?", None, None),
    ("How long does a card refund take?", None, None)
]

rows = []

for number, (message, delay, amount) in enumerate(scenarios, 1):
    result = run_agent(message, Memory())

    actions = [
        t["action"] for t in result["trace"]
    ]

    observed = next((
        t["observation"] for t in result["trace"]
        if t["action"] == "check_delay_compensation"
    ), {})

    if number <= 5:
        passed = (
            observed.get("delay_min") == delay
            and observed.get("compensation_inr") == amount
            and observed.get("policy_id") == "P01"
        )

    elif number == 6:
        passed = (
            actions == ["get_order_details"]
            and result.get("error", False)
        )

    elif number == 7:
        passed = (
            actions == []
            and result.get("error", False)
        )

    else:
        passed = (
            "search_policy" in actions
            and result["answer"].endswith("[P02]")
        )

    rows.append([
        number, message,
        ", ".join(actions),
        observed.get("delay_min"),
        observed.get("compensation_inr"),
        result["answer"],
        passed
    ])

table = pd.DataFrame(rows, columns=[
    "Scenario", "Message", "Tools",
    "Actual delay", "Actual INR",
    "Answer", "Passed"
])

report.append("\n## Scenario evaluation")
report.append(table.to_markdown(index=False))

passed_count = int(table["Passed"].sum())

report.append(f"Scenarios passed: {passed_count}/8")

report.append("\n## Invalid-input validation")

for text in ["   ", "Where is ORD00026?", "ORD999999 never reached me"]:
    result = run_agent(text, Memory())

    report.extend([
        f"Input: {text!r}",
        f'Answer: {result["answer"]}',
        f'Trace: {result["trace"]}'
    ])

report.extend([
    "\n## Single agent versus multiple agents",
    "- A single agent simplifies routing and debugging.",
    "- The four tools are small and have predictable interfaces.",
    "- One shared memory avoids inconsistent conversation facts.",
    "- Multiple agents would add communication and coordination costs.",
    "- At higher scale, a Triage Agent could classify incoming tickets.",
    "- An Order Agent could handle order lookup and risk assessment.",
    "- A Policy Agent could retrieve suitable policy evidence.",
    "- An Answer Agent could combine the validated results and citations."
])

Path("docs/agent_report.md").write_text(
    "\n\n".join(report),
    encoding="utf-8"
)

print("\nScenario results:")

print(table[[
    "Scenario", "Actual delay",
    "Actual INR", "Passed"
]].to_string(index=False))

print(f"Scenarios passed: {passed_count}/8")
print("Agent report generated successfully.")
