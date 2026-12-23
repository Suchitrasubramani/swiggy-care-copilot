import numpy as np
import pandas as pd
from pathlib import Path


def build_features(df):
    df = df.copy()

    dates = pd.to_datetime(df["order_date"])

    df["order_month"] = dates.dt.month
    df["order_dayofweek"] = dates.dt.dayofweek
    df["is_weekend"] = dates.dt.dayofweek >= 5

    df["delay_min"] = (
        df["actual_delivery_min"] -
        df["promised_eta_min"]
    )

    df["delay_ratio"] = (
        df["delay_min"] / df["promised_eta_min"]
    )

    df["value_per_item"] = (
        df["order_value_inr"] / df["items_count"]
    )

    df["distance_band"] = pd.cut(
        df["delivery_distance_km"],
        bins=[-np.inf, 3, 7, np.inf],
        labels=["Short", "Medium", "Long"]
    )

    df["membership_level_code"] = (
        df["membership_level"].map({
            "Basic": 0,
            "Silver": 1,
            "Gold": 2
        })
    )

    nominal = [
        "city_tier",
        "cuisine_category",
        "payment_mode",
        "weather"
    ]

    encoded = pd.get_dummies(
        df[nominal],
        dtype=int
    )

    df = pd.concat([df, encoded], axis=1)

    return df


if __name__ == "__main__":
    df = pd.read_csv("data/processed/orders_clean.csv")
    features = build_features(df)

    assert len(features) == 4000
    assert features["distance_band"].notna().all()
    assert features["membership_level_code"].notna().all()

    features.to_csv(
        "data/processed/orders_features.csv",
        index=False
    )

    print("Feature table shape:", features.shape)
    print("Missing values:", features.isna().sum().sum())
    print("Feature engineering completed.")
