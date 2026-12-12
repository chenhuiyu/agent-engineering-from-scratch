<!-- landing-page -->
# Approval binding and replay protection

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L4 · **Suggested time:** 60–120 min with the exercises · **Prerequisites:** Lessons 16 and 28, especially security boundaries (Lesson 16) and the transactional outbox (Lesson 28)

## What you will learn

- Why an approval is a scoped grant, not a general permission, and what fields bind it: actor, action, canonical arguments, expiry, and a single-use nonce.
- How the checker accepts exactly one action, once, before expiry — and why a failed check must never consume the nonce.
- How replay, substitution, the expiry boundary, non-finite times, and malformed records each fail, and what each failure must leave untouched.
- Why the expiry boundary is strict — `now = 9.999` accepts and `now = 10` denies against an expiry of `10` — and why there is no grace period.
- What canonicalization decides: why dictionary key order is safe to ignore, and why normalizing `1.00` to `1` can approve a hundredfold change.
- How long a random 128-bit nonce takes to guess, why a 32-bit nonce falls in seconds, and why the generation method decides whether the length is real.
- What remembering every consumed nonce costs, and why the retention window follows from the expiry.
- When an approval beats a permission, an authentication, and an audit log — and when each of the others is the right tool.
- What this lesson does not cover: approver authentication, signed records, atomic consumption under concurrency, or revocation — the textbook names those as the next steps.
- How to test approval binding without any server: the contract is checkable from the return value and the `used` set alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can trace five presentations by hand, and say what each returns and what is in the `used` set.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `accept(record, actor, action, args, now, used)` in [exercise.py](exercise.py): return `True` and consume the nonce only on an exact match with `now < expires`; return `False` otherwise, without consuming anything.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 29-approval

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 29-approval --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: use a transactional database with a unique nonce, trusted identity, and an authenticated approval event; include TOCTOU and denial tests.
The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
