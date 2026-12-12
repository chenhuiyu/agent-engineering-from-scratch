<!-- landing-page -->
# Continuous batching scheduling

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../55-kv-memory/README.md)

> **Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)** — the complete textbook treatment, with the story, the definitions, worked examples, the code explained line by line, the failure modes, the derivations, and exercises Q1–Q5 with full solutions.

**L5 · 90–180 min · Python 3.11+ standard library**

## What you will learn

- How a finished slot wastes capacity under static batching, and what continuous batching does about it.
- The two scheduling rules as code: fixed batches versus a min-heap of slot free times.
- How to compute completion times by hand, and what the mean, the makespan, and utilization each measure.
- When continuous batching helps, and the four cases where the gain vanishes.
- What the tick model leaves out: arrivals, prefill cost, and KV memory.

## What you need

- Python 3.11 or newer, standard library only.
- No GPU, no API key, no account, no network access.
- A terminal and a text editor.
- About 90–180 minutes, including the exercises.

## Where this lesson sits

- Builds on: [Lesson 55, KV cache memory](../55-kv-memory/README.md), where the memory budget that limits admission is priced.
- Leads to: [Lesson 59, AST symbol indexing](../59-ast-index/README.md), where scheduling turns into finding the work worth doing.
- In the textbook arc, this is the third of three chapters on serving: memory accounting (55), sharing it (56), then scheduling around it (58).

## Done means

- All lab tests pass (see below).
- You can schedule a small workload by hand under both rules, and say where they differ.
- You can state the per-request guarantee, and the model it holds inside.
- You can name three workloads where the gain vanishes, and the signature of each.

## Run the lab

1. Read [test_lab.py](test_lab.py): each test names the contract it protects.
2. Implement `schedule(lengths, capacity, continuous)` in [exercise.py](exercise.py).
3. Run the tests against your implementation:

```bash
python scripts/check.py 58-continuous-batching --exercise
```

4. Compare with the reference implementation:

```bash
python scripts/check.py 58-continuous-batching
```

The second command runs the same tests against [solution.py](solution.py).

## After the lab

- Read [DEEP_DIVE.md](DEEP_DIVE.md) for the advanced companion to this chapter.
- Continue to [Lesson 59, AST symbol indexing](../59-ast-index/README.md).

## Files

- [TEXTBOOK.md](TEXTBOOK.md) — the full chapter. Start here.
- [exercise.py](exercise.py) — the lab: implement the continuous batching scheduler.
- [solution.py](solution.py) — the reference implementation.
- [test_lab.py](test_lab.py) — the tests your implementation must pass.
- [DEEP_DIVE.md](DEEP_DIVE.md) — advanced reading: prefill chunking, token budgets, and fairness.
