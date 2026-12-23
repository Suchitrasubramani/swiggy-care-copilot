import json
import joblib
import numpy as np
import pandas as pd
from pathlib import Path
from functools import lru_cache
from src.features import build_features

ROOT = Path(__file__).resolve().parents[1]

CONFIG = json.loads(
    (ROOT / "models/risk_config.json").read_text()
)

RISK_THRESHOLD = CONFIG["threshold"]
FEATURES = CONFIG["features"]


@lru_cache(maxsize=1)
def load_model(version="v2"):
    if version not in ("v1", "v2"):
        raise ValueError("Unknown model version")
    return joblib.load(ROOT / f"models/model_{version}.pkl")


def prepare_features(df):
    df = df.copy()

    if not set(FEATURES).issubset(df.columns):
        if "refund_requested" not in df.columns:
            df["refund_requested"] = 0

        result = build_features(df)

        if isinstance(result, tuple):
            result = result[0]

        df = result.copy()

    if "customer_id" in df.columns:
        segments = pd.read_csv(
            ROOT / "data/processed/customer_segments.csv"
        )

        if "segment" in segments.columns:
            mapping = segments.set_index(
                "customer_id"
            )["segment"]

            df["segment"] = df["customer_id"].map(mapping)

    for column in [
        "city_tier", "cuisine_category",
        "payment_mode", "weather", "segment"
    ]:
        if column in df.columns and not any(c.startswith(column + "_") for c in df.columns):
            df = pd.get_dummies(
                df, columns=[column], dtype=int
            )

    missing = [
        c for c in FEATURES
        if c not in df.columns
        and not c.startswith((
            "segment_", "city_tier_",
            "cuisine_category_", "payment_mode_",
            "weather_"
        ))
    ]

    if missing:
        raise ValueError(f"Missing features: {missing}")

    return df.reindex(
        columns=FEATURES, fill_value=0
    ).astype(float)


def predict_one(order_dict):
    """Predict refund risk for one order."""
    X = prepare_features(pd.DataFrame([order_dict]))
    probability = float(load_model().predict_proba(X)[0, 1])

    return {
        "risk_probability": probability,
        "threshold": RISK_THRESHOLD,
        "flag": bool(probability >= RISK_THRESHOLD)
    }


def predict_batch(input_csv, output_csv):
    """Predict refund risk for a CSV of orders."""
    df = pd.read_csv(input_csv)
    X = prepare_features(df)

    probabilities = load_model().predict_proba(X)[:, 1]

    result = df.copy()
    result["risk_probability"] = probabilities
    result["flag"] = probabilities >= RISK_THRESHOLD

    result.to_csv(output_csv, index=False)
    return result


if __name__ == "__main__":
    orders = pd.read_csv(
        "data/processed/orders_clean.csv"
    )

    print("Single prediction:")
    print(predict_one(orders.iloc[0].to_dict()))

    result = predict_batch(
        "data/processed/orders_clean.csv",
        "data/processed/order_predictions.csv"
    )

    differences = []

    for i in range(20):
        single = predict_one(orders.iloc[i].to_dict())
        batch = result.iloc[i]["risk_probability"]
        differences.append(
            abs(single["risk_probability"] - batch)
        )

    difference = max(differences)

    print("Total predictions:", len(result))
    print("Maximum probability difference:", difference)

    assert difference <= 1e-9

    print("Prediction consistency test passed.")
