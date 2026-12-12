# Temporal validity, expiry and stale reads

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

TTL limits freshness relative to a clock; it is not the same as event time, user consent or deletion. In-memory relative TTL uses monotonic time; persistent expiry across restarts needs a defined wall-clock timestamp or authoritative service clock. Filter expired records before ranking. Lazy expiry can keep physical data beyond logical expiration, so background cleanup and deletion contracts remain separate.

## 2. Worked counterexample

Fact written t=10, TTL5: valid at14.999, expired at15. A read returning stale cached value after15 violates logical TTL even if underlying DB row will be cleaned later. A monotonic timestamp from another process may not be comparable.

## 3. Layered experiment and research

Build virtual-time tests for exact boundary, overwrite, delayed ingestion and clock rollback. Compare fixed TTL, type-specific TTL and no TTL on changing facts; report stale answer rate, unnecessary forgetting and refresh cost. Add cache invalidation and distinguish logical exclusion from physical deletion.

Complete the original [exercise](exercise.py) with `python scripts/check.py 81-memory-ttl --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
