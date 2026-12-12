<!-- landing-page -->
# Evaluation leakage and grouped holdouts

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../33-paired-evals/README.md)

> **Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)** — the complete textbook treatment, with the story, the definitions, worked examples, the code explained line by line, the failure modes, the derivations, and exercises Q1–Q5 with full solutions.

**L5 · 90–150 min · Python 3.11+ standard library**

## What you will learn

- Why a row-random split can be a rehearsal rather than an evaluation.
- What a group is, and why no group may straddle the train/test boundary.
- Hash assignment: a split that is deterministic, order-independent, and stable when new groups arrive.
- How far a realized split can wander from the requested test fraction, and when to audit it.
- Connected components: grouping by every relation that links rows, not just one.

## What you need

- Python 3.11 or newer, standard library only.
- No GPU, no API key, no account, no network access.
- A terminal and a text editor.
- About 90–150 minutes, including the exercises.

## Where this lesson sits

- Builds on: [Lesson 33, paired evals](../33-paired-evals/README.md), and [Lesson 45, calibration](../45-calibration-abstention/README.md), which scores the numbers the split protects.
- Leads to: [Lesson 47, discounted returns](../47-discounted-returns/README.md), where the data is finally clean enough to learn from.
- In the textbook arc, this is the second of two chapters on trusting a number: scoring confidences (45), then splitting data so the score means something (46).

## Done means

- All lab tests pass (see below).
- You can split a grouped dataset by hand and state which groups land in test.
- You can explain, in your own words, why reversing the input order changes nothing.
- You can state when a realized test fraction is ordinary luck and when it deserves an audit.

## Run the lab

1. Read [test_lab.py](test_lab.py): each test names the contract it protects.
2. Implement `split(rows, seed, test_fraction)` in [exercise.py](exercise.py).
3. Run the tests against your implementation:

```bash
python scripts/check.py 46-grouped-eval-splits --exercise
```

4. Compare with the reference implementation:

```bash
python scripts/check.py 46-grouped-eval-splits
```

The second command runs the same tests against [solution.py](solution.py).

## After the lab

- Read [DEEP_DIVE.md](DEEP_DIVE.md) for the advanced companion to this chapter.
- Continue to [Lesson 47, discounted returns](../47-discounted-returns/README.md).

## Files

- [TEXTBOOK.md](TEXTBOOK.md) — the full chapter. Start here.
- [exercise.py](exercise.py) — the lab: implement the grouped split.
- [solution.py](solution.py) — the reference implementation.
- [test_lab.py](test_lab.py) — the tests your implementation must pass.
- [DEEP_DIVE.md](DEEP_DIVE.md) — advanced reading: leakage graphs, component splits, and a layered experiment.
