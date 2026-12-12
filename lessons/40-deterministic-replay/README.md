<!-- landing-page -->
# Deterministic replay and event-sourced execution

[中文讲义](README.zh-CN.md) · [Previous lesson](../39-sql-transactions/) · [Course home](../../README.md) · [Next lesson](../41-fencing-tokens/)

**Level:** L4 · **Suggested time:** 90–150 minutes · **Prerequisites:** Lesson 27, especially checkpoints and recovery

## Read the full chapter

Start here: **[Textbook: Deterministic replay — the same events, the same state, zero new tool calls](TEXTBOOK.md)** — the complete book-style chapter. It starts from an agent that crashes halfway through a task, defines the five ideas the chapter rests on (event, fold, determinism, sequence number, snapshot), builds one pure replay function line by line, shows why recording beats re-running, proves the prefix property it rests on, and ends with exercises and full solutions. ([中文完整教材](TEXTBOOK.zh-CN.md))

After this lesson you will be able to rebuild a finished task from its recorded events, explain why replay must never call a tool, and say exactly what determinism does and does not guarantee — see Done when below.

First pass: Sections 1–4, then the lab; second pass: Sections 5–9, then the advanced assignment in the deep dive — the mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does.

![Replay folds an ordered event history into state](../../docs/diagrams/mermaid/40-deterministic-replay-1.svg)
*Figure: an ordered event history folds into deterministic state; nondeterministic calls are recorded, never re-executed.*

## Chapter map

1. A question that needs a replay
2. Five words that do all the work
3. One complete run, step by step
4. Building the replay
5. Everything that can go wrong
6. The hard question: why record instead of re-run?
7. From code to a state machine
8. The mathematics of the fold
9. The cost of remembering everything
10. Three ways to rebuild state
11. Five misunderstandings
12. Worked exercises with full solutions
13. Summary and next step

## Hands-on lab

Implement `replay(events)` in [exercise.py](exercise.py). Events are dicts with 1-based contiguous `seq`, `kind`, and an optional `value`. Start once, accept `tool_result` only while running, finish once, and reject every invalid transition and sequence gap. An empty history returns the new state. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py) first, write down the inputs, outputs, invariants and error paths, and implement the contract without copying the reference solution. Python standard library only.

```bash
# From the repository root — run the reference checks
python scripts/check.py 40-deterministic-replay
# Check your implementation against the acceptance tests
python scripts/check.py 40-deterministic-replay --exercise
```

After finishing, compare with [solution.py](solution.py) and explain why each branch exists.

**Stretch:** version event schemas and replay old fixtures after a workflow upgrade. Design append-only storage with atomic sequence allocation, snapshots, compaction and recovery.

## Done when

- [ ] I can explain what deterministic replay guarantees and what it does not.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Links

- **Textbook:** [English](TEXTBOOK.md) · [中文](TEXTBOOK.zh-CN.md)
- **Lab:** [Exercise](exercise.py) · [Solution](solution.py) · [Tests](test_lab.py)
- **More:** [Deep dive](DEEP_DIVE.md)
- **Further reading:** [Temporal retry policies](https://docs.temporal.io/encyclopedia/retry-policies)
