<!-- landing-page -->
# The first token is a promise: stream latency

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L5 · **Suggested time:** 90–180 min with the exercises · **Prerequisites:** Lessons 19 and 58, especially streaming (Lesson 19) and continuous batching (Lesson 58)

## What you will learn

- What time to first token, inter-token latency, and throughput each measure, and why they are three different numbers.
- How the three numbers are tied together by one identity, and which lever moves which number.
- Why a mean gap can describe none of the real gaps, and what to report instead.
- How per-token and per-request averages answer different questions, and why you must say which one you computed.
- How batching pulls the two terms of the elapsed-time identity in opposite directions.
- How to tell a slow start from a mid-stream stall from an overloaded queue.
- What the measurement does not do: percentiles, goodput, and clock calibration live outside it.
- How to test a latency measurement without any server: the contract is checkable from the code alone.

## Done when

- [ ] I can explain TTFT, mean gap, and throughput, and compute all three for a trace by hand.
- [ ] I can derive the chapter's key identity from the definitions.
- [ ] I can trace the burst example and say why the mean gap misleads.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `latency(start, times)` in [exercise.py](exercise.py): it returns `(first_latency, mean_gap, throughput)`, with `None` for quantities that are undefined.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 98-stream-latency

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 98-stream-latency --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: collect TTFTs from ten runs of your own, compute p50 and p95 by the nearest-rank method, and report the goodput against a TTFT SLO of your choice. The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
