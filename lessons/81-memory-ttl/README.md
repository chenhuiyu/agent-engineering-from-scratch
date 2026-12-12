<!-- landing-page -->
# Memory TTL: how long a fact stays true

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L3 · **Suggested time:** 90–180 min with the exercises · **Prerequisites:** Lesson 25 (memory versioning), especially explicit conflicts

## What you will learn

- What a TTL, a deadline, a validity interval, logical expiry, and a monotonic clock mean, and how they fit together.
- Why a fact written at 10 with TTL 5 is valid at 14.999 and expired at 15.
- How the half-open interval puts the boundary on the expired side.
- Why a backwards clock step is rejected before anything changes.
- Why an overwrite replaces the value and the deadline together.
- How a TTL trades misses for freshness at an exact rate per change window.
- Why a TTL longer than the change interval only works with a reliable writer.
- What logical expiry does not do: it never removes the stored bytes.
- How the cost of dead rows grows, and why a TTL needs a sweeper.
- How no TTL, fixed TTL, type-specific TTL, and invalidation compare, and when to add each.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can trace the boundary and the overwrite by hand.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `Memory` in [exercise.py](exercise.py): a monotonic clock guard, TTL validation, deadline storage, and expiry with `>=`.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 81-memory-ttl

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 81-memory-ttl --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: replay the Section 6 experiment with a writer that stops halfway; add a sweeper and report live rows, dead rows, and stale reads. The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
