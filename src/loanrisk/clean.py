"""Data-cleaning functions. Each one is small and pure, so it can be unit tested."""

import argparse
from pathlib import Path

import pandas as pd

VALID_REGIONS = {"North", "South", "East", "West", "Central"}
NUMBER_COLUMNS = ("age", "income", "employment_years")


def to_numbers(df: pd.DataFrame) -> pd.DataFrame:
    """Text in a number column ("forty", "52,300", "unknown") becomes missing."""
    out = df.copy()
    for col in NUMBER_COLUMNS:
        out[col] = pd.to_numeric(out[col], errors="coerce")
    return out


def normalise_region(df: pd.DataFrame) -> pd.DataFrame:
    """'  NORTH ' -> 'North'. Unknown regions become 'Unknown'."""
    out = df.copy()
    out["region"] = out["region"].astype(str).str.strip().str.title()
    out.loc[~out["region"].isin(VALID_REGIONS), "region"] = "Unknown"
    return out


def drop_invalid_rows(df: pd.DataFrame) -> pd.DataFrame:
    """Remove rows whose age or income cannot be real."""
    ok = df["age"].between(18, 100) & ~(df["income"] < 0)
    return df.loc[ok].reset_index(drop=True)


def fill_missing(df: pd.DataFrame) -> pd.DataFrame:
    """Median-impute income and employment_years."""
    out = df.copy()
    for col in ("income", "employment_years"):
        out[col] = out[col].fillna(out[col].median())
    return out


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Full cleaning step used by training, the Airflow DAG and CI."""
    return fill_missing(drop_invalid_rows(normalise_region(to_numbers(df))))


def main() -> None:
    p = argparse.ArgumentParser(description="Clean the raw loan data")
    p.add_argument("--src", type=Path, default=Path("data/raw/loans.csv"))
    p.add_argument("--out", type=Path, default=Path("data/processed/loans_clean.csv"))
    a = p.parse_args()
    a.out.parent.mkdir(parents=True, exist_ok=True)
    df = clean(pd.read_csv(a.src))
    df.to_csv(a.out, index=False)
    print(f"clean rows: {len(df):,} -> {a.out}")


if __name__ == "__main__":
    main()
