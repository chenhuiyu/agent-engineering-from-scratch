<!-- landing-page -->
# Calibrated confidence and selective prediction

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../36-model-routing/README.md)

> **Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)** — the complete textbook treatment, with the story, the definitions, worked examples, the code explained line by line, the failure modes, the derivations, and exercises Q1–Q5 with full solutions.

**L5 · 90–150 min · Python 3.11+ standard library**

## What you will learn

- How one number scores a whole set of confidences: the Brier score.
- Calibration versus discrimination: whether the numbers mean what they say, and whether they order right above wrong.
- Coverage and selective risk: what a threshold accepts, and what it costs to refuse the rest.
- Why raising the threshold can raise the risk when the ranking is wrong.
- Why honesty is the optimal strategy for a proper scoring rule, and how to price an exaggeration.

## What you need

- Python 3.11 or newer, standard library only.
- No GPU, no API key, no account, no network access.
- A terminal and a text editor.
- About 90–150 minutes, including the exercises.

## Where this lesson sits

- Builds on: [Lesson 36, model routing](../36-model-routing/README.md), where a confidence number first steers a decision.
- Leads to: [Lesson 46, grouped eval splits](../46-grouped-eval-splits/README.md), which keeps the evaluation itself honest.
- In the textbook arc, this is the first of two chapters on trusting a number: scoring confidences here (45), then splitting data so the score means something (46).

## Done means

- All lab tests pass (see below).
- You can compute the Brier score, coverage, and selective risk of four rows by hand, without looking at the table.
- You can explain, in your own words, why the risk of an empty accepted set is undefined rather than zero.
- You can state when a threshold helps and when it only harvests a ranking that is already broken.

## Run the lab

1. Read [test_lab.py](test_lab.py): each test names the contract it protects.
2. Implement `metrics(rows, threshold)` in [exercise.py](exercise.py).
3. Run the tests against your implementation:

```bash
python scripts/check.py 45-calibration-abstention --exercise
```

4. Compare with the reference implementation:

```bash
python scripts/check.py 45-calibration-abstention
```

The second command runs the same tests against [solution.py](solution.py).

## After the lab

- Read [DEEP_DIVE.md](DEEP_DIVE.md) for the advanced companion to this chapter.
- Continue to [Lesson 46, grouped eval splits](../46-grouped-eval-splits/README.md).

## Files

- [TEXTBOOK.md](TEXTBOOK.md) — the full chapter. Start here.
- [exercise.py](exercise.py) — the lab: implement the confidence metrics.
- [solution.py](solution.py) — the reference implementation.
- [test_lab.py](test_lab.py) — the tests your implementation must pass.
- [DEEP_DIVE.md](DEEP_DIVE.md) — advanced reading: risk–coverage curves, recalibration, and a layered experiment.
