<!-- landing-page -->
# Token bucket and admission control

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L4 · **Suggested time:** 60–120 min with the exercises · **Prerequisites:** Lesson 06 (agent loop), Lesson 20 (retry), Lesson 32 (budget)

## What you will learn

- What a token, a capacity, a refill rate, a burst, and admission are, and how they fit together.
- How to trace a bucket by hand: what it admits, what it refuses, and what a refusal costs.
- How the admitted-cost bound works, and why a bucket has no window boundary to straddle.
- Why a fixed window leaks a double burst at the boundary, and what a sliding window costs instead.
- How an oversized cost, a backwards clock, and a lying cost declaration each break the gate.
- Why a refusal is not a failure, and what a caller should do with a no.
- What the bucket costs per request, and why its state is only two numbers.
- When a bucket is the right gate, and when a fixed window, a sliding window, or a leaky bucket fits better.
- What production adds on top of the teaching bucket: a cost model, a refusal policy, metrics, and coordination.
- What this lesson does not cover: distributed limiting, queuing, or billing — the textbook names those as the next steps.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can trace a bucket by hand and compute its bound.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `Bucket(capacity, rate, now=0)` with `take(cost, now)` in [exercise.py](exercise.py): it refills from elapsed time, caps at capacity, admits only when tokens cover the cost, refuses for free, and rejects invalid inputs with `ValueError`.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 31-rate-limit

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 31-rate-limit --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: add a `wait_time(cost, now)` method that returns how long until a request would be admitted, and a deadline after which the caller sheds the work instead of waiting. The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
