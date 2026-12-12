<!-- landing-page -->
# Bounded queues and backpressure

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L4 · **Suggested time:** 60–120 min with the exercises · **Prerequisites:** Lesson 06 (agent loop), Lesson 31 (rate limit), Lesson 32 (budget)

## What you will learn

- What a queue, a capacity, a worker, backpressure, and in-flight work are, and how they fit together.
- How to trace a bounded pipeline by hand: what it bounds, what it holds, and what it returns.
- How Little's law works, and when a queue is stable or grows without bound.
- Why a blocking, rejecting, and shedding queue each fit a different producer.
- How a worker failure, invalid bounds, and a canceled producer each break the pipeline.
- Why the in-flight bound is workers plus capacity, not capacity alone.
- What the pipeline costs in memory, and why its results are not bounded.
- When a bounded queue is the right design, and when a broker or a thread pool fits better.
- What production adds on top of the teaching pipeline: deadlines, cancellation, fairness, and persistence.
- What this lesson does not cover: message brokers, persistence, or scheduling — the textbook names those as the next steps.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can trace a pipeline by hand and compute its bound.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `async process(items, fn, workers=3, capacity=2)` in [exercise.py](exercise.py): it uses a bounded queue, returns results in input order, propagates failures, and cancels remaining work.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 38-backpressure

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 38-backpressure --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: add a per-item deadline so queued work past its deadline is shed instead of processed, and make cancellation reach queued work. The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
