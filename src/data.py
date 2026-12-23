import sys
from pathlib import Path
import numpy as np
import pandas as pd


def read_orders(path):
    return pd.read_csv(path)


def read_tickets(path):
    return pd.read_csv(path)


def audit_orders(df):
    return {
        "shape": df.shape,
        "dtypes": df.dtypes.astype(str),
        "missing_values": df.isna().sum(),
        "duplicates": int(df.duplicated().sum()),
        "summary": df.describe()
    }


if __name__ == "__main__":
    df = read_orders("data/raw/orders.csv")
    audit = audit_orders(df)

    columns = pd.DataFrame({
        "Data type": audit["dtypes"],
        "Missing values": audit["missing_values"]
    })

    report = [
        "# Data Audit",
        "",
        "## Versions used",
        f"- Python: {sys.version.split()[0]}",
        f"- NumPy: {np.__version__}",
        f"- pandas: {pd.__version__}",
        "",
        "## Dataset overview",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Rows | {df.shape[0]} |",
        f"| Columns | {df.shape[1]} |",
        f"| Duplicates | {audit['duplicates']} |",
        f"| Unique orders | {df.order_id.nunique()} |",
        f"| Unique customers | {df.customer_id.nunique()} |",
        "",
        "## Column types and missing values",
        columns.to_markdown(),
        "",
        "## Descriptive statistics",
        audit["summary"].to_markdown(floatfmt=".4f")
    ]

    Path("docs/data_audit.md").write_text(
        "\n".join(report), encoding="utf-8"
    )

    print(columns)
    print("Shape:", audit["shape"])
    print("Duplicates:", audit["duplicates"])
    print("Data audit report generated successfully.")


def clean_orders(df):
    df = df.drop_duplicates(keep="first").copy()

    df["order_date"] = pd.to_datetime(
        df["order_date"], format="%d-%m-%Y"
    )

    for col in ["restaurant_rating", "customer_age"]:
        df[col] = df[col].fillna(df[col].median())

    q1 = df["order_value_inr"].quantile(0.25)
    q3 = df["order_value_inr"].quantile(0.75)
    iqr = q3 - q1

    df["is_high_value_order"] = (
        (df["order_value_inr"] < q1 - 1.5 * iqr) |
        (df["order_value_inr"] > q3 + 1.5 * iqr)
    )

    return df.reset_index(drop=True)


if __name__ == "__main__":
    clean = clean_orders(df)

    assert len(clean) == 4000
    assert clean.isna().sum().sum() == 0
    assert clean["order_id"].is_unique

    Path("data/processed").mkdir(parents=True, exist_ok=True)

    clean.to_csv(
        "data/processed/orders_clean.csv",
        index=False
    )

    with open("docs/data_audit.md", "a", encoding="utf-8") as f:
        f.write("\n\n## Cleaning decisions\n\n")
        f.write("- Removed exact duplicate rows, keeping the first occurrence.\n")
        f.write("- Converted order_date using DD-MM-YYYY format.\n")
        f.write("- Filled missing ratings with the median to reduce sensitivity to extreme ratings.\n")
        f.write("- Filled missing ages with the median to reduce sensitivity to unusual ages.\n")
        f.write("- Flagged order-value outliers rather than deleting them because expensive orders may be valid and relevant to refund risk.\n")

        f.write(f"\n- Clean rows: {len(clean)}\n")
        f.write(f"- Missing values: {clean.isna().sum().sum()}\n")
        f.write(f"- Flagged outliers: {clean.is_high_value_order.sum()}\n")
        f.write(f"- Unique orders: {clean.order_id.nunique()}\n")

    print("Clean rows:", len(clean))
    print("Missing values:", clean.isna().sum().sum())
    print("Flagged outliers:", clean.is_high_value_order.sum())
    print("Data cleaning completed.")
