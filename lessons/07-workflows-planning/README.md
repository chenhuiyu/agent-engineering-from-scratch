<!-- landing-page -->
# Workflows, routing and planning

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 06, especially the agent loop

## What you will learn

- What a workflow, a plan, a dependency, a DAG, and a topological order are, and how they fit together.
- How to compute a deterministic execution order for a plan, and how to reject plans with unknown dependencies or cycles before anything runs.
- How long a plan takes: serial time, critical path, speedup, and what a worker pool can and cannot change.
- Why a plan is a proposal, not a permission, a proof of feasibility, or a proof of completion.
- The five workflow patterns — chaining, routing, parallel fan-out, evaluator–reviser, orchestrator–worker — and when each one fits.
- When a fixed workflow beats a planner, and when a planner is worth its failure modes.
- How the alphabetical tie-break makes a schedule deterministic, and why that matters for debugging.
- What production adds on top of the teaching scheduler: validation, failure propagation, persistence, and bounded parallelism.
- What this lesson does not cover: executing tasks, retries, or a production scheduler — the textbook names those as the next steps.
- How to test a scheduler without any tools: the ordering contract is checkable from the graph alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can compute a critical path and a speedup by hand.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `order_tasks(graph)` in [exercise.py](exercise.py): it maps task names to dependency lists, returns deterministic alphabetical order among ready nodes, and rejects missing dependencies or cycles with `ValueError`.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 07-workflows-planning

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 07-workflows-planning --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: add parallel execution of independent tasks with a bounded worker pool, and persist completed node IDs for crash recovery.
The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
