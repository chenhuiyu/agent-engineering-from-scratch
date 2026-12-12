<!-- landing-page -->
# When is the user done speaking? Voice turns with hysteresis

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L5 · **Suggested time:** 90–180 min with the exercises · **Prerequisites:** Lessons 98 and 99, especially stream latency (Lesson 98) and temporal alignment (Lesson 99)

## What you will learn

- What frames, onset and offset thresholds, hysteresis, and segments are, and how they fit together.
- Why one quiet frame never ends a turn, and why one speech frame never starts one.
- How the start of a turn is backdated, and why the end excludes the trailing silence.
- How the four states — IDLE, ARMING, ACTIVE, CLOSING — and their invariants make the detector testable.
- How onset and endpoint delays convert thresholds into milliseconds, and what each frame costs.
- Why endpoint delay adds to the model's time to first token, and which half the model cannot fix.
- When to use fixed thresholds, ASR evidence, and dialogue state for endpointing.
- How to test a turn detector without any audio: the contract is checkable from the code alone.

## Done when

- [ ] I can explain onset, offset, hysteresis, and segments, and trace a frame pattern by hand.
- [ ] I can trace the 120 ms and 240 ms pause examples and say why one merges and one splits.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `segments(frames, onset, offset)` in [exercise.py](exercise.py): it returns half-open `(start, end)` speech intervals, excluding the trailing silence that confirmed the ending.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 100-vad-turns

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 100-vad-turns --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: choose thresholds for a quiz game and for a dictation app on 20 ms frames, compute the endpoint delay for each, and defend the difference. The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
- Course capstone: [capstone](../../capstone/README.md)
