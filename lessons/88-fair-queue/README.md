<!-- landing-page -->
# Deficit round robin for variable-cost tools

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L4 · **Suggested time:** 90–180 minutes · **Prerequisites:** Lessons 06 and 38, especially the agent loop and backpressure

## What you will learn

- What a tenant, a quantum, credit, a round, and FIFO are, and how they fit together.
- How deficit round robin spends credit on FIFO jobs, and why big jobs save up across rounds.
- How the jump skips rounds where no head job can run, and why a million-cost job finishes in one jump.
- How long a big job waits before it first runs, and what that wait buys.
- How to measure fairness with the Jain index, and what it does and does not measure.
- Why round robin by request is unfair when jobs cost different amounts.
- Why idle tenants must not bank credit, and how the active set enforces that.
- How the scheduler's time and memory scale with jobs and tenants.
- When FIFO, request round robin, DRR, and weighted DRR each fit, and when deadlines beat fairness.
- What production adds on top of the teaching scheduler: arrivals, deadlines, weights, and credit caps.
- What this lesson does not cover: concurrent execution, or a production scheduler — the textbook names those as the next steps.
- How to test a scheduler without any worker: the ordering contract is checkable from the queues alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can trace a schedule and its credits by hand.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `schedule(queues, quantum)` in [exercise.py](exercise.py): it maps tenant names to lists of positive integer job costs, and returns the (tenant, cost) execution order, deterministic in sorted tenant order.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 88-fair-queue

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 88-fair-queue --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: simulate skewed tenant workloads and compare FIFO, round robin and DRR work share, tail delay and starvation.
The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
