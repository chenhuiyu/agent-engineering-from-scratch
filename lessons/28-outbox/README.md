<!-- landing-page -->
# Transactional outbox and deduplication

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L4 · **Suggested time:** 60–120 min with the exercises · **Prerequisites:** Lessons 13 and 27, especially harness state (Lesson 13) and checkpoints (Lesson 27)

## What you will learn

- Why two writes to two systems can never be atomic together, and how the outbox turns them into one local transaction plus a safe retry loop.
- What at-least-once delivery, at-most-once delivery, and effectively-once effect mean, and which mechanism provides each one.
- How a consumer deduplicates by event ID, why the dedup record and the effect must commit in one transaction, and what a same-ID-different-payload delivery means.
- How a relay crash after sending, before sending, and between the consumer's two writes each behave, and which one the atomic pair exists to prevent.
- How many deliveries to expect when each relay attempt crashes with probability $c$, and why correctness must never depend on $c$ being small.
- How a stalled relay accumulates a backlog of $P = R \cdot T$ rows, and why it only drains when relay throughput $S$ exceeds the write rate $R$.
- What remembering every event ID costs, and why the retention window and the retry bound are one decision, not two.
- When an outbox beats a dual write, a two-phase commit, and a saga — and when each of the others is the right tool.
- What this lesson does not cover: a production relay, broker-side duplication, concurrent relay workers, or cross-system exactly-once — the textbook names those as the next steps.
- How to test deduplication without any broker: the contract is checkable from the balance alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can trace a duplicate delivery and a conflicting delivery by hand, and say what each does to the balance.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `consume(db, event_id, delta)` in [exercise.py](exercise.py): it atomically applies `delta` once to a balance, rejects the same ID with a different delta with `ValueError`, and returns the balance.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 28-outbox

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 28-outbox --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: add a producer outbox, a relay, a consumer, and crash simulation before/after ack; explain why this only protects one local database.
The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
