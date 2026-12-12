# Authorization before retrieval and cache reuse

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Access control must filter candidate documents before ranking and generation; filtering after top-k can leak existence through scores or reduce authorized recall. Every cache key must include authorization scope, model/data version and relevant policy revision. Recheck on permission change; tenant ID supplied by a model is not trusted identity.

## 2. Worked counterexample

Tenant A owns 1 relevant item, B owns 10 higher-scored items. Global top5 then filter returns none to A, whereas A-scoped ranking returns the correct item. A cached answer from B must not be served to A.

## 3. Layered experiment and research

Build two tenants with overlapping document IDs and permissions. Compare prefilter vs postfilter recall; test revoked permission, stale cache, guessed IDs and side-channel-aware generic errors. Report authorized success and unauthorized exposure, including retrieval traces.

Complete the original [exercise](exercise.py) with `python scripts/check.py 30-tenant-isolation --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Tenant A and B both have document id=7. Cache key is just document ID. What can go wrong?

<details><summary>Reference answer</summary>

B may receive A's cached record. Cache identity must include tenant/resource version and relevant authorization state; filter authorized candidates before retrieval. Revocation requires invalidation or a fresh authority check.

</details>

**Reference research design**

Create two synthetic tenants with colliding keys and different secrets; test retrieval, tool calls, cache hits, background jobs and error messages. Compare unsafe shared cache baseline versus scoped keys. Report legitimate success and unauthorized candidates/effects, including a revocation race; no real tenant data.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
