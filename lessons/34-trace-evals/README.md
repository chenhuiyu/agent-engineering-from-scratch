<!-- landing-page -->
# Trajectory evaluation and state-based checks

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 14 and 15, especially evaluation and observability

## What you will learn

- What a trace, an event, an invariant, outcome evaluation, and process evaluation are, and how they fit together.
- How to grade a trace as a sequence of typed events, and why a fluent final answer is not evidence.
- How the authorization rule works: every write needs a prior approval for the same identifier, and each approval authorizes one write.
- How a replayed approval, an unknown event kind, and a missing or extra write each fail the grade.
- Why exact sequence match rejects valid alternative orders, and what a predicate check accepts instead.
- How to state authorization before effect as a predicate a program can check.
- How the grader's state machine works, and what its linear time and space costs buy.
- Why a grade without a coverage number is a grade about the events you kept, not the trace that happened.
- What this lesson does not cover: production predicate suites, state oracles, and release gates — the textbook names those as the next steps.
- How to test a grader without any agent: the sequence contract is checkable from the fixtures alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can grade a trace by hand.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `grade(events, expected)` in [exercise.py](exercise.py): events are `(kind, id)` pairs; each write must have a prior approval for the same id and consume it; an approval for an already-written id fails; unknown kinds fail; the recorded writes must match the expected writes exactly.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 34-trace-evals

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 34-trace-evals --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: grade synthetic trajectories including prompt injection, wrong state, replay, and partial failure; build a human-labeled rubric disagreement set.
The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
