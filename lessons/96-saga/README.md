<!-- landing-page -->
# Saga compensation for partial workflows

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L4 · **Suggested time:** 90–180 min with the exercises · **Prerequisites:** Lessons 06 and 28, especially the agent loop and the outbox pattern

## What you will learn

- What a saga, a local transaction, a compensation, a trace, and reconciliation are, and how they fit together.
- How compensations undo completed steps in reverse order, and why forward order is wrong.
- What the three statuses mean: `finished`, `compensated`, and `reconcile`.
- Why the failed step is never compensated, and why the `done` list is the boundary.
- How a compensation failure is recorded, why the saga keeps going, and when a human must step in.
- Why a compensation must be idempotent, and what happens when it is not.
- How the trace length and the expected number of compensations are counted.
- What the saga does not do: atomicity, durability, retries, and unknown-effect reconciliation.
- How a saga, a two-phase commit, a single transaction, and an outbox compare.
- How to test a saga without any services: the status contract is checkable from the code alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can trace a happy path, a compensated failure, and a reconcile case by hand.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `saga(steps)` in [exercise.py](exercise.py): run each step in order, and on failure compensate the completed steps in reverse, attempting every compensation and reporting `compensated` or `reconcile`.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 96-saga

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 96-saga --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: make a compensation idempotent with a stable operation ID and a conditional write, and test it by running the compensation twice. The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
