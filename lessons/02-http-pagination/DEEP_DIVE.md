# Stable pagination and API consistency

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Offset pagination indexes a changing ordered set; insertions shift the indices. Keyset pagination seeks a stable compound key such as (timestamp,id) in O(log N) plus page size using a suitable index. A cursor should bind query and ordering; only a snapshot or high-water mark supplies stronger consistency. Deduplication cannot recover omitted records.

## 2. Worked counterexample

Read [10,20], insert 5, then offset 2 returns [20,30]; keyset after 20 returns [30,40] but misses the new 5. An empty page with next cursor is not terminal.

## 3. Layered experiment and research

Simulate page mutations and tied timestamps; compare offset, keyset, frozen snapshot by duplicates, omissions and requests. Inject cursor cycles, 429 and permanent errors. Distinguish synchronization reconciliation from retry.

Complete the original [exercise](exercise.py) with `python scripts/check.py 02-http-pagination --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** First page [10,20], then insert 5 at the front of [10,20,30,40]. What does offset=2 return, and what does keyset >20 return?

<details><summary>Reference answer</summary>

Offset returns [20,30], duplicating 20. Keyset returns [30,40], missing the late 5 relative to the final collection. Snapshot isolation would read the original four IDs. Cursor cycles require a set of seen tokens and a hard page limit; an empty page with a new token is not terminal.

</details>

**Reference research design**

Use virtual time for two 429 responses followed by success. Parse valid Retry-After, wait at most the remaining global deadline, then retry the same cursor. 401/403 require separate credential/permission handling; do not loop blindly. Record attempts, page IDs, duplicate IDs and missing original/final IDs separately. Reconcile incremental updates using stable IDs and overlap, not an assumed page count.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
