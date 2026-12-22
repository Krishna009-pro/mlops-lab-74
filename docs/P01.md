# P1: Every push is checked automatically

**Request from Meera Kulkarni, Engineering Lead, Saffron Abacus Credit**

> Our risk team keeps pushing untidy code, and reviewers waste time on spaces and unused imports. From today, every push to `main` and every pull request must be checked by a machine. Use Black for formatting and Flake8 for linting, and make the check visible on GitHub. Start with the `risk_band.py` module the risk team sent us.

| | |
|---|---|
| Syllabus | Practical 1: Git repository with a GitHub Actions workflow running Flake8 and Black on every push and pull request |
| CO | CO1 |
| Time | 2 hours |
| You finish when | `lab check p01` shows every gate as PASS |
| Demo video | [P1 step by step, 3 min](https://youtu.be/7gM3DIFosyU) |

## What you learn

- **Continuous Integration (CI):** every change pushed to GitHub is checked by a machine within minutes.
- A **workflow** is a YAML file in `.github/workflows/`. It has triggers (`on:`), jobs, and steps. GitHub runs it on a fresh computer called a **runner**.
- **Black** is a formatter: it rewrites layout (spaces, quotes, line breaks) and never changes what the code does. In CI it runs with `--check`, which only reports.
- **Flake8** is a linter: it finds problems a formatter cannot fix, such as unused imports or a bare `except:`. You fix those yourself.

## Core (everyone)

### 1. Bring in this week's files

Open your codespace and run:

```bash
lab start p01
```

This adds the project (`pyproject.toml`, `.flake8`, the `src/loanrisk` package) and **your personal** `src/loanrisk/risk_band.py`. Its problems and its score limits come from your roll number, so it differs from your friends' files. See your limits with `lab variant`.

### 2. Install the project with its tools

```bash
pip install -e ".[dev]"
```

### 3. Write the workflow

Create the file `.github/workflows/ci.yml` (create the folders too) with this content:

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:

jobs:
  lint:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"
      - run: pip install black==26.10.1 flake8==7.5.0
      - name: Black (formatting)
        run: black --check --diff src
      - name: Flake8 (linting)
        run: flake8 src
```

Read it line by line: when does it run, on which machine, and what does each step do?

### 4. Push and watch it fail

```bash
git add .
git commit -m "P1: add project and CI workflow"
git push
```

Open your repository on GitHub, then the **Actions** tab. The run turns **red**, because `risk_band.py` is untidy. Open the run and read which step failed and why. This red run is part of the practical: `lab check p01` looks for it.

### 5. Fix the code

Run the same checks in the terminal:

```bash
black --check src
flake8 src
```

Let Black fix the layout, then check again:

```bash
black src
flake8 src
```

Black fixed the spaces but not everything. Fix each remaining Flake8 message in `risk_band.py` by hand. Run `flake8 src` until it prints nothing. Do not change what the function returns.

### 6. Push again and get a green run

```bash
git add .
git commit -m "P1: fix lint problems in risk_band"
git push
```

Wait for the run in the **Actions** tab to turn **green**, then:

```bash
lab check p01
```

## Experiment (try and record)

Record each result in a small table in your notebook: what you changed, what CI showed.

1. Change `python-version` to `"3.13"`. Does the run still pass?
2. Turn the job into a matrix that runs on both 3.12 and 3.13. How many jobs appear?
3. Remove `--check` from the Black step. Why is the run now green even with untidy code, and why is that dangerous?
4. In your first red run, the Flake8 step was **skipped** because Black failed first. Add `if: always()` to the Flake8 step and push untidy code again. What do you see now, and why is it more useful?

## Challenge (optional)

Create a branch, add an unused import, and open a pull request to `main`. Show that the pull request page displays the failed check before merging. Then fix it on the branch and watch the check turn green.

## What `lab check p01` checks

| Gate | |
|---|---|
| Workflow file exists in `.github/workflows` | |
| It runs on `push` and `pull_request` | |
| It has a `black --check` step and a `flake8 src` step | |
| Black and Flake8 pass on your machine | |
| `risk_band` still gives your roll's bands | so the problems were fixed, not deleted |
| The GitHub run for your latest commit is green | |
| A red run exists in your history | you saw the check fail before fixing |
