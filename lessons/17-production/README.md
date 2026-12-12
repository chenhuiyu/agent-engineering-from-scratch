<!-- landing-page -->
# Production serving and reliability

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 06 and 13–15, especially the agent loop, harness engineering, and observability

## What you will learn

- What failure, threshold, cooldown, probe, and goodput are, and how they fit together.
- How a circuit breaker counts consecutive failures, opens at a threshold, refuses fast for a cooldown, and spends one probe to learn about recovery.
- Why the cooldown is measured from the opening, and why the boundary is a strict inequality.
- Why retries multiply: three layers retrying three times produce twenty-seven downstream attempts.
- What an unbounded queue does under overload, and why one retry per request turns a backlog of six hundred into four thousand two hundred.
- What Little's law says about latency and occupancy, and why a slow system is a full system.
- How a breaker differs from a retry, a rate limit, and load shedding — and when each one fits.
- What this lesson does not cover: failure classification, a half-open probe limit, shared breaker state, or a distributed implementation — the textbook names those as the next steps.
- How to test a breaker without any network: a virtual clock makes every timing behavior checkable.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can trace a failed probe through the code and say which line reopens the breaker.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `Breaker` in [exercise.py](exercise.py): it takes `threshold=2`, `cooldown=10`, and an injectable `clock`; `call(fn)` refuses fast with `RuntimeError` while open, counts consecutive failures, opens at the threshold, and resets both pieces of state on success. Invalid policies raise `ValueError` at construction.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 17-production

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 17-production --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: replay normal traffic, bursts, and sustained overload with a virtual clock. Compare no protection, retry-only, and breaker-plus-admission, and report accepted, completed within SLO, rejected, p95, queue peak, and recovery time.
The reference design is in the textbook, §12, Q5.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
