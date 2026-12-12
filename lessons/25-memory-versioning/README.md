<!-- landing-page -->
# Versioned memory and conflict resolution

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L3 · **Suggested time:** 60–120 min with the exercises · **Prerequisites:** Lessons 06 and 13, especially durable state

## What you will learn

- What a fact, a version, provenance, a conflict, and a tombstone are, and how they fit together.
- How optimistic concurrency turns a silent overwrite into an explicit conflict with one comparison.
- Why a missing fact has version 0, and why each accepted write adds exactly one.
- How to recover from a conflict: reread, decide again, and write with a fresh expectation.
- Why arrival order is not causal order, and why a delayed write must be judged by its revision.
- What a tombstone is for, and why physical deletion lets stale writes resurrect a fact.
- How contention changes the cost: expected attempts, lost updates, and when to switch mechanisms.
- What the version check does not do: multi-fact atomicity, durability, or atomicity of the check itself.
- How the four conflict strategies — compare-and-set, last-writer-wins, field merge, reject — compare.
- How to test a versioned store without any database: the version contract is checkable from the code alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can trace a stale write, a conflict, and a delayed write after a delete by hand.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `update(store, user, key, expected, value, source)` in [exercise.py](exercise.py): a missing fact has version 0, an accepted write returns the new version, and a conflict or missing provenance raises `ValueError`.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 25-memory-versioning

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 25-memory-versioning --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: implement a SQLite conditional `UPDATE` and test it with two connections; add deletion tombstones, source confidence, expiry, and a privacy evaluation.
The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
