<!-- landing-page -->
# Critical-path planning under dependencies

[中文讲义](README.zh-CN.md) · [Previous lesson](../78-mcts/) · [Course home](../../README.md) · [Next lesson](../80-weighted-lru/)

**Level:** Core · **Suggested time:** 60–120 minutes · **Prerequisites:** Lessons 01–02, especially Python data structures; Lesson 07 (workflows and planning) helps

## Read the full chapter

Start here: **[Textbook: Critical-path planning](TEXTBOOK.md)** — the complete book-style chapter for this lesson. ([中文完整教材](TEXTBOOK.zh-CN.md))

The chapter builds the computation from one small project, explains the ideas behind it, works through the algorithm by hand and in code, and ends with exercises and full solutions. Read it before you start the lab, and keep it open while you work.

## How to work through this lesson

Read the chapter first, then do the lab, then check the deep dive. Work in this order:

1. Read the full chapter once, end to end, without touching code.
2. Do the lab from the exercise and the tests.
3. Compare your solution with the reference and read the deep dive.
4. If you get stuck, re-read the matching chapter section and re-run the checks.

The chapter itself is written in 13 sections: a story, plain-language ideas, definitions, a code walkthrough, a worked example, counterexamples, common misunderstandings, five exercises with full solutions, and a summary. You can jump back to any section while you work.

## What you will learn

- How earliest finishes are computed, and what the makespan means.
- What the critical path is, and why only it sets the finish time.
- How the reference implementation is organized, and which line protects each guarantee.
- How to test the computation, including its failure exits.
- Where the method fits among related planning methods, and what it does not do.

## Hands-on lab

Implement `critical_path(durations, deps)` in [exercise.py](exercise.py). It returns a map from every task to its earliest finish.

Work through the lab in this order:

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py) first.
2. Write down the inputs, outputs, invariants and error paths.
3. Implement the contract without copying the reference solution.
4. Run the checks below until they pass.
5. Compare with [solution.py](solution.py) and explain why each branch exists.

```bash
# From the repository root — run the reference checks
python scripts/check.py 79-critical-path
# Check your implementation against the acceptance tests
python scripts/check.py 79-critical-path --exercise
```

**Stretch:** shorten one task at a time on the same project and record how the finish time changes, and add at least one original boundary case to the tests.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Links

- **Textbook:** [English](TEXTBOOK.md) · [中文](TEXTBOOK.zh-CN.md)
- **Lab:** [Exercise](exercise.py) · [Solution](solution.py) · [Tests](test_lab.py)
- **More:** [Deep dive](DEEP_DIVE.md)
