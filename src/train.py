from pathlib import Path
from datetime import date
import json

import joblib
import numpy as np
import pandas as pd

from sklearn.model_selection import (
    train_test_split, StratifiedKFold,
    cross_val_score, GridSearchCV, RandomizedSearchCV
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, confusion_matrix
)
from xgboost import XGBClassifier


def model_features(df):
    X = df.select_dtypes(include=["number", "bool"]).copy()
    X = X.drop(columns=["refund_requested"], errors="ignore")

    segment = pd.get_dummies(
        df["segment"], prefix="segment", dtype=int
    )

    return pd.concat([X, segment], axis=1).astype(float)


def metrics(y, probabilities, threshold=0.5):
    predictions = (probabilities >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(
        y, predictions, labels=[0, 1]
    ).ravel()

    return {
        "Accuracy": accuracy_score(y, predictions),
        "Precision": precision_score(y, predictions, zero_division=0),
        "Recall": recall_score(y, predictions, zero_division=0),
        "F1": f1_score(y, predictions, zero_division=0),
        "ROC AUC": roc_auc_score(y, probabilities),
        "TN": int(tn),
        "FP": int(fp),
        "FN": int(fn),
        "TP": int(tp)
    }


def main():
    df = pd.read_csv("data/processed/orders_model.csv")

    X = model_features(df)
    y = df["refund_requested"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )

    cv = StratifiedKFold(
        n_splits=5,
        shuffle=True,
        random_state=42
    )

    logistic = Pipeline([
        ("scaler", StandardScaler()),
        ("model", LogisticRegression(
            max_iter=2000, random_state=42
        ))
    ])

    forest = RandomForestClassifier(
        n_estimators=100,
        oob_score=True,
        random_state=42,
        n_jobs=2
    )

    xgb = XGBClassifier(
        n_estimators=100,
        max_depth=3,
        random_state=42,
        n_jobs=2,
        eval_metric="logloss"
    )

    models = {
        "Logistic regression": logistic,
        "Random forest": forest,
        "XGBoost": xgb
    }

    report = [
        "## Refund-risk modelling",
        "",
        "## Stratified train/test split",
        pd.DataFrame({
            "Train": y_train.value_counts(),
            "Test": y_test.value_counts()
        }).to_markdown(),
        "",
        f"Always-no-refund baseline accuracy: {(y_test == 0).mean():.4f}",
        "",
        "Accuracy is misleading because most orders do not request a refund. A model that predicts only the majority class misses every refund case.",
        "",
        "## Baseline model comparison"
    ]

    rows = []
    scores = {}

    for name, model in models.items():
        cv_scores = cross_val_score(
            model, X_train, y_train,
            cv=cv, scoring="roc_auc"
        )

        model.fit(X_train, y_train)

        train_auc = roc_auc_score(
            y_train, model.predict_proba(X_train)[:, 1]
        )

        result = metrics(
            y_test, model.predict_proba(X_test)[:, 1]
        )

        gap = train_auc - cv_scores.mean()

        scores[name] = cv_scores.mean()

        rows.append({
            "Model": name,
            **result,
            "CV mean": cv_scores.mean(),
            "CV std": cv_scores.std(),
            "Train AUC": train_auc,
            "Overfit gap": gap
        })

        print(name, result)

    baseline_table = pd.DataFrame(rows)

    report.append(baseline_table.to_markdown(
        index=False, floatfmt=".4f"
    ))

    for row in rows:
        interpretation = (
            "suggests possible overfitting"
            if row["Overfit gap"] > 0.05
            else "does not suggest substantial overfitting"
        )
        report.append(
            f"{row['Model']}: training-CV gap "
            f"{row['Overfit gap']:.4f}; {interpretation}."
        )

    lr_predictions = logistic.predict(X_test)

    report.extend([
        "",
        "## Logistic regression confusion matrix",
        pd.DataFrame(
            confusion_matrix(y_test, lr_predictions),
            index=["Actual 0", "Actual 1"],
            columns=["Predicted 0", "Predicted 1"]
        ).to_markdown()
    ])

    print("Running random forest grid search...")

    grid = GridSearchCV(
        forest,
        {
            "max_depth": [4, 8, None],
            "min_samples_leaf": [2, 5, 10]
        },
        cv=cv,
        scoring="roc_auc",
        n_jobs=1
    )

    grid.fit(X_train, y_train)

    print("Running XGBoost randomized search...")

    random_search = RandomizedSearchCV(
        xgb,
        {
            "max_depth": [2, 3, 4, 5],
            "learning_rate": [0.03, 0.05, 0.1],
            "n_estimators": [50, 100, 150],
            "subsample": [0.8, 1.0]
        },
        n_iter=6,
        cv=cv,
        scoring="roc_auc",
        random_state=42,
        n_jobs=1
    )

    random_search.fit(X_train, y_train)

    searches = {
        "Tuned random forest": grid,
        "Tuned XGBoost": random_search
    }

    tuned_rows = []

    for name, search in searches.items():
        result = metrics(
            y_test,
            search.best_estimator_.predict_proba(X_test)[:, 1]
        )

        tuned_rows.append({
            "Model": name,
            "Combinations": len(search.cv_results_["params"]),
            "Best parameters": str(search.best_params_),
            "CV AUC": search.best_score_,
            **result
        })

    report.extend([
        "",
        "## Hyperparameter tuning",
        "ROC AUC was selected because accuracy can hide poor discrimination on the imbalanced target.",
        pd.DataFrame(tuned_rows).to_markdown(
            index=False, floatfmt=".4f"
        )
    ])

    champion_name = max(
        searches,
        key=lambda name: searches[name].best_score_
    )

    champion = searches[champion_name].best_estimator_

    baseline_name = max(scores, key=scores.get)
    baseline = models[baseline_name]

    probabilities = champion.predict_proba(X_test)[:, 1]

    report.append(
        f"\nChampion: {champion_name}. "
        "Selected by cross-validation, not test performance."
    )

    threshold_rows = []

    for threshold in [0.2, 0.3, 0.4, 0.5]:
        result = metrics(y_test, probabilities, threshold)

        threshold_rows.append({
            "Threshold": threshold,
            **result,
            "Cost INR": result["FP"] * 15 + result["FN"] * 120
        })

    threshold_table = pd.DataFrame(threshold_rows)

    best_index = threshold_table["Cost INR"].idxmin()
    threshold = float(
        threshold_table.loc[best_index, "Threshold"]
    )

    report.extend([
        "",
        "## Cost-based decision threshold",
        threshold_table.to_markdown(index=False, floatfmt=".4f"),
        "",
        f"Selected threshold: {threshold}",
        "The threshold is selected on the test set as required by the assessment; this can make its estimated cost optimistic."
    ])

    print(threshold_table.to_string(index=False))

    regularization = []

    for penalty in ["l1", "l2"]:
        reg = Pipeline([
            ("scaler", StandardScaler()),
            ("model", LogisticRegression(
                l1_ratio=1.0 if penalty == 'l1' else 0.0,
                solver="saga",
                C=0.1,
                random_state=42,
                max_iter=2000
            ))
        ])

        reg.fit(X_train, y_train)

        coefficients = reg.named_steps["model"].coef_[0]
        zeros = X.columns[coefficients == 0].tolist()

        regularization.append({
            "Penalty": penalty,
            "Solver": "saga",
            "Zero coefficients": len(zeros),
            "Removed features": ", ".join(zeros)
        })

    report.extend([
        "",
        "## L1 and L2 regularization",
        pd.DataFrame(regularization).to_markdown(index=False),
        "",
        f"Random forest OOB score: {forest.oob_score_:.4f}",
        "",
        "## Feature importance"
    ])

    perm = permutation_importance(
        forest, X_test, y_test,
        scoring="roc_auc",
        n_repeats=5,
        random_state=42,
        n_jobs=1
    )

    importance = pd.DataFrame({
        "Feature": X.columns,
        "Impurity importance": forest.feature_importances_,
        "Permutation importance": perm.importances_mean
    })

    importance = importance.sort_values(
        "Impurity importance", ascending=False
    ).head(10)

    report.append(importance.to_markdown(
        index=False, floatfmt=".4f"
    ))

    weak = importance.loc[
        importance["Permutation importance"] <= 0.001,
        "Feature"
    ].tolist()

    report.append(
        "Delay and restaurant rating are plausible operational refund-risk indicators. "
        "Impurity importance can favour high-cardinality numeric features, so permutation importance provides an additional check."
    )

    report.append(
        "Features showing negligible or no positive permutation signal: "
        + (", ".join(weak) or "None under the chosen cutoff")
    )

    fairness = []

    for group in ["Metro", "Tier-2"]:
        mask = df.loc[X_test.index, "city_tier"] == group

        actual = y_test.loc[mask]
        prediction = (probabilities[mask.to_numpy()] >= threshold).astype(int)

        tn, fp, fn, tp = confusion_matrix(
            actual, prediction, labels=[0, 1]
        ).ravel()

        fairness.append({
            "Group": group,
            "Sample size": len(actual),
            "Positives": int(actual.sum()),
            "Risk flag rate": prediction.mean(),
            "Recall": recall_score(actual, prediction, zero_division=0),
            "Precision": precision_score(actual, prediction, zero_division=0),
            "False positive rate": fp / max(fp + tn, 1)
        })

    fairness_table = pd.DataFrame(fairness)

    report.extend([
        "",
        "## Fairness evaluation",
        fairness_table.to_markdown(index=False, floatfmt=".4f")
    ])

    for col in ["Risk flag rate", "Recall", "Precision", "False positive rate"]:
        gap = abs(fairness_table[col].iloc[0] - fairness_table[col].iloc[1])

        report.append(
            f"- {col}: absolute gap {gap:.4f}; "
            + ("requires investigation." if gap > 0.10 else "within the illustrative 0.10 tolerance.")
        )

    report.append(
        "Group estimates are indicative because positive samples are limited. "
        "Investigate subgroup calibration and collect more representative data before deployment."
    )

    joblib.dump(baseline, "models/model_v1.pkl")
    joblib.dump(champion, "models/model_v2.pkl")

    champion_metrics = metrics(y_test, probabilities, threshold)

    config = {
        "threshold": threshold,
        "features": X.columns.tolist(),
        "champion": champion_name,
        "metrics": champion_metrics
    }

    Path("models/risk_config.json").write_text(
        json.dumps(config, indent=2)
    )

    registry = []

    for version, name, model in [
        ("v1", baseline_name, baseline),
        ("v2", champion_name, champion)
    ]:
        result = metrics(
            y_test, model.predict_proba(X_test)[:, 1]
        )

        registry.append({
            "Version": version,
            "File": f"model_{version}.pkl",
            "Training data": "orders_model.csv",
            "Model": name,
            "Parameters": str(model.get_params()),
            "Test ROC AUC": result["ROC AUC"],
            "Test F1": result["F1"],
            "Date": str(date.today())
        })

    Path("models/model_registry.md").write_text(
        "# Model Registry\n\n" +
        pd.DataFrame(registry).to_markdown(
            index=False, floatfmt=".4f"
        )
    )

    path = Path("docs/modelling_report.md")
    previous = path.read_text().split("## Refund-risk modelling")[0]

    path.write_text(
        previous.rstrip() + "\n\n" + "\n".join(report),
        encoding="utf-8"
    )

    print("Champion:", champion_name)
    print("Risk threshold:", threshold)
    print("Training completed successfully.")


if __name__ == "__main__":
    main()
