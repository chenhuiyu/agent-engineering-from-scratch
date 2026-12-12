<!-- landing-page -->
# Generalized advantage estimation

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../47-discounted-returns/README.md)

> **Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)** — the complete textbook treatment, with the story, the definitions, worked examples, the code explained line by line, the failure modes, the derivations, and exercises Q1–Q5 with full solutions.

**L5 · 90–180 min · Python 3.11+ standard library**

## What you will learn

- The TD residual: the surprise at one step, and how it judges an action.
- The advantage: a weighted sum of surprises, and what it is for.
- Lambda: the knob between trusting the value function and trusting the sampled future.
- Terminal masks: why the next episode's value must never leak in.
- The telescoping identity: how the advantage connects back to the discounted return.

## What you need

- Python 3.11 or newer, standard library only.
- No GPU, no API key, no account, no network access.
- A terminal and a text editor.
- About 90–180 minutes, including the exercises.

## Where this lesson sits

- Builds on: [Lesson 47, discounted returns](../47-discounted-returns/README.md).
- Leads to: [Lesson 49, the PPO objective](../49-ppo-objective/README.md), which turns these advantages into a policy update.
- In the textbook arc, this is the second of three chapters on the mathematics of RL training: returns (47), advantages (48), then the PPO objective (49) and the DPO loss (50).

## Done means

- All lab tests pass (see below).
- You can compute the chapter's worked example by hand, without looking at the table.
- You can explain, in your own words, what changes when lambda moves from 0 to 1 — and what it costs.
- You can state why the values list is one longer than the rewards list, and what goes wrong when the terminal mask is forgotten.

## Run the lab

1. Read [test_lab.py](test_lab.py): each test names the contract it protects.
2. Implement `gae(rewards, values, done, gamma, lam)` in [exercise.py](exercise.py).
3. Run the tests against your implementation:

```bash
python scripts/check.py 48-gae --exercise
```

4. Compare with the reference implementation:

```bash
python scripts/check.py 48-gae
```

The second command runs the same tests against [solution.py](solution.py).

## After the lab

- Read [DEEP_DIVE.md](DEEP_DIVE.md) for the advanced companion to this chapter.
- Continue to [Lesson 49, the PPO objective](../49-ppo-objective/README.md).

## Files

- [TEXTBOOK.md](TEXTBOOK.md) — the full chapter. Start here.
- [exercise.py](exercise.py) — the lab: implement GAE.
- [solution.py](solution.py) — the reference implementation.
- [test_lab.py](test_lab.py) — the tests your implementation must pass.
- [DEEP_DIVE.md](DEEP_DIVE.md) — advanced reading: the bias–variance trade-off and a layered experiment sweeping lambda against a noisy value estimator.

## Primary reading

- https://arxiv.org/abs/1506.02438
