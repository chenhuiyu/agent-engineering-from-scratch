<!-- landing-page -->
# Budgeted evidence coverage

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L3 · **Suggested time:** 90–180 min with the exercises · **Prerequisites:** Lessons 37 and 83, especially grounding and MMR

## What you will learn

- What a required fact, a candidate, coverage, marginal gain, and density are, and how they fit together.
- How to run greedy coverage by hand on three documents: with budget 3 it selects [a, b] for full coverage at exactly the budget.
- How the answer changes with the budget: 0 selects nothing, 1 selects [b], 2 selects [a], 5 still selects [a, b].
- Why the density must be recomputed every round: a document's marginal gain only falls as facts get covered.
- Why the highest density is not always a good pick: on the counterexample greedy covers 5 facts where the optimum covers 6.
- Why the (1 - 1/e) guarantee belongs to the equal-cost, fixed-count variant and does not transfer to the budgeted density version.
- What breaks with a zero cost, a fact no document covers, and overlapping fact sets.
- How greedy by density compares with greedy by largest gain, exhaustive search, integer programming, and mandatory-fact constraints.
- Why the uncovered set is the most important output, and what to do with it.
- How to test the cover's exits without a retriever: the contract is checkable from the code alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can trace the greedy rule by hand on three documents at three different budgets.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `cover(required, candidates, budget)` in [exercise.py](exercise.py): candidates map id to (cost, fact set); it returns the selected ids and the uncovered facts; invalid costs and negative budgets raise `ValueError`.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 84-evidence-cover

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 84-evidence-cover --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: compare greedy against exhaustive search on small labelled instances and report the coverage gap by instance type, including a mandatory-fact variant.
The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
