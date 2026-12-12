<!-- landing-page -->
# Paired binary testing: exact McNemar

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../33-paired-evals/README.md)

> **Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)** — the complete textbook treatment, with the story, the definitions, worked examples, the code explained line by line, the failure modes, the derivations, and exercises Q1–Q5 with full solutions.

**L5 · 90–180 min · Python 3.11+ standard library**

## What you will learn

- Why only the disagreements carry evidence when two systems are judged on the same cases.
- The paired table: cells a, b, c, d, and why the test reads only b and c.
- The marginal difference (new-only minus old-only, over N) as the effect, and the exact p-value as the evidence.
- How the binomial tail gives the exact two-sided p-value, and why the chi-square approximation is too optimistic when discordant pairs are few.
- Why an unpaired test on paired data is the wrong test, not the safe one.

## What you need

- Python 3.11 or newer, standard library only.
- No GPU, no API key, no account, no network access.
- A terminal and a text editor.
- About 90–180 minutes, including the exercises.

## Where this lesson sits

- Builds on: [Lesson 33, paired evals](../33-paired-evals/README.md), and [Lesson 85, ECE](../85-ece/README.md), which scores one system where this chapter compares two.
- Leads to: [Lesson 87, error budgets](../87-error-budget/README.md), where a p-value stops being the question and a burn rate becomes it.
- In the textbook arc, this is the chapter on deciding between two systems with the same cases: the delta, the disagreements, and the exact test that conditions on them.

## Done means

- All lab tests pass (see below).
- You can build the paired table for a hundred cases by hand and compute the delta and the exact p-value.
- You can explain, in your own words, why the concordant cells never enter the computation.
- You can state when the paired test is the right test and what to do when the pairs are clustered.

## Run the lab

1. Read [test_lab.py](test_lab.py): each test names the contract it protects.
2. Implement `mcnemar(old, new)` in [exercise.py](exercise.py).
3. Run the tests against your implementation:

```bash
python scripts/check.py 86-mcnemar --exercise
```

4. Compare with the reference implementation:

```bash
python scripts/check.py 86-mcnemar
```

The second command runs the same tests against [solution.py](solution.py).

## After the lab

- Read [DEEP_DIVE.md](DEEP_DIVE.md) for the advanced companion to this chapter.
- Continue to [Lesson 87, error budgets](../87-error-budget/README.md).

## Files

- [TEXTBOOK.md](TEXTBOOK.md) — the full chapter. Start here.
- [exercise.py](exercise.py) — the lab: implement the exact McNemar test.
- [solution.py](solution.py) — the reference implementation.
- [test_lab.py](test_lab.py) — the tests your implementation must pass.
- [DEEP_DIVE.md](DEEP_DIVE.md) — advanced reading: paired intervals, clustered pairs, and a layered experiment.
