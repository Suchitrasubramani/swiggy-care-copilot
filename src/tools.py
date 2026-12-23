import re
import pandas as pd

from functools import lru_cache
from src.predict import predict_one
from src.rag import retrieve


@lru_cache(maxsize=1)
def load_orders():
    return pd.read_csv("data/processed/orders_clean.csv")


def _lookup(order_id):
    if not re.fullmatch(r"ORD\d{6}", str(order_id)):
        return None, "Invalid order ID. Use ORD followed by six digits."

    rows = load_orders()
    match = rows[rows["order_id"] == order_id]

    if match.empty:
        return None, "Order not found."

    return match.iloc[0].to_dict(), None


def get_order_details(order_id):
    """Look up a validated order and its delivery details."""
    row, error = _lookup(order_id)

    if error:
        return {"error": error}

    promised = int(row["promised_eta_min"])
    actual = int(row["actual_delivery_min"])

    return {
        "order_id": order_id,
        "city": str(row["city"]),
        "payment_mode": str(row["payment_mode"]),
        "promised_eta_min": promised,
        "actual_delivery_min": actual,
        "delay_min": actual - promised,
        "order_value_inr": float(row["order_value_inr"]),
        "membership_level": str(row["membership_level"])
    }


def check_delay_compensation(order_id):
    """Apply policy P01 to the actual delivery delay."""
    row, error = _lookup(order_id)

    if error:
        return {"error": error}

    delay = (
        int(row["actual_delivery_min"])
        - int(row["promised_eta_min"])
    )

    amount = (
        100 if delay >= 60
        else 50 if delay >= 30
        else 0
    )

    return {
        "order_id": order_id,
        "delay_min": delay,
        "compensation_inr": amount,
        "policy_id": "P01"
    }


def predict_refund_risk(order_id):
    """Return the trained model's refund-risk prediction."""
    row, error = _lookup(order_id)

    if error:
        return {"error": error}

    return predict_one(row)


def search_policy(query):
    """Retrieve the three most similar care-policy chunks."""
    return {"results": retrieve(query, k=3)}
