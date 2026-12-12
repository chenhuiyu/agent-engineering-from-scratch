<!-- landing-page -->
# SLO error budgets and burn rates

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../15-observability/README.md)

> **Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)** — the complete textbook treatment, with the story, the definitions, worked examples, the code explained line by line, the failure modes, the derivations, and exercises Q1–Q5 with full solutions.

**L4 · 90–180 min · Python 3.11+ standard library**

## What you will learn

- Why an SLO is a budget, not a threshold: a definite number of failures allowed per window.
- The burn rate as a speedometer: observed error rate divided by allowed error rate.
- Why a burn rate alone is not a countdown, and how duration and window turn it into damage.
- Multi-window alerting: a fast window to detect, a slow window to confirm, and a minimum-requests floor.
- Why availability, correctness, and latency need separate budgets with written-down denominators.

## What you need

- Python 3.11 or newer, standard library only.
- No GPU, no API key, no account, no network access.
- A terminal and a text editor.
- About 90–180 minutes, including the exercises.

## Where this lesson sits

- Builds on: [Lesson 15, observability](../15-observability/README.md), and [Lesson 86, McNemar](../86-mcnemar/README.md), where a p-value was the question and here a burn rate becomes it.
- Leads to: [Lesson 88, fair queue](../88-fair-queue/README.md), where one budget becomes a queue shared between many.
- In the textbook arc, this is the chapter on watching one system against its budget: what is allowed, what remains, and how fast it is burning.

## Done means

- All lab tests pass (see below).
- You can compute the allowed failures, the remaining budget, and the burn rate of a window by hand.
- You can explain, in your own words, why the burn rate at zero requests is undefined rather than zero.
- You can state when a burn rate deserves a page and when it deserves a shrug.

## Run the lab

1. Read [test_lab.py](test_lab.py): each test names the contract it protects.
2. Implement `budget(total, failures, slo)` in [exercise.py](exercise.py).
3. Run the tests against your implementation:

```bash
python scripts/check.py 87-error-budget --exercise
```

4. Compare with the reference implementation:

```bash
python scripts/check.py 87-error-budget
```

The second command runs the same tests against [solution.py](solution.py).

## After the lab

- Read [DEEP_DIVE.md](DEEP_DIVE.md) for the advanced companion to this chapter.
- Continue to [Lesson 88, fair queue](../88-fair-queue/README.md).

## Files

- [TEXTBOOK.md](TEXTBOOK.md) — the full chapter. Start here.
- [exercise.py](exercise.py) — the lab: implement the error budget.
- [solution.py](solution.py) — the reference implementation.
- [test_lab.py](test_lab.py) — the tests your implementation must pass.
- [DEEP_DIVE.md](DEEP_DIVE.md) — advanced reading: multi-window alerts, window design, and a layered experiment.
