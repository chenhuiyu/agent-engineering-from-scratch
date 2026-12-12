<!-- landing-page -->
# 03. Async I/O, bounded concurrency and recovery

[中文](README.zh-CN.md) · [Course home](../../README.md) · [Previous](../02-http-pagination/README.md) · [Next](../04-llm-foundations/README.md)

> **Read the full chapter:** [TEXTBOOK.md](TEXTBOOK.md) — the book-length version of this lesson, with the story, the definitions, the worked examples, the mathematics, and the exercises with full solutions. This page is only the landing page.

**Foundation · 90–120 minutes · Python 3.11+**

## Before you start

- Python 3.11 or later: check with `python --version`.
- Run all commands from the repository root, the directory that contains `scripts/check.py`.
- No API key, paid model, or GPU is needed for this lesson.

## What you will learn

- Overlap I/O waiting with coroutines, and tell concurrency apart from parallelism.
- Bound active work with a semaphore, and know what the bound does and does not limit.
- Handle timeouts and cancellation, including cleanup that must run on every exit.
- Tell a per-call timeout apart from a shared deadline.
- Recognize when a write that timed out has an unknown effect — and why it must never be blindly retried.
- Decide when a semaphore is enough and when a bounded queue with fixed workers is needed.

## Done when

- [ ] You can trace `fetch_all` on four 100 ms calls at limit 2 and predict the result before running it.
- [ ] You can state what the `finally` block guarantees when a call times out.
- [ ] You can explain why a per-call timeout is not a deadline.
- [ ] Your implementation in [exercise.py](exercise.py) passes the lab tests.
- [ ] You have added one original timeout or cancellation test of your own and watched it pass.

## Run the lab

Run the reference implementation's tests:

```bash
python scripts/check.py 03-async-resilience
```

Run the same tests against your own implementation in [exercise.py](exercise.py):

```bash
python scripts/check.py 03-async-resilience --exercise
```

Both commands run from the repository root. The first must pass before you start; the second must pass when your implementation is done.

## After the lab

- Read the [deep dive](DEEP_DIVE.md) for the advanced extension of this chapter.
- Continue to the next lesson when the lab tests pass.

## Files

| File | What it is |
|---|---|
| [TEXTBOOK.md](TEXTBOOK.md) | The full chapter: story, definitions, worked examples, mathematics, exercises with full solutions |
| [exercise.py](exercise.py) | Your implementation goes here — `fetch_all` |
| [solution.py](solution.py) | The reference implementation the tests check against |
| [test_lab.py](test_lab.py) | The lab tests: result order, peak concurrency, timeout |
| [DEEP_DIVE.md](DEEP_DIVE.md) | Advanced reading: Little's law, the million-task counterexample, the layered experiment |

[Next → LLMs, tokens and structured outputs](../04-llm-foundations/README.md)
