<!-- landing-page -->
# Q-learning: learn values from experience, not from a map

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../70-value-iteration/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

> **Start here:** the full chapter is [TEXTBOOK.md](TEXTBOOK.md) ([中文](TEXTBOOK.zh-CN.md)). This page is only the landing page: what you will learn, how to run the lab, and how to know you are done.

## What you will learn

- How one sampled transition updates one action value.
- Why the target uses the best next action, not the action actually taken.
- What changes at a terminal transition, and what a time-limit truncation is not.
- Why the maximum in the target systematically overestimates, and what fixes it.

## Done when

- You can compute one Q-learning update by hand, terminal and non-terminal.
- You can explain the difference between Q-learning and SARSA on the same transition.
- You can state the convergence conditions and name one your implementation violates.
- `python scripts/check.py 71-q-learning --exercise` passes.

## How to run the lab

```bash
python scripts/check.py 71-q-learning --exercise
python scripts/check.py 71-q-learning
```

- Read [test_lab.py](test_lab.py) first: it is the contract.
- Implement the update in [exercise.py](exercise.py).
- Compare your work with the reference in [solution.py](solution.py).
- The lab has no `research.py`; the worked numbers live in [TEXTBOOK.md](TEXTBOOK.md).

## Files

- [TEXTBOOK.md](TEXTBOOK.md) · [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) — the full chapter, both languages.
- [exercise.py](exercise.py) — the lab to implement.
- [solution.py](solution.py) — the reference implementation.
- [test_lab.py](test_lab.py) — the tests your implementation must pass.
- [DEEP_DIVE.md](DEEP_DIVE.md) · [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md) — off-policy targets, exploration, and the Double Q fix.

## Study plan

- First pass: read Sections 1–4 of [TEXTBOOK.md](TEXTBOOK.md), then do the lab.
- Second pass: read Sections 5–9, then read [DEEP_DIVE.md](DEEP_DIVE.md).
- Do not read the reference implementation before you have tried the lab yourself.
- Keep the lab terminal open while you read: every worked number can be re-checked in a few lines.

## Troubleshooting

- If `--exercise` fails on the first run, check that you are running from the repository root.
- If a test fails with a `ValueError`, read the message: it names the guard that caught the input.
- If the full check fails but `--exercise` passes, compare your implementation with [solution.py](solution.py) line by line.
- Do not edit [solution.py](solution.py) or [test_lab.py](test_lab.py) to make a test pass.

## Further reading

- https://www.andrew.cmu.edu/course/10-703/textbook/BartoSutton.pdf

## Next step

After this lesson, read [Lesson 74](../74-ucb/README.md): how to choose what to try next, so the visits Q-learning needs actually happen.

