# P3: Version a 1 GB dataset with DVC and pull it in CI

**Request from Kavya Iyer, Head of Model Risk, Saffron Abacus Credit**

> The auditors asked a simple question: which exact data trained the model we used in October? We could not answer. The file had been overwritten twice, and it is far too big for Git. From today, every dataset we train on must be versioned: a small pointer in Git, the data itself in storage, and anybody (including our CI) must be able to get back the exact same bytes.

| | |
|---|---|
| Syllabus | Practical 3: DVC on a multi-GB dataset, push to a remote, pull elsewhere |
| CO | CO2 |
| Time | 2 hours |
| You finish when | `lab check p03` shows every gate as PASS |
| Demo video | [P3 step by step, 6 min](https://youtu.be/Os461bLqzfo) |

## What you learn

- **Git is for code, not for big data.** A 1 GB file in Git makes every clone slow and stays in the history for ever.
- **DVC (Data Version Control)** splits a dataset in two. The data goes to a **cache** on your machine and then to a **remote** storage. Git keeps only a tiny **pointer file** (`.dvc`) with the file's **MD5 hash** and size.
- An **MD5 hash** is a 32-character fingerprint of a file. Change one byte and the hash changes completely, so two files with the same hash are the same file.
- Because a commit pins both the code and the data hash, anybody who checks out that commit and runs `dvc pull` gets byte-for-byte the same data. Going back to an old version is `git checkout` of the old pointer followed by `dvc checkout`.
- **Azure Blob Storage** stores your large dataset in a container (`dvc`). DVC pushes and pulls blobs using your storage account name and connection string.
- A **secret** is a value GitHub keeps hidden and gives to a workflow at run time. Connection strings and keys never go into a file in Git.

## Core (everyone)

### 1. Bring in this week's guide and see your values

```bash
lab start p03
lab variant
```

The P3 line tells you **your** number of rows, your seed and your drift. Every student's dataset is different, so every student's MD5 is different.

### 2. Install DVC

```bash
pip install "dvc[azure]==3.67.1"
dvc --version
```

### 3. Generate version 1 of your dataset

Copy the **v1** command from `lab variant`. For roll 98 it is:

```bash
python -m loanrisk.generate --rows 18250000 --seed 3098 --out data/raw/loans_big.csv
ls -lh data/raw/
```

It takes about a minute and writes a file of about 1 GB. Try `git add data/raw/loans_big.csv`: Git refuses, because `.gitignore` already keeps CSV files out of Git.

### 4. Create your Azure Blob Storage and copy your connection string

1. Sign up for Azure for Students using your college email at [azure.microsoft.com/free/students](https://azure.microsoft.com/free/students).
2. Open [portal.azure.com](https://portal.azure.com) and create a **Storage account** in resource group `mlops-lab` (name format: `saffron<roll><initials>`, region: **East Asia**, Performance: **Standard**, Redundancy: **Locally redundant storage (LRS)**).
3. Inside your storage account, go to **Data storage → Containers**, click **+ Add container**, and create a private container named `dvc`.
4. Go to **Security + networking → Access keys**, click **Show** next to **Connection string** under `key1`, and copy it. Treat it like a password.

### 5. Tell DVC where the storage is

Replace `<account>` with your storage account name (for example, `saffron74kp`):

```bash
dvc init
dvc remote add -d storage azure://dvc
dvc remote modify storage account_name <account>
cat .dvc/config
```

Now give DVC the connection string. The first line asks for it without showing it: paste the connection string and press Enter (nothing appears on the screen, which is normal). `--local` writes it into `.dvc/config.local`, a file DVC never lets Git commit:

```bash
read -s -p "Connection string: " KEY; echo
dvc remote modify --local storage connection_string "$KEY"
```

Typing the connection string straight into a command would leave it in your shell history; `read -s` does not.

### 6. Track the file

```bash
dvc add data/raw/loans_big.csv
cat data/raw/loans_big.csv.dvc
```

The pointer file holds the `md5` and the `size` of your data. Write the MD5 in your notebook. DVC has copied the data into `.dvc/cache`. The CSV itself stays out of Git because `.gitignore` already lists `data/**/*.csv`.

### 7. Push the data, then the pointer

```bash
dvc push
```

About two minutes later the data is in your Azure Blob Storage. Open **Containers → dvc** in the Azure portal: it now holds a folder `files` with your data. Now commit only the small files:

```bash
git add .gitignore .dvc/config .dvc/.gitignore .dvcignore data/raw/loans_big.csv.dvc
git commit -m "P3: track the 1 GB dataset with DVC (version 1)"
git push
```

Your GitHub repository has grown by a few hundred bytes, not by 1 GB.

### 8. Let CI pull the data and check the MD5

Create `.github/workflows/data.yml`:

```yaml
name: data
on:
  push:
    paths: ["data/**.dvc", ".dvc/config", ".github/workflows/data.yml"]
  workflow_dispatch:

jobs:
  pull:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"
          cache: pip
      - run: pip install "dvc[azure]==3.67.1"
      - name: Pull the data from Azure
        env:
          AZURE_STORAGE_CONNECTION_STRING: ${{ secrets.AZURE_STORAGE_CONNECTION_STRING }}
        run: dvc pull
      - name: Same bytes as the pointer
        run: |
          ls -lh data/raw/
          MD5=$(awk '/md5:/{print $3}' data/raw/loans_big.csv.dvc)
          echo "$MD5  data/raw/loans_big.csv" | md5sum -c -
```

The workflow runs only when a pointer, the DVC config or the workflow itself changes, so ordinary code pushes do not download 1 GB.

```bash
git add .github/workflows/data.yml
git commit -m "P3: CI pulls the data and checks the md5"
git push
```

### 9. Watch it fail, then add the secret

In the **Actions** tab, the **data** run turns **red**. Open the failed step: DVC fails with `Connection string is either blank or malformed.` because the runner has no key. `lab check p03` looks for this red run.

Add the connection string as a secret: on GitHub, open your repository, **Settings**, **Secrets and variables**, **Actions**, **New repository secret**. Name: `AZURE_STORAGE_CONNECTION_STRING`. Secret: your `key1` Azure connection string. Click **Add secret**.

Back in **Actions**, open the red run and click **Re-run jobs**, then **Re-run all jobs**. This time the run is **green**, and the last step prints `data/raw/loans_big.csv: OK`: a fresh machine got exactly your bytes.

### 10. Make version 2

The risk team receives new data with lower incomes (drift). Copy the **v2** command from `lab variant` (it adds `--shift`), then:

```bash
dvc add data/raw/loans_big.csv
cat data/raw/loans_big.csv.dvc
dvc push
git add data/raw/loans_big.csv.dvc
git commit -m "P3: dataset version 2 (drift)"
git push
```

The MD5 is new. The pointer changed, so the **data** workflow runs again and turns green.

### 11. Go back in time

Find the commit of version 1 and bring its data back:

```bash
git log --oneline -- data/raw/loans_big.csv.dvc
git checkout <v1-commit> -- data/raw/loans_big.csv.dvc
dvc checkout
md5sum data/raw/loans_big.csv
```

The MD5 is version 1's again. This is the auditors' answer. Return to version 2:

```bash
git checkout HEAD -- data/raw/loans_big.csv.dvc
dvc checkout
lab check p03
```

## Experiment (try and record)

Record each result in your notebook: what you did, what you saw.

1. Run `du -sh .dvc/cache data/raw`. Why is the cache about twice the size of the file?
2. Delete the data and its cached copies (`rm data/raw/loans_big.csv` and `rm -rf .dvc/cache`), then `dvc pull`. How long did it take, and is the MD5 the same?
3. Run `dvc diff HEAD~2` (or with the v1 commit). What does DVC report?
4. Open `.dvc/config` and `.dvc/config.local`. Which one would be dangerous to commit, and why?

## Challenge (optional)

Add a step to `data.yml` that reads the pulled file in chunks with pandas and prints the number of rows and the mean income. Run the workflow on version 1 and on version 2 (the **Run workflow** button uses the latest commit; check out the old pointer in a branch to run it on version 1). How much did the mean income drop? This is the kind of drift a model monitor must detect, which comes later in the course.

## What `lab check p03` checks

| Gate | |
|---|---|
| DVC installed | |
| DVC has a default Azure remote | `dvc remote add -d` |
| The remote points at your Azure container | `azure://dvc` and `account_name` |
| No key/connection string in Git | keys only in `.dvc/config.local` |
| `loans_big.csv` is tracked by DVC, never by Git | a `.dvc` pointer, and the CSV never committed |
| The dataset is yours | rows and seed from `lab variant`, about 1 GB |
| Your file matches its pointer | `dvc status` |
| Every version is in your Azure storage | `dvc push` for both versions |
| Two data versions committed | two different MD5s in the history of the pointer |
