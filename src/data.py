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
