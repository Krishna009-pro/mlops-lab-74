"""Tests for src/loanrisk/clean.py.

Run them with:  pytest -v
Two tests are written for you. Write the five marked TODO, one at a time, and run
pytest after each one.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from loanrisk.clean import clean, normalise_region

INCOMING = Path(__file__).parent / "data" / "incoming_batch.csv"


@pytest.fixture
def raw():
    """A tiny hand-made table: every row has one thing to clean."""
    return pd.DataFrame(
        {
            "age": [25, 150, 40, 33],
            "income": [50000.0, 60000.0, -100.0, np.nan],
            "employment_years": [2.0, np.nan, 10.0, 5.0],
            "region": [" NORTH ", "west", "Mars", "East"],
        }
    )


# Example 1: a unit test checks one small function with a known input.
def test_normalise_region_fixes_case_and_spaces(raw):
    out = normalise_region(raw)
    assert out["region"].tolist() == ["North", "West", "Unknown", "East"]


# Example 2: this week's real batch from the branches (personal to your roll number).
def test_clean_handles_incoming_batch():
    out = clean(pd.read_csv(INCOMING))
    assert len(out) > 0
    assert out[["age", "income", "employment_years"]].notna().all().all()


# TODO 1: test_drop_invalid_rows_removes_bad_age_and_income
#   drop_invalid_rows(raw) keeps 2 rows, and every age left is between 18 and 100.

# TODO 2: test_fill_missing_leaves_no_nulls
#   after fill_missing(raw), income and employment_years have no missing value.

# TODO 3: test_clean_does_not_modify_input
#   keep a copy of raw, call clean(raw), then
#   pd.testing.assert_frame_equal(raw, copy) must pass.

# TODO 4: test_incoming_batch_rows_are_valid
#   after clean() of the incoming batch: ages 18 to 100, no negative income, and the
#   number of rows that `lab variant` says must remain.

# TODO 5: a property test with Hypothesis
#   from hypothesis import given
#   from hypothesis import strategies as st
#   @given(st.lists(st.text(max_size=12), min_size=1, max_size=30))
#   whatever text arrives in region, normalise_region returns only
#   North, South, East, West, Central or Unknown.
