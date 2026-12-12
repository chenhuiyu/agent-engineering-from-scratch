<!-- landing-page -->
# Deadlines, retries and jitter

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 03 and 06, especially async resilience and the agent loop

## What you will learn

- What an attempt, a transient failure, backoff, jitter, a deadline, and an idempotency key are, and how they fit together.
- How to plan a retry delay with exponential backoff, full jitter, and one shared deadline.
- How to tell transient, permanent, and ambiguous failures apart, and what each one deserves.
- Why a timeout after a write means the effect is unknown, and why it must be reconciled rather than blindly retried.
- Why the delay function returns `None` when the planned wait does not fit in the time that remains.
- How the cap threshold is computed, and why no attempt number can produce a wait above the cap.
- Why jitter spreads retries across clients, and why backoff without jitter still stampedes.
- What production adds on top of the teaching delay: a retry loop on a real clock, classification, and reconciliation.
- What this lesson does not cover: sleeping, calling a service, or cancelling a remote request — the textbook names those as the next steps.
- How to test a delay without any clock or network: the wait is checkable from the numbers alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can compute a retry delay and a cap threshold by hand.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `delay(attempt, remaining, random01, base=0.5, cap=8)` in [exercise.py](exercise.py): it returns the planned wait in seconds, or `None` when the wait would consume the remaining time, and rejects invalid inputs with `ValueError`.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 20-retry

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 20-retry --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: build a retry engine on a fake clock with transient failures, measure retry amplification, and add ambiguous-write reconciliation with idempotency keys.
The reference design is in the textbook, §12, Q4–Q5.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
