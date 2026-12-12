<!-- landing-page -->
# Canary rollout and release guardrails

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 13–14 and 17, especially harness engineering, evaluation, and production reliability

## What you will learn

- What a canary, a gate, a baseline, a rollback, and exposure are, and how they fit together.
- How a release gate maps five numbers to one of three decisions: promote, hold, or rollback.
- Why a violation outranks quality, why the sample size gates the promotion, and why the boundaries are exact.
- What zero observed failures proves, and why a small sample proves you have not looked hard enough.
- Why checking the gate more often multiplies false alarms, and why the looks must be planned in advance.
- How a gate differs from an experiment and a rollout — and when each one fits.
- What this lesson does not cover: traffic splitting, stable assignment, confidence intervals, sequential testing, or a production release system — the textbook names those as the next steps.
- How to test a gate without any deployment: the decision rule is checkable from five numbers alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can trace a one-violation release through the gate and say which condition rolls it back.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `gate(n, quality, baseline, p95, violations, min_n=100)` in [exercise.py](exercise.py): any violation rolls back; quality more than `0.02` below the baseline rolls back; `p95` above `2000` rolls back; a sample below `min_n` holds; otherwise promote. Invalid metrics raise `ValueError`.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 35-release-gates

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 35-release-gates --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: build a staged rollout simulator with healthy, quality-regression, safety-failure, and latency-spike scenarios. Check gate composition, missing-data fail-safe, and rollback, and record exposure and burn rate.
The reference design is in the textbook, §12, Q5.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
