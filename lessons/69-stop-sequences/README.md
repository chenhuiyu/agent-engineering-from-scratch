<!-- landing-page -->
# Streaming stop-sequence detection

[中文讲义](README.zh-CN.md) · [Textbook](TEXTBOOK.md) · [Deep dive](DEEP_DIVE.md) · [Course home](../../README.md)

**L1 · 90–180 min · Python 3.11+ standard library**

**Start here:** the full book-style chapter is [TEXTBOOK.md](TEXTBOOK.md). It traces a stop sequence across a chunk boundary by hand, proves the buffer bound, and ends with five worked exercises with full solutions. This page is only the landing page: what you will learn, how to run the lab, and where the files are.

## What you will learn

- How to end a streamed output at a fixed stop sequence.
- Why a stop sequence can straddle a chunk boundary, and why per-chunk search misses it.
- How a buffer holds back tokens that might still become the stop sequence.
- What happens to a partial match when the stream ends without a stop.
- Why nothing may be read after the stop is found.
- How the cost of matching scales with the stream, and what a failure table changes.

## By the end you can

- Trace the buffer token by token for a small stream and give the output and the flag.
- Explain, in one sentence, why tokens that might become the stop must be held back.
- Implement the collector and its guard clauses so that they pass the lab tests.
- State the buffer bound and what it implies for memory and latency.
- Enumerate every chunk split of a short stream and show the result never changes.
- Name one thing the matcher guarantees and one thing it does not.
- Explain what the flush does at end of stream and what would go wrong without it.
- State the earliest-match rule and why a later match would leak stop text.

## How to read the chapter

First pass: Sections 1–4 of the textbook, then the lab in `exercise.py`. By the end of that pass you will have traced a stop sequence across a chunk boundary by hand and in code.

Second pass: Sections 5–9, then the deep dive. The mathematics in Sections 6 and 8 is the reason the code looks the way it does.

## How to run the lab

Work in [exercise.py](exercise.py) first, then check your work against [solution.py](solution.py). The tests live in [test_lab.py](test_lab.py).

```bash
python scripts/check.py 69-stop-sequences --exercise
python scripts/check.py 69-stop-sequences
```

The first command runs the tests against your implementation in `exercise.py`. The second runs them against the reference in `solution.py`. Both should pass.

## Files

- [TEXTBOOK.md](TEXTBOOK.md) — the full chapter: worked examples, derivations, and exercises with solutions.
- [exercise.py](exercise.py) — the lab: implement the streaming collector.
- [solution.py](solution.py) — the reference implementation.
- [test_lab.py](test_lab.py) — the tests your implementation must pass.
- [DEEP_DIVE.md](DEEP_DIVE.md) — advanced reading: online matching across stream boundaries.

## Prerequisites

Lessons 01–04 and Lesson 19, especially streaming (Lesson 19). No GPU, no API key, and no external packages are needed: the lab uses the Python standard library only.

## Next step

After the lab, read the [deep dive](DEEP_DIVE.md). Lesson 70 turns from stopping the stream to watching it: how to tell a live stream from a stalled one, and what to do when the tokens stop coming.
