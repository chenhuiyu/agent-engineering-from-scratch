<!-- landing-page -->
# REINFORCE on a bandit: learning from one sampled action

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../47-discounted-returns/README.md)

> **Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)** — the complete textbook treatment, with the story, the definitions, a hand-traced training run, the code explained line by line, the failure modes, the derivations, and exercises Q1–Q5 with full solutions.

**L5 · 90–150 min · Python 3.11+ standard library**

## What you will learn

- How one sampled action teaches a policy: the score-function gradient estimator.
- Why the expected update has an exact closed form, and why a single sample is nearly useless on its own.
- What a baseline does: it changes the variance of the update, not its average.
- Which constant baseline removes the variance entirely for this reward — and why it stops being optimal as the policy moves.
- Why a baseline that depends on the sampled action is a bias, not a baseline.

## What you need

- Python 3.11 or newer, standard library only.
- No GPU, no API key, no account, no network access.
- A terminal and a text editor.
- About 90–150 minutes, including the exercises.

## Where this lesson sits

- Builds on: [Lesson 47, discounted returns](../47-discounted-returns/README.md), where returns first became the thing a policy maximizes.
- Leads to: [Lesson 53, beam search](../53-beam-search/README.md), where sampling gives way to planning over sequences.
- In the textbook arc, this is the first chapter on learning a policy from rewards: the estimator here (52), then the search that replaces sampling when a model is available (53).

## Done means

- All lab tests pass (see below).
- You can trace three steps of `train` by hand from the seed, without running the code.
- You can prove that a constant baseline does not change the expected update, and find the baseline that makes the variance zero at a chosen frozen probability.
- You can state when a baseline helps and when it only moves the noise around.

## Run the lab

1. Read [test_lab.py](test_lab.py): each test names the contract it protects.
2. Implement `train(seed, steps, lr, baseline=0)` in [exercise.py](exercise.py).
3. Run the tests against your implementation:

```bash
python scripts/check.py 52-reinforce-bandit --exercise
```

4. Compare with the reference implementation:

```bash
python scripts/check.py 52-reinforce-bandit
```

The second command runs the same tests against [solution.py](solution.py).

## After the lab

- Read [DEEP_DIVE.md](DEEP_DIVE.md) for the advanced companion to this chapter.
- Continue to [Lesson 53, beam search](../53-beam-search/README.md).

## Files

- [TEXTBOOK.md](TEXTBOOK.md) — the full chapter. Start here.
- [exercise.py](exercise.py) — the lab: implement the REINFORCE update.
- [solution.py](solution.py) — the reference implementation.
- [test_lab.py](test_lab.py) — the tests your implementation must pass.
- [DEEP_DIVE.md](DEEP_DIVE.md) — advanced reading: the exact variance formula, the action-dependent baseline trap, and a layered experiment.
