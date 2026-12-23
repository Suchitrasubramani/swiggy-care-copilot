import json
import time
import requests
import pandas as pd

from pathlib import Path
from src.predict import predict_one, predict_batch

BASE = "http://127.0.0.1:8000"

orders = pd.read_csv(
    "data/processed/orders_clean.csv"
)

records = json.loads(
    orders.drop(
        columns=["refund_requested"],
        errors="ignore"
    ).head(2).to_json(orient="records")
)

tests = [
    ("/predict-risk", records[0]),
    ("/predict-risk", records[1]),
    ("/predict-risk", {"order_id": "BAD"}),

    ("/triage", {
        "text": "My food arrived very late"
    }),
    ("/triage", {
        "text": "My refund is not credited"
    }),
    ("/triage", {"text": ""}),

    ("/ask", {
        "message": "My order ORD000266 was very late.",
        "session_id": "demo"
    }),
    ("/ask", {
        "message": "Will I get compensation?",
        "session_id": "demo"
    }),
    ("/ask", {
        "message": " ",
        "session_id": "demo"
    })
]

report = [
    "# Part F: API Log",
    "\n## Server startup command",
    "```bash",
    "python -m uvicorn app:app --host 127.0.0.1 "
    "--port 8000 > /tmp/swiggy_api.log 2>&1 &",
    "```",
    "\n## Health check",
    json.dumps(
        requests.get(BASE + "/health").json(),
        indent=2
    ),
    "\n## API request and response logs"
]

outcomes = []

for endpoint, payload in tests:
    started = time.perf_counter()

    response = requests.post(
        BASE + endpoint,
        json=payload,
        timeout=180
    )

    elapsed = (
        time.perf_counter() - started
    ) * 1000

    outcomes.append(response.status_code)

    report.extend([
        f"\n### POST {endpoint}",
        f"HTTP status: {response.status_code}",
        f"Response time: {elapsed:.3f} ms",
        "\nRequest:",
        "```json",
        json.dumps(payload, indent=2),
        "```",
        "\nResponse:",
        "```json",
        json.dumps(response.json(), indent=2),
        "```"
    ])

    print(
        endpoint, response.status_code,
        f"{elapsed:.2f} ms"
    )

# Warm up the model before timing.
predict_one(orders.iloc[0].to_dict())

start = time.perf_counter()

for i in range(100):
    predict_one(orders.iloc[i].to_dict())

single_total = (
    time.perf_counter() - start
) * 1000

start = time.perf_counter()

batch = predict_batch(
    "data/processed/orders_clean.csv",
    "data/processed/order_predictions.csv"
)

batch_total = (
    time.perf_counter() - start
) * 1000

timings = pd.DataFrame([
    ["Real-time", 100, single_total, single_total/100],
    ["Batch", len(batch), batch_total, batch_total/len(batch)]
], columns=[
    "Mode", "Orders", "Total ms", "Per-order ms"
])

report.extend([
    "\n## Batch versus real-time performance",
    timings.to_markdown(index=False),
    "\nReal-time prediction supports live customer chats.",
    "Single-order prediction provides immediate risk feedback.",
    "Batch prediction supports nightly proactive order review.",
    "Batch execution reduces repeated processing overhead.",
    "Flagged orders should be reviewed by customer-care staff."
])

sample = orders.sample(
    n=20, random_state=42
)

differences = []

for i, row in sample.iterrows():
    one = predict_one(
        row.to_dict()
    )["risk_probability"]

    other = batch.loc[i, "risk_probability"]

    differences.append(abs(one-other))

maximum = max(differences)

report.extend([
    "\n## Prediction consistency",
    f"20 random orders: maximum difference = {maximum}",
    f"Passed: {maximum <= 1e-9}"
])

Path("docs/api_log.md").write_text(
    "\n\n".join(report),
    encoding="utf-8"
)

print("\nPerformance:")
print(timings.to_string(index=False))
print("Maximum probability difference:", maximum)
print("API status codes:", outcomes)
print("API report generated successfully.")
