# Crash consistency and checkpoint boundaries

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

A checkpoint records a durable prefix of execution. The recovery invariant is that completed local work is represented by a committed state, while unfinished work is either safe to retry or explicitly uncertain. For external effects, a checkpoint written before the effect risks omission if treated complete; one written after risks duplication. Persist intent plus a stable effect ID and reconcile on recovery.

## 2. Worked counterexample

After an external fake tool increments a counter, crash before writing step=done. A restart that only inspects the checkpoint calls it again. A durable receipt or idempotent operation ID resolves ambiguity.

## 3. Layered experiment and research

Enumerate crash points around every durable write and fake action; restart from disk, not an in-memory object. Assert no duplicate effect and final state equivalence. Compare checkpoint frequency and write volume; document fsync/transaction assumptions.

Complete the original [exercise](exercise.py) with `python scripts/check.py 27-checkpoint --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
