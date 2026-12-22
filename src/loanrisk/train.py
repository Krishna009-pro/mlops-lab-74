"""Train the loan-default model and write model + metrics."""

import argparse
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

NUMERIC = [
    "age",
    "income",
    "employment_years",
    "credit_score",
    "loan_amount",
    "loan_term_months",
    "open_loans",
]
CATEGORICAL = ["region", "purpose"]
FEATURES = NUMERIC + CATEGORICAL  # gender is deliberately NOT a model input
TARGET = "default"


def build_pipeline(max_iter: int = 200, learning_rate: float = 0.1) -> Pipeline:
    pre = ColumnTransformer(
        [
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
            ("num", "passthrough", NUMERIC),
        ]
    )
    model = HistGradientBoostingClassifier(
        max_iter=max_iter, learning_rate=learning_rate, random_state=42
    )
    return Pipeline([("pre", pre), ("model", model)])


def train(df: pd.DataFrame, max_iter: int = 200, learning_rate: float = 0.1):
    """Return (fitted pipeline, metrics dict, test frame)."""
    train_df, test_df = train_test_split(
        df, test_size=0.2, random_state=42, stratify=df[TARGET]
    )
    pipe = build_pipeline(max_iter, learning_rate).fit(
        train_df[FEATURES], train_df[TARGET]
    )
    proba = pipe.predict_proba(test_df[FEATURES])[:, 1]
    pred = (proba >= 0.5).astype(int)
    metrics = {
        "roc_auc": round(roc_auc_score(test_df[TARGET], proba), 4),
        "f1": round(f1_score(test_df[TARGET], pred), 4),
        "accuracy": round(accuracy_score(test_df[TARGET], pred), 4),
        "rows_train": len(train_df),
        "rows_test": len(test_df),
    }
    return pipe, metrics, test_df


def main() -> None:
    p = argparse.ArgumentParser(description="Train the loan-default model")
    p.add_argument("--src", type=Path, default=Path("data/processed/loans_clean.csv"))
    p.add_argument("--model", type=Path, default=Path("models/model.joblib"))
    p.add_argument("--metrics", type=Path, default=Path("metrics.json"))
    p.add_argument("--max-iter", type=int, default=200)
    p.add_argument("--learning-rate", type=float, default=0.1)
    a = p.parse_args()
    pipe, metrics, _ = train(pd.read_csv(a.src), a.max_iter, a.learning_rate)
    a.model.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipe, a.model)
    a.metrics.write_text(json.dumps(metrics, indent=2) + "\n")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
