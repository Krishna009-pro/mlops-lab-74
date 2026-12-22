# Saffron Abacus Credit: MLOps Lab

Saffron Abacus Credit is a fictional Pune lender of small personal loans. Over this semester you will build its loan risk system as a real ML pipeline: tested, versioned, containerised, orchestrated, scanned and released automatically.

Everything happens in **your own copy** of this repository, in a GitHub codespace. Each week you bring in that week's files with `lab start pXX`, follow `docs/PXX.md`, and finish when `lab check pXX` passes.

## P0: Set up your workspace

Watch first: [P0 demo video (2 min)](https://youtu.be/5ryNV2tJsu8)

1. Click **Use this template**, then **Create a new repository**.
2. Name it `mlops-lab-<your roll number>`, keep it **Public**, and click **Create repository**.
3. In your new repository, click **Code**, open the **Codespaces** tab and click **Create codespace on main**.
4. When the editor opens, click **Trust Folder & Continue**, then run in the terminal:

```bash
lab init <your roll number>
lab doctor
git add lab.json
git commit -m "P0: set roll number"
git push
lab check p00
```

5. Fill the **[registration form](https://docs.google.com/forms/d/e/1FAIpQLSfhEpaYlIjLDBawhQX6RKWetMZVPnDCKvubPjMwRxPhXZ2ipA/viewform)** once: roll number, full name, GitHub username and your repository link.
6. Set your Codespaces idle timeout to 30 minutes (GitHub Settings, Codespaces).
7. Stop your codespace at the end of every session (github.com/codespaces, the ... button, Stop codespace).

## Practicals

| | Practical | Start with | Demo video |
|---|---|---|---|
| P0 | Set up your workspace | the steps above | [2 min](https://youtu.be/5ryNV2tJsu8) |
| P1 | Every push is checked automatically: GitHub Actions with Black and Flake8 | `lab start p01` | [3 min](https://youtu.be/7gM3DIFosyU) |
| P2 | Tests that catch bad data: PyTest, Hypothesis and coverage in CI | `lab start p02` | [3 min](https://youtu.be/UqoCTd211XM) |

Later practicals appear here in their week.

## Lab manual

The manual comes one practical at a time. Print the front part once and each chapter in its week, read it before the lab, and bring it with your journal.

| | File |
|---|---|
| Front part (index, evaluation, rules, how every practical works) | [00_Front_Part.pdf](manual/00_Front_Part.pdf) |
| P0 Set up your workspace | [P0_Manual_Chapter.pdf](manual/P0_Manual_Chapter.pdf) |
| P1 CI with Black and Flake8 | [P1_Manual_Chapter.pdf](manual/P1_Manual_Chapter.pdf) |
| P2 Tests that catch bad data | [P2_Manual_Chapter.pdf](manual/P2_Manual_Chapter.pdf) |

## The `lab` command

| Command | What it does |
|---|---|
| `lab init <roll>` | saves your roll number |
| `lab doctor` | checks that your workspace is ready |
| `lab start pXX` | brings this week's files into your repository |
| `lab variant` | shows your personal values |
| `lab check pXX` | checks the gates of a practical |
| `lab update` | gets the newest version of the `lab` tool |
