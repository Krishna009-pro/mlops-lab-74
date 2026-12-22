# P2: Tests that catch bad data before it reaches the model

**Request from Arjun Deshpande, Data Lead, Saffron Abacus Credit**

> Last month a branch sent us applications with an age typed as a word and an income typed with a comma. Our cleaning step crashed in the middle of the night and nobody knew why until morning. From today, `clean.py` must have tests, and those tests must run in CI on every push. Start with this week's batch from the branches: it is in `tests/data/incoming_batch.csv`.

| | |
|---|---|
| Syllabus | Practical 2: PyTest suite for data-cleaning functions, run in CI |
| CO | CO1 |
| Time | 2 hours |
| You finish when | `lab check p02` shows every gate as PASS |
| Demo video | [P2 step by step, 3 min](https://youtu.be/UqoCTd211XM) |

## What you learn

- A **unit test** checks one small function with a known input and a known answer. If someone breaks the function later, the test fails and says where.
- An **integration test** checks several parts working together: here, the whole `clean()` step on a real batch.
- A **property-based test** (Hypothesis) does not use one fixed input. It generates hundreds of inputs and checks a rule that must always hold, such as "the region is always one of six known values".
- **Coverage** is the share of code lines your tests run. It shows which lines no test has ever touched. It does not prove the tests are good, which is why `lab check` also plants bugs to see if your tests notice.
- A **CI test job** runs the tests on every push, so a broken cleaning step is caught minutes after the push, not at night in production.

## Core (everyone)

### 1. Bring in this week's files

```bash
lab start p02
lab variant
```

This adds `tests/test_clean.py` (two example tests and five TODO) and **your personal** `tests/data/incoming_batch.csv`. `lab variant` tells you how many applications your batch has and how many must remain after cleaning.

### 2. Look at the batch before you test it

```bash
cat tests/data/incoming_batch.csv
```

Find the problems by eye: an age that is impossible or written as a word, a negative income, a number written with a comma, an empty cell, a region with odd spaces or capitals. Write them in your notebook. Your batch differs from your friends' batches.

### 3. Add the coverage tool and install

Open `pyproject.toml` and add `"pytest-cov>=7.0"` to the `dev` list:

```toml
dev = ["black==26.10.1", "flake8==7.5.0", "pytest>=9.0", "hypothesis>=6.150", "pytest-cov>=7.0", "httpx2>=2.16"]
```

Then install again:

```bash
pip install -e ".[dev]"
```

### 4. Run the two example tests

```bash
pytest -v
```

The first test passes. The second one, `test_clean_handles_incoming_batch`, **fails** with a `TypeError`. Read the last lines of the error: `clean()` crashed on your batch. A test has found a real bug before any customer did. Do not fix it yet.

### 5. Write the five tests

Open `tests/test_clean.py`. Each TODO says what the test must check. Write them one at a time and run `pytest -v` after each. Use the two examples as a pattern: a test is a function whose name starts with `test_`, it calls the code, and `assert` states what must be true.

Example for TODO 1:

```python
def test_drop_invalid_rows_removes_bad_age_and_income(raw):
    out = drop_invalid_rows(raw)
    assert len(out) == 2
    assert out["age"].between(18, 100).all()
```

Add the names you use to the import line at the top, for example `drop_invalid_rows` and `fill_missing`. For TODO 4 use the number of rows from `lab variant`. For TODO 5 add the two Hypothesis imports shown in the comment.

### 6. Make CI run the tests

Open `.github/workflows/ci.yml`. In the lint job, change `src` to `src tests` in both the Black and the Flake8 step, so your tests are formatted and linted too. Then add a second job at the end of the file, at the same indentation as `lint:`:

```yaml
  test:
    needs: lint
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"
          cache: pip
      - run: pip install -e ".[dev]"
      - name: PyTest with coverage
        run: pytest -v --cov=loanrisk.clean --cov-report=term-missing --cov-fail-under=70
```

`needs: lint` means the tests run only after the lint job passes. `--cov-fail-under=70` turns the job red when the tests cover less than 70 % of `clean.py`.

### 7. Push and watch the test job fail

```bash
black src tests
flake8 src tests
git add .
git commit -m "P2: tests for the cleaning code and a test job in CI"
git push
```

In the **Actions** tab, the lint job turns green and the **test** job turns **red**. Open it and find the same `TypeError` you saw in step 4. `lab check p02` looks for this red test run.

### 8. Fix the cleaning code

Open `src/loanrisk/clean.py`. Text in a number column must become a missing value, so the existing rules can handle it: a missing age is dropped as invalid, a missing income or experience is filled with the median. Add this function below `VALID_REGIONS`:

```python
NUMBER_COLUMNS = ("age", "income", "employment_years")


def to_numbers(df: pd.DataFrame) -> pd.DataFrame:
    """Text in a number column ("forty", "52,300", "unknown") becomes missing."""
    out = df.copy()
    for col in NUMBER_COLUMNS:
        out[col] = pd.to_numeric(out[col], errors="coerce")
    return out
```

and call it first in `clean()`:

```python
    return fill_missing(drop_invalid_rows(normalise_region(to_numbers(df))))
```

Run the tests with coverage:

```bash
pytest -v --cov=loanrisk.clean --cov-report=term-missing
```

All seven tests pass. The `Missing` column lists the lines no test has run.

### 9. Push again and get a green run

```bash
git add .
git commit -m "P2: treat text in number columns as missing"
git push
```

Wait for both jobs to turn **green**, then:

```bash
lab check p02
```

## Experiment (try and record)

Record each result in your notebook: what you changed, what you saw.

1. Comment out the call to `to_numbers` and run `pytest -v`. Which tests fail? Put it back.
2. In `fill_missing`, change `median()` to `mean()`. Do any tests fail? What does that tell you about your tests?
3. Add `@settings(max_examples=500)` (from `hypothesis import settings`) above the property test. How much longer does it take?
4. Write a test for `main()` using pytest's `tmp_path` fixture: write a small CSV, call `main()` with `--src` and `--out` (set `sys.argv` with `monkeypatch`), and check the output file. What is the coverage now? Raise `--cov-fail-under` to 95.

## Challenge (optional)

`"52,300"` is a real income written with a comma, but `to_numbers` throws it away as missing. Write a test first that expects `52300`, watch it fail, then change `to_numbers` so the test passes and every other test still passes. This order, test first and code second, is called test-driven development.

## What `lab check p02` checks

| Gate | |
|---|---|
| At least 7 tests in `tests/` | the two examples plus your five |
| A Hypothesis property test | a function with `@given` |
| All tests pass on your machine | |
| `clean()` handles your incoming batch | right number of rows, numbers numeric, nothing missing |
| Your tests catch 5 planted bugs | `lab check` breaks `clean.py` five ways; your tests must fail each time |
| Tests cover at least 70 % of `clean.py` | |
| The workflow lints `src tests` and runs `pytest` with `--cov-fail-under` | |
| Black and Flake8 pass on `src` and `tests` | |
| Everything is committed and pushed | |
| The GitHub run for your latest commit is green | |
| A run with a failed **test** job exists | you saw the tests catch the bug in CI |
