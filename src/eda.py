from pathlib import Path
from src.data import read_orders

df = read_orders("data/raw/orders.csv")

columns = [
    "order_value_inr",
    "delivery_distance_km",
    "actual_delivery_min",
    "restaurant_rating"
]

summary = df[columns].describe().T[
    ["min", "25%", "50%", "75%", "max"]
]

summary.columns = ["Minimum", "Q1", "Median", "Q3", "Maximum"]

skewness = df[columns].skew()
most_skewed = skewness.abs().idxmax()
direction = "right" if skewness[most_skewed] > 0 else "left"

outliers = []

for col in columns:
    q1 = df[col].quantile(0.25)
    q3 = df[col].quantile(0.75)
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    count = ((df[col] < lower) | (df[col] > upper)).sum()

    outliers.append({
        "Column": col,
        "Lower fence": lower,
        "Upper fence": upper,
        "Outliers": int(count)
    })

import pandas as pd

outlier_table = pd.DataFrame(outliers)

corr = df.select_dtypes("number").corr()["refund_requested"]
corr = corr.sort_values(key=lambda x: x.abs(), ascending=False)

report = [
    "# Exploratory Data Analysis",
    "",
    "Analysis uses the raw orders, including duplicates.",
    "",
    "## Five-number summary",
    summary.to_markdown(floatfmt=".4f"),
    "",
    "## Skewness",
    skewness.to_frame("Skewness").to_markdown(),
    "",
    f"{most_skewed} is the most skewed because it has the highest absolute skewness ({skewness[most_skewed]:.4f}), indicating a longer {direction} tail.",
    "",
    "## IQR outlier analysis",
    outlier_table.to_markdown(index=False, floatfmt=".4f"),
    "",
    "## Correlation with refund_requested",
    corr.to_frame("Correlation").to_markdown(),
    "The target's correlation with itself is shown for reference."
]

for col in ["city_tier", "payment_mode", "weather"]:
    rates = df.groupby(col)["refund_requested"].agg(
        orders="count",
        refunds="sum",
        refund_rate_percent=lambda x: x.mean() * 100
    )

    report.extend([
        "",
        f"## Refund rate by {col}",
        rates.to_markdown(floatfmt=".4f")
    ])

Path("docs/eda_findings.md").write_text(
    "\n".join(report), encoding="utf-8"
)

print(summary)
print(outlier_table)
print("Most skewed:", most_skewed)
print("EDA report generated successfully.")
