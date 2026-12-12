<!-- landing-page -->
# Regression test selection from coverage

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 14 and 90, especially evaluation and change impact

## What you will learn

- What a changed unit, a coverage set, a cost, a budget, and density are, and how they fit together.
- How the greedy selector picks tests, and why density is computed against the missing set.
- Why ties are broken by test name, and why that determinism matters.
- Why density beats cheapest-first and most-coverage-first, and where it still fails.
- How a cheap test can block an expensive test that covers a hundred units.
- What an uncovered unit means, and why it is a report rather than a failure.
- Why coverage is execution evidence, not assertion evidence.
- What selection itself costs, and when the time it saves is worth the risk.
- How mandatory tests, risk weighting, and the full-suite gate fit around greedy selection.
- How to test a selector, including the guard clause and the tie-break.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can compute densities and trace a selection by hand.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `select_tests(changed, tests, budget)` in [exercise.py](exercise.py): validate the costs, then loop, picking the highest-density feasible test until the missing set is empty or nothing is feasible.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 93-test-selection

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 93-test-selection --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: add a mandatory-test layer that runs before the greedy rule spends anything, and a singleton comparison that keeps whichever covers more. The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
