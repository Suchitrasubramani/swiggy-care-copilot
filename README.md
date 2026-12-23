# Swiggy Care Copilot

## Overview

An integrated Python project for food-delivery customer
support using synthetic data.

The system combines refund-risk prediction, customer
segmentation, ticket classification, policy retrieval,
conversation memory and local API serving.

## Setup

Create a Python virtual environment and install the
dependencies:

    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

## How to reproduce

From the repository root, run:

    python src/generate_data.py
    python -m src.data
    python -m src.eda
    python -m src.features

Additional modelling and API commands will be added
when those parts are completed.

## Repository layout

- data/raw: Original synthetic datasets
- data/processed: Cleaned and engineered data
- src: Reusable Python modules
- docs: Audit and evaluation reports
- models: Trained model artefacts
- prompts: Policy assistant prompts
- notebooks: Optional exploration
- app.py: FastAPI application

## Versions used
Python 3.14.2
Name: numpy
Version: 2.5.5
Name: pandas
Version: 3.1.2
Name: tabulate
Version: 0.10.0
