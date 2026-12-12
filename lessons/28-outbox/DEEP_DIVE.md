# Atomic intent publication and delivery semantics

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Write business state and outbox row in the same database transaction; relay publishes pending rows to an external broker. A relay may crash after publish before marking sent, so duplicate delivery remains possible. Consumers need an atomic inbox/deduplication key with their local mutation. Ordering across aggregates and dead-letter handling require explicit policies.

## 2. Worked counterexample

Debit 10 and enqueue event e atomically. Relay sends e twice after crash; consumer that records e and credits in one transaction applies one credit. Recording e before a nontransactional credit can instead lose the credit.

## 3. Layered experiment and research

Implement SQLite outbox/inbox with a fake broker, duplicate deliveries and relay restart. Inject failure before/after transaction commit and publication; report pending age, duplicates observed and applied effects. Compare direct dual-write failure matrix.

Complete the original [exercise](exercise.py) with `python scripts/check.py 28-outbox --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
