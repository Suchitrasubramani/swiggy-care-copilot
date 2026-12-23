from pathlib import Path
import joblib
import numpy as np
import pandas as pd

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score


def build_segments(orders):
    columns = [
        "orders_last_90d",
        "avg_order_value_inr",
        "customer_tenure_days"
    ]

    customers = orders.groupby(
        "customer_id", as_index=False
    )[columns].mean()

    scaler = StandardScaler()
    X = scaler.fit_transform(customers[columns])

    results = []
    fitted = {}

    for k in range(2, 7):
        model = KMeans(
            n_clusters=k,
            random_state=42,
            n_init=10
        )

        labels = model.fit_predict(X)

        results.append({
            "K": k,
            "Inertia": model.inertia_,
            "Silhouette": silhouette_score(X, labels)
        })

        fitted[k] = model

    comparison = pd.DataFrame(results)
    best_k = int(comparison.loc[
        comparison["Silhouette"].idxmax(), "K"
    ])

    model = fitted[best_k]

    customers["cluster"] = model.labels_

    names = {}

    profile_names = [
        ("Infrequent shoppers", "Frequent shoppers"),
        ("Value shoppers", "Premium shoppers"),
        ("New customers", "Established customers")
    ]

    for i, center in enumerate(model.cluster_centers_):
        feature = int(np.argmax(np.abs(center)))
        name = profile_names[feature][int(center[feature] >= 0)]
        names[i] = f"{name} ({i})"

    customers["segment"] = customers["cluster"].map(names)

    mapping = customers[["customer_id", "segment"]]

    joined = orders.merge(
        mapping,
        on="customer_id",
        how="left",
        validate="many_to_one"
    )

    profile = customers.groupby("segment").agg(
        customers=("customer_id", "count"),
        mean_orders_90d=("orders_last_90d", "mean"),
        mean_order_value_inr=("avg_order_value_inr", "mean"),
        mean_tenure_days=("customer_tenure_days", "mean")
    )

    profile["refund_rate_percent"] = (
        joined.groupby("segment")["refund_requested"].mean() * 100
    )

    return joined, mapping, scaler, model, names, comparison, profile


if __name__ == "__main__":
    orders = pd.read_csv(
        "data/processed/orders_features.csv"
    )

    joined, mapping, scaler, model, names, comparison, profile = build_segments(orders)

    joined.to_csv(
        "data/processed/orders_model.csv",
        index=False
    )

    mapping.to_csv(
        "data/processed/customer_segments.csv",
        index=False
    )

    joblib.dump({
        "scaler": scaler,
        "model": model,
        "segment_names": names
    }, "models/segmenter.pkl")

    report = [
        "# Modelling Report",
        "",
        "## Customer segmentation",
        f"Distinct customers: {len(mapping)}",
        "",
        comparison.to_markdown(index=False, floatfmt=".4f"),
        "",
        f"## Selected K: {model.n_clusters}",
        "",
        "Selected K maximises the silhouette score, balancing cluster separation and cohesion. Inertia is also reported because it measures within-cluster dispersion, but decreases as K increases and cannot alone justify choosing the largest K.",
        "",
        "## Segment profiles",
        profile.to_markdown(floatfmt=".4f")
    ]

    Path("docs/modelling_report.md").write_text(
        "\n".join(report),
        encoding="utf-8"
    )

    print(comparison.to_string(index=False))
    print("Selected K:", model.n_clusters)
    print(profile)
    print("Customer segmentation completed successfully.")
