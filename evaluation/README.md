# Evaluation

This folder measures everything listed in the Dataset and Evaluation Plan of the proposal.

## Important: the included dataset is a sample

The 15 resumes and 10 job descriptions here are **made up**, so you can run the evaluation straight away. They are clean and easy to read, so scores on them will look better than scores on real resumes. Do not report them as your final results. Replace them with your volunteer resumes and public job posts.

The human score columns are empty on purpose. Only real reviewers can fill them.

## Run it

Start from this folder, with the backend virtual environment, `GROQ_API_KEY` set and MongoDB reachable.

Windows:

```
..\backend\.venv\Scripts\python run_evaluation.py --pairs 3
```

macOS or Linux:

```
../backend/.venv/bin/python run_evaluation.py --pairs 3
```

Remove `--pairs 3` to run all 20 pairs. If Groq's rate limit is reached the script waits and continues. AI replies are saved in `results/cache.json`, so you can stop and start again. Use `--fresh` after changing a prompt, a threshold or the dataset.

Results are written to `results/report.md`.

## What gets measured

| Component | Metric | What you provide |
|---|---|---|
| Resume parsing | Precision, recall, F1 per field | `dataset/resumeLabels.json` |
| Job description analysis | Precision, recall, F1 | `dataset/jobLabels.json` |
| Matching score | Spearman correlation, mean absolute error | `reviewer1` and `reviewer2` in `dataset/pairs.csv`, 0 to 100 |
| Skill gap detection | Precision, recall, F1 | `missingSkills` in `dataset/pairs.csv` |
| Cover letters and suggestions | Human rating 1 to 5 | `dataset/ratings.csv`, created on the first run |
| System performance | Seconds, tokens, cost | Nothing |

Reviewers should score pairs before they see the system's score, or the correlation means nothing.

## Use your own data

1. Collect 15 to 20 resumes with `CONSENT_FORM.md` signed, and remove personal details.
2. Save them as `dataset/resumes/R01.pdf`, `R02.pdf` and so on. Replace the sample files.
3. Save 10 to 15 job posts as `dataset/jobs/J01.txt`, `J02.txt` and so on.
4. Edit the two label files and `dataset/pairs.csv` to match.

## Tune the matching thresholds

```
python tune_thresholds.py
python tune_thresholds.py --save
```

It tries every pair of thresholds on `dataset/skillPairs.csv` and keeps the one with the best macro F1. The labels in that file are a starting point, so have the team check them first.
