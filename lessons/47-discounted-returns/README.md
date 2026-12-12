<!-- landing-page -->
# Discounted returns and terminal masks

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../18-sampling/README.md)

> **Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)** — the complete textbook treatment, with the story, the definitions, worked examples, the code explained line by line, the failure modes, the derivations, and exercises Q1–Q5 with full solutions.

**L5 · 90–180 min · Python 3.11+ standard library**

## What you will learn

- How one number scores a whole future: the discounted return.
- Terminal masks: where one episode ends and the next begins.
- Bootstrap values: what to do when a rollout is cut short by a time limit.
- The reverse scan: why returns are computed backwards.
- The discount factor as a horizon knob: how far ahead a decision is judged.

## What you need

- Python 3.11 or newer, standard library only.
- No GPU, no API key, no account, no network access.
- A terminal and a text editor.
- About 90–180 minutes, including the exercises.

## Where this lesson sits

- Builds on: [Lesson 18, sampling](../18-sampling/README.md).
- Leads to: [Lesson 48, generalized advantage estimation](../48-gae/README.md), which turns these returns into advantages.
- In the textbook arc, this is the first of three chapters on the mathematics of RL training: returns (47), advantages (48), then the PPO objective (49) and the DPO loss (50).

## Done means

- All lab tests pass (see below).
- You can compute the chapter's worked example by hand, without looking at the table.
- You can explain, in your own words, the difference between a true terminal state and a time-limit truncation — and what each one does to the return.
- You can state the cost of the naive suffix sum versus the reverse scan, and why the scan is the one to implement.

## Run the lab

1. Read [test_lab.py](test_lab.py): each test names the contract it protects.
2. Implement `returns(rewards, done, gamma, bootstrap=0)` in [exercise.py](exercise.py).
3. Run the tests against your implementation:

```bash
python scripts/check.py 47-discounted-returns --exercise
```

4. Compare with the reference implementation:

```bash
python scripts/check.py 47-discounted-returns
```

The second command runs the same tests against [solution.py](solution.py).

## After the lab

- Read [DEEP_DIVE.md](DEEP_DIVE.md) for the advanced companion to this chapter.
- Continue to [Lesson 48, generalized advantage estimation](../48-gae/README.md).

## Files

- [TEXTBOOK.md](TEXTBOOK.md) — the full chapter. Start here.
- [exercise.py](exercise.py) — the lab: implement the returns function.
- [solution.py](solution.py) — the reference implementation.
- [test_lab.py](test_lab.py) — the tests your implementation must pass.
- [DEEP_DIVE.md](DEEP_DIVE.md) — advanced reading: termination semantics and a layered experiment on truncation bias.

## Primary reading

- https://www.andrew.cmu.edu/course/10-703/textbook/BartoSutton.pdf
