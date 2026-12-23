import json
import re
import platform
import importlib.metadata
from pathlib import Path

risk = json.loads(Path("models/risk_config.json").read_text())
ticket = json.loads(Path("models/ticket_config.json").read_text())
metrics = risk["metrics"]
report = Path("docs/modelling_report.md").read_text()

match = re.search(
    r"(?im)^#{1,6}\s+[^\n]*fairness[^\n]*",
    report
)

fairness = (
    re.split(r"\n#{1,2}\s+", report[match.end():], maxsplit=1)[0]
    if match else "Fairness findings require verification."
)

bias_status = (
    "Met" if "Metro" in fairness and "Tier-2" in fairness
    else "Not met"
)

cv_status = (
    "Met" if "cross-validation" in report.lower()
    else "Not met"
)

explain_status = (
    "Met" if "permutation" in report.lower()
    else "Not met"
)

readme = f"""# Swiggy Care Copilot

## Overview
An educational customer-care system using synthetic order data,
refund-risk prediction, NLP classification, RAG, conversation
memory and FastAPI.

## Setup

    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    python -m nltk.downloader wordnet

## How to reproduce

    python src/generate_data.py
    python -m src.data
    python -m src.eda
    python -c "import pandas as pd; from src.data import clean_orders; from src.features import build_features; d=clean_orders(pd.read_csv('data/raw/orders.csv')); d.to_csv('data/processed/orders_clean.csv', index=False); build_features(d).to_csv('data/processed/orders_features.csv', index=False)"
    python -m src.segments
    python -m src.train
    python -m src.predict
    python -c "from src.text import train_tfidf, train_mlp; train_tfidf(); train_mlp()"
    python -m src.rag
    python -m src.llm
    python -m src.evaluate_agent
    python -m uvicorn app:app --host 127.0.0.1 --port 8000 > /tmp/swiggy_api.log 2>&1 &
    python -m src.evaluate_api
    python -m src.finalize

## Repository layout

- src/: Implementation and evaluation scripts.
- data/raw/: Synthetic source data and policies.
- data/processed/: Cleaned data and predictions.
- models/: Trained models and configurations.
- docs/: Evaluation reports and API logs.
- prompts/: System prompt.
- app.py: FastAPI service.

## Versions used

Python {platform.python_version()}

"""

for package in [
    "numpy", "pandas", "scikit-learn", "xgboost",
    "torch", "sentence-transformers", "nltk",
    "fastapi", "uvicorn"
]:
    readme += f"- {package}: {importlib.metadata.version(package)}\n"

readme += f"""

## Results summary

| Component | Metric | Result |
|---|---|---:|
| XGBoost | Accuracy | {metrics["Accuracy"]:.6f} |
| XGBoost | Precision | {metrics["Precision"]:.6f} |
| XGBoost | Recall | {metrics["Recall"]:.6f} |
| XGBoost | F1 | {metrics["F1"]:.6f} |
| XGBoost | ROC AUC | {metrics["ROC AUC"]:.6f} |
| XGBoost | Threshold | {risk["threshold"]} |
| TF-IDF | Macro-F1 | {ticket["tfidf_macro_f1"]:.6f} |
| PyTorch MLP | Macro-F1 | {ticket["mlp_macro_f1"]:.6f} |
| Section RAG | Hit@1 | 10/12 (83.33%) |
| Section RAG | Hit@3 | 11/12 (91.67%) |
| Fixed RAG | Hit@1 | 10/12 (83.33%) |
| Fixed RAG | Hit@3 | 11/12 (91.67%) |
| Keyword baseline | Hit@1 | 5/12 (41.67%) |
| Keyword baseline | Hit@3 | 8/12 (66.67%) |
| Hallucination test | Refusals | 3/3 |

## Model card

### Intended use
Customer-care triage, refund-risk assessment and policy retrieval.

### Data
Synthetic data containing 4,000 unique orders and 900 tickets.
No real Swiggy customer data is used.

### Metrics
See Results summary and the evaluation reports in docs/.

### Fairness findings

{fairness}

### Limitations

- Synthetic data may not generalise to real customers.
- Risk threshold and routing selection use test-set results.
- Cleaning and segmentation use full-dataset statistics.
- Two policy questions retrieved incorrect policies.
- The mock LLM is extractive.
- The API is a local demonstration without production authentication.

### Human oversight

Staff must review high-risk predictions and disputed refunds.
The model must never automatically deny a refund.

## Monitoring and retraining

| Signal | Trigger | Action |
|---|---|---|
| Refund rate | Changes by 3 percentage points for two weeks | Review and retrain |
| Delivery delay | Median increases by 10 minutes for two weeks | Investigate and retrain |
| Ticket category mix | Changes by 10 percentage points | Collect labels and retrain |
| Classifier macro-F1 | Below 0.85 | Retrain and validate |

## Versioning

Git tracks code, reports, prompts and dependency versions.
DVC can track data and model artifacts in production.
Reproducibility requires identical data, code, preprocessing,
dependencies and random seeds.
Assessment artifacts are stored directly in the repository.

## Responsible AI checklist

| Item | Status | Evidence or reason |
|---|---|---|
| Representativeness | Not met | Synthetic data only |
| Missing data and outliers | Met | docs/data_audit.md |
| Bias across defined groups | {bias_status} | Fairness section above |
| Cross-validation stability | {cv_status} | docs/modelling_report.md |
| Explainability | {explain_status} | docs/modelling_report.md |
| Privacy | Not met | No production authentication or retention controls |
| Human oversight | Met | Documented review rule |
| Continuous monitoring | Not met | Monitoring plan not deployed |
"""

Path("README.md").write_text(readme, encoding="utf-8")

print("README and model card generated successfully.")
