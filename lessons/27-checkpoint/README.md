<!-- landing-page -->
# Durable workflow checkpoints

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L4 · **Suggested time:** 60–120 min with the exercises · **Prerequisites:** Lessons 06 and 07, especially the state machine view of a run

## What you will learn

- What a step, a checkpoint, a prefix, idempotency, and reconciliation are, and how they fit together.
- How a checkpoint records the completed prefix of a plan so a restart resumes instead of restarting.
- Why the state must always be an initial segment of the step list, and why anything else is refused.
- How to validate a checkpoint: duplicate step names and invalid prefixes fail before anything runs.
- Why state is updated only after success, never before.
- What the ambiguity window is: a crash between an external effect and its checkpoint.
- How to respond to an unknown outcome: reconcile by the original operation ID, never blindly retry.
- How crash probability and checkpoint interval decide the expected rework.
- What a checkpoint does not do: prove remote effects, survive a process crash, or reconcile by itself.
- How checkpoint, event log, and snapshot compare as resume mechanisms.
- How to test a checkpointed runner without any database: the prefix contract is checkable from the code alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can trace a crash and a resume by hand, counting each step's executions.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `execute(steps, state)` in [exercise.py](exercise.py): steps are ordered `(name, fn)` pairs, each function receives a copy of prior results, completed names are skipped, and state is updated only after success.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 27-checkpoint

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 27-checkpoint --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: persist state atomically in SQLite, inject crashes at every transition, and document why non-idempotent external tools need reconciliation.
The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
