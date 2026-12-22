"""Generate a synthetic loan-application dataset.

The data is realistic enough to need cleaning (missing values, wrong casing,
impossible ages, negative incomes) and to show model bias, but it is fully
synthetic, so there is no licence or privacy issue.

    python -m loanrisk.generate --rows 50000 --out data/raw/loans.csv
    python -m loanrisk.generate --rows 17000000 --out data/raw/loans_big.csv  # 1 GB
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

REGIONS = ["North", "South", "East", "West", "Central"]
PURPOSES = ["education", "medical", "business", "home", "vehicle", "personal"]


def make_loans(rows: int, seed: int = 42, shift: float = 0.0) -> pd.DataFrame:
    """Return `rows` synthetic loan applications.

    `shift` moves income and credit score downwards to simulate data drift
    (0.0 = normal, 0.3 = strong drift).
    """
    rng = np.random.default_rng(seed)
    age = rng.integers(21, 66, rows)
    gender = rng.choice(["F", "M"], rows, p=[0.45, 0.55])
    income = np.round(
        rng.lognormal(10.9 - shift, 0.55, rows), -2
    )  # monthly income, INR
    employment_years = np.clip(rng.normal((age - 21) / 3, 3, rows), 0, 40).round(1)
    credit_score = np.clip(rng.normal(690 - 60 * shift, 70, rows), 300, 900).round()
    loan_amount = np.round(rng.lognormal(12.2, 0.7, rows), -3)
    loan_term_months = rng.choice([12, 24, 36, 48, 60], rows)
    open_loans = rng.poisson(1.2, rows)
    region = rng.choice(REGIONS, rows)
    purpose = rng.choice(PURPOSES, rows)

    # default risk: a logistic model of the features plus a small gender effect,
    # so that the fairness practical has something real to find
    emi = loan_amount / loan_term_months
    z = (
        -1.2
        + 3.0 * (emi / income)
        - 0.012 * (credit_score - 690)
        + 0.35 * open_loans
        - 0.03 * employment_years
        + 0.25 * (gender == "F")
        + rng.normal(0, 0.5, rows)
    )
    default = (rng.random(rows) < 1 / (1 + np.exp(-z))).astype(int)

    df = pd.DataFrame(
        {
            "applicant_id": np.arange(1, rows + 1),
            "age": age,
            "gender": gender,
            "income": income,
            "employment_years": employment_years,
            "credit_score": credit_score,
            "loan_amount": loan_amount,
            "loan_term_months": loan_term_months,
            "open_loans": open_loans,
            "region": region,
            "purpose": purpose,
            "default": default,
        }
    )

    # real-world dirt for the cleaning step (about 2 % of rows each)
    n = max(rows // 50, 1)
    df.loc[rng.choice(rows, n, replace=False), "income"] = np.nan
    df.loc[rng.choice(rows, n, replace=False), "employment_years"] = np.nan
    df.loc[rng.choice(rows, n // 4, replace=False), "income"] *= -1
    df.loc[rng.choice(rows, n // 10, replace=False), "age"] = 150
    idx = rng.choice(rows, n, replace=False)
    df.loc[idx, "region"] = df.loc[idx, "region"].str.upper() + " "
    return df


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--rows", type=int, default=50_000)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--shift", type=float, default=0.0, help="data drift, 0.0 to 0.5")
    p.add_argument("--out", type=Path, default=Path("data/raw/loans.csv"))
    a = p.parse_args()
    a.out.parent.mkdir(parents=True, exist_ok=True)
    chunk = 1_000_000
    for start in range(0, a.rows, chunk):
        part = make_loans(
            min(chunk, a.rows - start), seed=a.seed + start, shift=a.shift
        )
        part["applicant_id"] += start
        part.to_csv(
            a.out, mode="w" if start == 0 else "a", header=start == 0, index=False
        )
    print(f"wrote {a.rows:,} rows to {a.out}")


if __name__ == "__main__":
    main()
