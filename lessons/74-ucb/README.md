<!-- landing-page -->
# UCB: explore what you are unsure about

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../52-reinforce-bandit/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

> **Start here:** the full chapter is [TEXTBOOK.md](TEXTBOOK.md) ([中文](TEXTBOOK.zh-CN.md)). This page is only the landing page: what you will learn, how to run the lab, and how to know you are done.

## What you will learn

- How to score each option by its average plus a bonus for uncertainty.
- Why an option with a lower average can still be the right choice.
- Why the bonus shrinks as evidence accumulates, and why exploration never stops.
- When the logarithmic regret guarantee holds, and when it collapses.

## Done when

- You can compute a UCB index by hand for a new pair of counts.
- You can explain why an untried option is always tried first.
- You can state what breaks when the best option changes mid-run.
- `python scripts/check.py 74-ucb --exercise` passes.

## How to run the lab

```bash
python scripts/check.py 74-ucb --exercise
python scripts/check.py 74-ucb
```

- Read [test_lab.py](test_lab.py) first: it is the contract.
- Implement the choice in [exercise.py](exercise.py).
- Compare your work with the reference in [solution.py](solution.py).
- The lab has no `research.py`; the worked numbers live in [TEXTBOOK.md](TEXTBOOK.md).

## Files

- [TEXTBOOK.md](TEXTBOOK.md) · [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) — the full chapter, both languages.
- [exercise.py](exercise.py) — the lab to implement.
- [solution.py](solution.py) — the reference implementation.
- [test_lab.py](test_lab.py) — the tests your implementation must pass.
- [DEEP_DIVE.md](DEEP_DIVE.md) · [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md) — regret argument, sliding-window variant, seeded comparison with epsilon-greedy.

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

After this lesson, revisit [Lesson 71](../71-q-learning/README.md): UCB is the exploration rule that supplies the visits Q-learning needs.

