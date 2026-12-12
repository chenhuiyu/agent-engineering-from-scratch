<!-- landing-page -->
# Best-of-N with an independent verifier

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../75-self-consistency/README.md)

> **Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)** — the complete textbook treatment, with the story, the definitions, worked examples, the code explained line by line, the failure modes, the derivations, and exercises Q1–Q5 with full solutions.

**L5 · 90–180 min · Python 3.11+ standard library**

## What you will learn

- How to select the highest verifier score from a candidate stream under a hard budget.
- Why the budget caps what the selector ever sees, and why a score beyond the budget is never checked.
- What the oracle ceiling is, how the gap to it defines verifier regret, and when the pool is the problem.
- Why the maximum of noisy scores grows with N even when true quality does not.
- How to report selection honestly: selected accuracy, oracle, regret, and cost.

## What you need

- Python 3.11 or newer, standard library only.
- No GPU, no API key, no account, no network access.
- A terminal and a text editor.
- About 90–180 minutes, including the exercises.

## Where this lesson sits

- Builds on: [Lesson 62, pass@k](../62-pass-at-k/README.md), which measures the oracle ceiling, and [Lesson 75, self-consistency](../75-self-consistency/README.md), which votes instead of scoring.
- Leads to: [Lesson 77, A\* graph search](../77-a-star/README.md), where selection becomes a path through a graph.
- In the textbook arc, this is the third of three chapters on sampling and selection: measuring the pool in Lesson 62, voting over it in Lesson 75, and picking from it with a verifier here (76).

## Done means

- All lab tests pass (see below).
- You can trace selection on two candidates with budgets 1 and 2 and explain why the answers differ.
- You can compute the oracle success rate for p = 0.3 and N = 4, and the regret of a first-candidate selector.
- You can explain why a NaN beyond the budget never raises.
- You can state when a rising selected score means something and when it only means N grew.

## Run the lab

1. Read [test_lab.py](test_lab.py): each test names the contract it protects.
2. Implement `select(candidates, budget)` in [exercise.py](exercise.py).
3. Run the tests against your implementation:

```bash
python scripts/check.py 76-best-of-n --exercise
```

4. Compare with the reference implementation:

```bash
python scripts/check.py 76-best-of-n
```

The second command runs the same tests against [solution.py](solution.py).

## After the lab

- Read [DEEP_DIVE.md](DEEP_DIVE.md) for the advanced companion to this chapter.
- Continue to [Lesson 77, A\* graph search](../77-a-star/README.md).

## Files

- [TEXTBOOK.md](TEXTBOOK.md) — the full chapter. Start here.
- [exercise.py](exercise.py) — the lab: implement the budgeted selector.
- [solution.py](solution.py) — the reference implementation.
- [test_lab.py](test_lab.py) — the tests your implementation must pass.
- [DEEP_DIVE.md](DEEP_DIVE.md) — advanced reading: order statistics, verifier selection bias, and a layered experiment.
