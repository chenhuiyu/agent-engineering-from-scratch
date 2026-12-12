<!-- landing-page -->
# Model routing and Pareto frontiers

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L5 · **Suggested time:** 60–120 minutes · **Prerequisites:** Lessons 06 and 32, especially the agent loop and budgets

## What you will learn

- What a router, a cascade, an escalation rate, dominance, and a Pareto frontier are, and how they fit together.
- How to compute the set of non-dominated options, and why identical options both survive.
- How to price a cascade honestly: expected cost, and why the weighted average is wrong.
- When a cascade stops saving money: the breakeven escalation rate.
- Why a confidently-wrong cheap model is the most dangerous routing failure, and what defends against it.
- How to choose a confidence threshold on validation data without tuning on the test set.
- How the frontier computation scales with the number of options, and when that matters.
- When a cascade beats a direct router, and when always-large is the right answer.
- What production adds on top of the teaching frontier: calibration, safety overrides, and p95 latency.
- What this lesson does not cover: building a learned router, or a production routing service — the textbook names those as the next steps.
- How to test a frontier without any models: the dominance contract is checkable from the numbers alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can price a cascade and its breakeven rate by hand.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `frontier(options)` in [exercise.py](exercise.py): it takes options with `id`, `quality` (maximize), `cost` and `latency` (minimize), and returns the sorted ids of the non-dominated options.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 36-model-routing

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 36-model-routing --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: sweep thresholds on dev traces, choose under quality and safety constraints, then report held-out quality and actual cost.
The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
