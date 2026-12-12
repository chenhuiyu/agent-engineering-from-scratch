<!-- landing-page -->
# Unbiased finite-sample pass@k

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../46-grouped-eval-splits/README.md)

> **Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)** — the complete textbook treatment, with the story, the definitions, worked examples, the code explained line by line, the failure modes, the derivations, and exercises Q1–Q5 with full solutions.

**L5 · 90–180 min · Python 3.11+ standard library**

## What you will learn

- How to estimate the chance that at least one of k tries is correct, from a fixed pool of samples.
- Why the naive with-replacement formula underestimates, and when the gap is largest.
- Why the estimator is unbiased for fresh draws, and what exchangeability assumes.
- How the estimate grows with k, why the gains diminish, and when it hits 1.0 by arithmetic.
- How to report pass@k honestly: pool size, correct count, k, and aggregation.

## What you need

- Python 3.11 or newer, standard library only.
- No GPU, no API key, no account, no network access.
- A terminal and a text editor.
- About 90–180 minutes, including the exercises.

## Where this lesson sits

- Builds on: [Lesson 46, grouped eval splits](../46-grouped-eval-splits/README.md), which keeps the evaluation itself honest.
- Leads to: [Lesson 63, MaxSim](../63-maxsim/README.md), which scores candidates against each other.
- In the textbook arc, this is the first of three chapters on sampling and selection: measuring what is in the pile here (62), voting over it in Lesson 75, and picking from it with a verifier in Lesson 76.

## Done means

- All lab tests pass (see below).
- You can count the ten pairs for a five-sample pool by hand and explain why three of them are all wrong.
- You can compute pass@k by the product form without the binomial coefficients.
- You can explain why the naive formula underestimates, and when the gap is largest.
- You can state when a pass@k of 1.0 says something about the model and when it only says something about the counting.

## Run the lab

1. Read [test_lab.py](test_lab.py): each test names the contract it protects.
2. Implement `pass_at_k(n, c, k)` in [exercise.py](exercise.py).
3. Run the tests against your implementation:

```bash
python scripts/check.py 62-pass-at-k --exercise
```

4. Compare with the reference implementation:

```bash
python scripts/check.py 62-pass-at-k
```

The second command runs the same tests against [solution.py](solution.py).

## After the lab

- Read [DEEP_DIVE.md](DEEP_DIVE.md) for the advanced companion to this chapter.
- Continue to [Lesson 63, MaxSim](../63-maxsim/README.md).

## Files

- [TEXTBOOK.md](TEXTBOOK.md) — the full chapter. Start here.
- [exercise.py](exercise.py) — the lab: implement the pass@k estimator.
- [solution.py](solution.py) — the reference implementation.
- [test_lab.py](test_lab.py) — the tests your implementation must pass.
- [DEEP_DIVE.md](DEEP_DIVE.md) — advanced reading: combinatorics, estimators, dependence, and a layered experiment.
