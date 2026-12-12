<!-- landing-page -->
# Evaluation and regression testing

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 06 and 13, especially the agent loop and the harness

## What you will learn

- What an evaluation, a golden dataset, accuracy, a judge, and a regression are, and how they fit together.
- How to score a system with a frozen dataset, and why the denominator and the failure categories belong in every report.
- How a per-label breakdown exposes what an aggregate score hides, including a majority-class baseline that fails the rare label completely.
- How to read a score as evidence: standard error, confidence intervals, and how many cases a claim needs.
- How paired comparisons on the same frozen tasks sharpen a comparison, and what the discordant count says about it.
- How to turn a score into a release decision: a per-label threshold, a safety gate, and a no-regression rule.
- Why a model judge needs calibration against humans before any score it produces is quotable.
- What outcome, process, and rubric evaluation each check, and when each one is the right instrument.
- What this lesson does not cover: trace grading and production release gates — the textbook names those as the next steps.
- How to test an evaluator without any model: the counting contract is checkable from the fixtures alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can compute accuracy, a per-label breakdown, and a standard error by hand.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `evaluate(predict, cases)` in [exercise.py](exercise.py): it counts every case in the denominator, counts exceptions as incorrect, returns `accuracy = None` on the empty set, and breaks the counts down by label.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 14-evaluation

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 14-evaluation --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: add tool-sequence and side-effect checks; calculate paired success differences on the same tasks and record the dataset version.
The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
