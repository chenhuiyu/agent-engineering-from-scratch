<!-- landing-page -->
# Putting evidence on the same clock: temporal alignment

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L5 · **Suggested time:** 90–180 min with the exercises · **Prerequisites:** Lessons 37 and 98, especially grounding (Lesson 37) and stream latency (Lesson 98)

## What you will learn

- What a window, an event interval, and their overlap are, and why a touching boundary shares zero seconds.
- How results sort by overlap with ties by key, and why deterministic output is a contract.
- Why overlap is not relevance, and why a timestamp is not a clock.
- How a one-second clock offset can turn a true non-overlap into an apparent overlap.
- What IoU and coverage each measure, and how they differ from the sum of overlaps.
- What widening a window by a tolerance costs, and why the price depends on the window length.
- When to compare spans, when to compare points, and when to widen a span.
- How to test an alignment without any recordings: the contract is checkable from the code alone.

## Done when

- [ ] I can explain windows, event intervals, and overlap, and compute an overlap by hand.
- [ ] I can derive the chapter's key formula from the definitions.
- [ ] I can trace the clock-offset example and say why the formula cannot detect it.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `align(window, events)` in [exercise.py](exercise.py): it returns `(key, overlap)` pairs with positive overlap, sorted by overlap descending, then key ascending.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 99-temporal-alignment

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 99-temporal-alignment --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: take the worked window and events, widen the window by a tolerance of 1 second on both sides, and report which events newly appear and what fraction of the widened window lies outside the original question. The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
