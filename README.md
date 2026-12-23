# Swiggy Care Copilot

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

Python 3.14.2

- numpy: 2.5.5
- pandas: 3.1.2
- scikit-learn: 1.10.0
- xgboost: 3.5.0
- torch: 2.16.0+cpu
- sentence-transformers: 6.3.0
- nltk: 3.10.4
- fastapi: 0.168.4
- uvicorn: 0.58.0


## Results summary

| Component | Metric | Result |
|---|---|---:|
| XGBoost | Accuracy | 0.861250 |
| XGBoost | Precision | 0.375000 |
| XGBoost | Recall | 0.458824 |
| XGBoost | F1 | 0.412698 |
| XGBoost | ROC AUC | 0.792299 |
| XGBoost | Threshold | 0.2 |
| TF-IDF | Macro-F1 | 0.955441 |
| PyTorch MLP | Macro-F1 | 0.961175 |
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


| Group   |   Sample size |   Positives |   Risk flag rate |   Recall |   Precision |   False positive rate |
|:--------|--------------:|------------:|-----------------:|---------:|------------:|----------------------:|
| Metro   |           634 |          67 |           0.1120 |   0.4328 |      0.4085 |                0.0741 |
| Tier-2  |           166 |          18 |           0.1988 |   0.5556 |      0.3030 |                0.1554 |
- Risk flag rate: absolute gap 0.0868; within the illustrative 0.10 tolerance.
- Recall: absolute gap 0.1227; requires investigation.
- Precision: absolute gap 0.1054; requires investigation.
- False positive rate: absolute gap 0.0813; within the illustrative 0.10 tolerance.
Group estimates are indicative because positive samples are limited. Investigate subgroup calibration and collect more representative data before deployment.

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
| Bias across defined groups | Met | Fairness section above |
| Cross-validation stability | Met | docs/modelling_report.md |
| Explainability | Met | docs/modelling_report.md |
| Privacy | Not met | No production authentication or retention controls |
| Human oversight | Met | Documented review rule |
| Continuous monitoring | Not met | Monitoring plan not deployed |
