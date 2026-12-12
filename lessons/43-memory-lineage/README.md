<!-- landing-page -->
# Memory lineage, deletion and derived artifacts

[中文讲义](README.zh-CN.md) · [Previous lesson](../42-authority-boundaries/) · [Course home](../../README.md) · [Next lesson](../44-trace-sampling/)

**Level:** L3 · **Suggested time:** 90–150 minutes · **Prerequisites:** Lesson 25, especially memory versioning (Lesson 25); Lesson 10, memory · **Python:** standard library only

## Read the full chapter

Start here: **[Textbook: Memory lineage — deleting a memory means deleting everything it became](TEXTBOOK.md)** — the complete book-style chapter. It starts from a user who asks to delete a trip to Lisbon and finds the memory alive in a fact, a summary, a vector, and a cache, defines the five ideas the chapter rests on (lineage, derivation graph, impact set, tombstone, regeneration), builds the impact-set search one line at a time, explains why deletion must be transitive, proves the linear running time, measures it at scale, and compares four ways to delete. ([中文完整教材](TEXTBOOK.zh-CN.md))

After this lesson you will be able to trace any deletion through the queue by hand and say exactly which layer each node is discovered in — see Done when below. One warning up front: deletion is a graph problem, not a row problem, and deleting the row only deletes the evidence that a deletion was requested.

First pass: Sections 1–4, then the lab; second pass: Sections 5–9, then the research experiment in the deep dive — the mathematics in Sections 6 and 8 is the reason the code in Section 4 looks the way it does.

## What you will learn

- The five ideas the chapter rests on: lineage, derivation graph, impact set, tombstone, and regeneration.
- How to compute an impact set with a breadth-first search, and why the `seen` set is the termination condition.
- Why deletion must follow every edge to the end, and what direct-only invalidation leaves behind.
- How to prove the search runs in linear time, and how to check that bound with measured timings.
- How to classify affected nodes after the search: delete, regenerate under a new revision, or tombstone.
- What the search deliberately does not do: delete rows, write tombstones, expire backups, or enforce a retention policy.

## Before you start

You should be comfortable with Lesson 25's memory versioning and Lesson 10's memory, because this lesson assumes derivation is recorded as edges and focuses on what a deletion must follow. If you have not done Lesson 25 yet, do it first: the impact set only makes sense once you know where lineage comes from and how versions are tracked.

## Hands-on lab

Implement `affected(edges, targets)` in [exercise.py](exercise.py): return the set of all nodes reachable from the targets by following edges forward, including the targets themselves, handling cycles, duplicate edges, and missing targets. Read [test_lab.py](test_lab.py) first, implement the contract without copying the reference solution, then compare with [solution.py](solution.py). Python 3.11+ standard library only.

```bash
# From the repository root — run the reference checks
python scripts/check.py 43-memory-lineage
# Check your implementation against the acceptance tests
python scripts/check.py 43-memory-lineage --exercise
```

The lab computes an impact set, not physical deletion or legal compliance. Deleting the rows, invalidating the cache, expiring the backups, and writing the tombstone are separate operations, performed by separate components after this function returns. A shared summary built from a deleted source and a retained source should be regenerated, not deleted — that classification is the subject of Section 9.

**Stretch:** build a larger graph with a shared dependent and a cycle, run the reference search on it, and confirm the shared node is counted once and the cycle terminates. Then add one original counterexample — for example a deletion where direct-only invalidation misses the most user-visible artifact — and a hand derivation of the running-time bound.

Record the baseline first: run the reference checks before you change anything, so a later failure is a change you made and not a broken starting point.

## Done when

- [ ] I can trace a deletion through the queue by hand and name the layer each node is discovered in.
- [ ] I can explain why direct-only invalidation misses the cache on the lab graph, and why no depth limit fixes that.
- [ ] My exercise passes the provided tests.
- [ ] I added one original counterexample and a hand derivation with a reproducible experiment report.
- [ ] I can describe what is missing for production deployment: lineage completeness, tombstones, backup expiry, and audit.

## Links

- **Textbook:** [English](TEXTBOOK.md) · [中文](TEXTBOOK.zh-CN.md)
- **Lab:** [Exercise](exercise.py) · [Solution](solution.py) · [Tests](test_lab.py)
- **More:** [Deep dive](DEEP_DIVE.md)

Bring your failing test to the discussion, not just the error message.
