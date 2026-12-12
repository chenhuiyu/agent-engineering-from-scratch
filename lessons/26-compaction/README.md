<!-- landing-page -->
# Context compaction and evidence preservation

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L3 · **Suggested time:** 60–120 min with the exercises · **Prerequisites:** Lessons 06 and 08, especially the quadratic cost of full history

## What you will learn

- What an event, a key, a pinned flag, compaction, and evidence are, and how they fit together.
- How the compaction rule keeps every pinned event, every unkeyed event, and only the latest event per key, in original order.
- Why a summary may shorten prose but must never carry a constraint.
- How a dropped negation or correction reverses meaning, and why fluency is the wrong metric.
- What pinned explosion is, and why mandatory state that does not fit the budget must fail explicitly.
- How to count what survives: the kept-count formula and the compression ratio.
- How repeated compaction drifts, and why pinning removes the compounding entirely.
- Why the durable event log is the record and the compacted history is only a derived view.
- How FIFO, free summary, and structured state plus summary compare at matched budgets.
- How to test a compactor without any model: the keep rules are checkable from the code alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can compute the kept count and the compression ratio for a history by hand.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `compact(events)` in [exercise.py](exercise.py): keep all pinned and unkeyed events and the latest non-pinned event per key, preserving original order, and return copies rather than aliases.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 26-compaction

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 26-compaction --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: build a long-horizon task and evaluate constraint loss after multiple compactions; compare retrieval of event IDs against the full history.
The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
