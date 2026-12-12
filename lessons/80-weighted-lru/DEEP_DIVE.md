# Byte accounting, locality and eviction regret

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Count-based LRU limits objects, not memory. Weighted LRU enforces Σbytes≤capacity and uses recency as an eviction heuristic; large low-value objects can evict many useful small ones. OrderedDict operations are amortized O(1) per hit or eviction, with a put costing O(number evicted). Metadata overhead, pinned references, concurrent readers and immutable value ownership matter outside a toy cache.

## 2. Worked counterexample

Capacity 10; items a,b,c each 3 bytes. Insert x size9: all three must evict; one later miss each. An admission policy may reject x if expected value too low, even though it fits alone.

## 3. Layered experiment and research

Replay mixed-size Zipf and scan workloads under count LRU, byte LRU and a size-aware admission rule. Report hit rate, byte-hit rate, estimated saved work and eviction churn. Test replacement size changes, oversize reject without mutation, zero-size entries and pinned blocks.

Complete the original [exercise](exercise.py) with `python scripts/check.py 80-weighted-lru --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Capacity10, a,b,c each3 bytes, insert x size9. What evicted? What if x size11?

<details><summary>Reference answer</summary>

All three must be evicted for x9. x11 cannot fit even alone; reject without mutation. Admission policy may avoid x9 if expected value low. A hit and each eviction amortized O(1) with hash+ordered list.

</details>

**Reference research design**

Replay mixed-size Zipf, scans and repeated large objects; compare count LRU, byte LRU and size-aware admission at equal byte caps. Measure object/byte hit rates, saved work and churn. Test replacement size, oversize, zero size and pinned entries; distinguish payload and actual memory.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
