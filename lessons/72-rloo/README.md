<!-- landing-page -->
# RLOO: the baseline that leaves your own reward out

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../51-grpo-advantages/README.md)

> **Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)** — the complete textbook treatment, with the story, the definitions, hand-computed advantages, the code explained line by line, the failure modes, the derivations, and exercises Q1–Q5 with full solutions.

**L5 · 90–150 min · Python 3.11+ standard library**

## What you will learn

- How a leave-one-out baseline compares each sample against the other samples in its group.
- Why the RLOO advantages are the centered rewards scaled up by a factor set by the group size — larger, not smaller.
- Why inclusive centering shrinks the gradient by a fixed fraction set by the group size, and how the measurement proves it.
- Why RLOO reduces variance at a group of four but doubles it at a group of two.
- Why correlated completions collapse the estimator to exactly zero.

## What you need

- Python 3.11 or newer, standard library only.
- No GPU, no API key, no account, no network access.
- A terminal and a text editor.
- About 90–150 minutes, including the exercises.

## Where this lesson sits

- Builds on: [Lesson 51, GRPO advantages](../51-grpo-advantages/README.md), where group advantages first appeared, and [Lesson 52, REINFORCE](../52-reinforce-bandit/README.md), where the score-function estimator was derived.
- Leads to: [Lesson 73, reward audit](../73-reward-audit/README.md), where the comparison meets the reward being compared.
- In the textbook arc, this is the chapter on the group baseline: the estimator of Lesson 52 learns from one sample, the baseline of Lesson 72 compares a group.

## Done means

- All lab tests pass (see below).
- You can compute the RLOO advantages for the rewards 0, 1, 2 by hand, without running the code.
- You can derive the scaling factor and the inclusive-mean bias fraction from the definitions.
- You can state when RLOO helps and when it costs more variance than no baseline.

## Run the lab

1. Read [test_lab.py](test_lab.py): each test names the contract it protects.
2. Implement `rloo(rewards)` in [exercise.py](exercise.py).
3. Run the tests against your implementation:

```bash
python scripts/check.py 72-rloo --exercise
```

4. Compare with the reference implementation:

```bash
python scripts/check.py 72-rloo
```

The second command runs the same tests against [solution.py](solution.py).

## After the lab

- Read [DEEP_DIVE.md](DEEP_DIVE.md) for the advanced companion to this chapter.
- Continue to [Lesson 73, reward audit](../73-reward-audit/README.md).

## Files

- [TEXTBOOK.md](TEXTBOOK.md) — the full chapter. Start here.
- [exercise.py](exercise.py) — the lab: implement the leave-one-out baseline.
- [solution.py](solution.py) — the reference implementation.
- [test_lab.py](test_lab.py) — the tests your implementation must pass.
- [DEEP_DIVE.md](DEEP_DIVE.md) — advanced reading: the dependence algebra, the correlated-group failure, and a layered experiment.
