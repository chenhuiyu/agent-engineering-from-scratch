<!-- landing-page -->
# Cost budgets and reservations

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L4 · **Suggested time:** 60–120 min with the exercises · **Prerequisites:** Lesson 06 (agent loop), Lesson 31 (rate limit)

## What you will learn

- What a limit, a reservation, a settlement, a pending reservation, and spent are, and how they fit together.
- How to trace a budget ledger by hand: what it admits, what it refuses, and what a refusal records.
- How the invariant works, and why reserve-then-run has no race.
- Why check-then-run lets two workers jointly overspend, and what post-hoc billing cannot do.
- How an over-settlement, a duplicate key, and a float-money ledger each break the account.
- Why a timeout with unknown usage needs an explicit uncertain state instead of a guess.
- What the ledger costs per operation, and why its memory grows with the number of keys.
- When a ledger is the right control, and when check-then-run or post-hoc billing fits better.
- What production adds on top of the teaching ledger: atomic reservations, scopes, and reconciliation.
- What this lesson does not cover: distributed ledgers, provider billing, or retry policy — the textbook names those as the next steps.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can trace a ledger by hand and prove its invariant.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `Budget(limit)` with `reserve(key, max_cost)` and `settle(key, actual)` in [exercise.py](exercise.py): it admits only when spent plus pending plus the new reservation fits the limit, refuses for free, releases the unused reservation on settle, and rejects invalid inputs with `ValueError`.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 32-budget

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 32-budget --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: add an explicit uncertain state for timed-out calls, with reconciliation against a provider receipt before settling. The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
