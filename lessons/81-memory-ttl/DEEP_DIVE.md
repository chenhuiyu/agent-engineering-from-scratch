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

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Write t=10, TTL5. Valid at14.999? At15? Does expired necessarily mean erased?

<details><summary>Reference answer</summary>

Valid before15, expired at15 with half-open validity [10,15). Logical exclusion does not prove physical erasure, including caches, backups and derived summaries. Wall-clock rollback can extend naive TTL; use appropriate clock and explicit policy.

</details>

**Reference research design**

Virtual clock test exact boundary, overwrite, late ingestion and rollback. Compare no TTL, fixed and type-specific TTL on changing facts; report stale-use, unnecessary forgetting and refresh cost. Invalidate caches at expiry; document logical versus physical retention and deletion.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
