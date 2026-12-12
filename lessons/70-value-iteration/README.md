<!-- landing-page -->
# Value iteration: plan first, then act

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../47-discounted-returns/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

> **Start here:** the full chapter is [TEXTBOOK.md](TEXTBOOK.md) ([中文](TEXTBOOK.zh-CN.md)). This page is only the landing page: what you will learn, how to run the lab, and how to know you are done.

## What you will learn

- How to compute the optimal value of every state in a finite MDP when the model is known.
- Why the discount factor decides both the size of the values and how many sweeps convergence takes.
- How to read the residual and know when to stop sweeping.
- When planning on a model is the right tool, and when it silently fails.

## Done when

- You can compute the self-loop value by hand for a new discount factor.
- You can explain why every sweep multiplies the error by the discount factor.
- You can state the residual stopping rule and what happens if you ignore it.
- `python scripts/check.py 70-value-iteration --exercise` passes.

## How to run the lab

```bash
python scripts/check.py 70-value-iteration --exercise
python scripts/check.py 70-value-iteration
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
- [DEEP_DIVE.md](DEEP_DIVE.md) · [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md) — contraction proof, residual stopping, sweep-count experiment.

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

After this lesson, read [Lesson 71](../71-q-learning/README.md): the same Bellman idea, learned from sampled transitions instead of a known model.

