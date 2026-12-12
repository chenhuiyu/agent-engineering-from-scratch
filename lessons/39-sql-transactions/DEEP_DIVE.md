# Atomic invariants and isolation anomalies

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

ACID atomicity groups writes, isolation determines observable concurrent interleavings, durability depends on database/storage settings. Read-then-write without a guard can lose updates. Use conditional UPDATE and unique operation ID in one transaction; inspect affected row count. SQLite's single-writer behavior differs from MVCC databases and does not cover external effects.

## 2. Worked counterexample

Balance 10; A and B read 10, each deduct 7 and write 3. Two accepted debits violate accounting. UPDATE balance=balance-7 WHERE balance>=7 admits only one if atomic.

## 3. Layered experiment and research

Use two SQLite connections on a temp file and deterministic barriers; compare naive update, BEGIN IMMEDIATE and conditional update. Test rollback, duplicate op ID with changed amount, busy timeout and invariant under interleavings. Discuss serializable retry in MVCC.

Complete the original [exercise](exercise.py) with `python scripts/check.py 39-sql-transactions --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
