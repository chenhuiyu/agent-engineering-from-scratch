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

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Balance10, two concurrent withdrawals7. If each reads10 and writes3, what goes wrong? What condition should update use?

<details><summary>Reference answer</summary>

Both appear successful while only one debit is represented. Use UPDATE ... SET balance=balance−7 WHERE balance>=7 within a transaction and require rowcount1; second sees insufficient balance. Handle busy/serialization conflicts with bounded retries.

</details>

**Reference research design**

Use two connections to a temporary DB and interleave reads/updates, compare naive and conditional/transactional writes. Inject rollback and process interruption, assert balance invariant and operation IDs. State exact isolation semantics and busy handling; keep external service actions outside DB transaction and reconcile.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
