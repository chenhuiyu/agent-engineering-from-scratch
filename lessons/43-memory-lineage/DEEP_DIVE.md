# Transitive invalidation and regeneration

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Represent data derivation as directed graph source→artifact. Reachability from deleted sources identifies affected nodes in O(V+E) for a full graph scan. A shared derived summary with retained inputs may require regeneration rather than permanent deletion. Tombstones prevent stale replicas from resurrecting data; physical erasure and backup expiry are separate obligations.

## 2. Worked counterexample

m1→fact→index and m1,m2→summary→cache. Deleting m1 invalidates all descendants, but m2 remains. Rebuild summary from m2 and issue new cache revision; old cache must not serve.

## 3. Layered experiment and research

Construct a multi-parent lineage graph with cycles, duplicate edges and stale replica events. Implement impact set and regeneration classification; verify tombstone ordering and deletion coverage by store. Distinguish immediate online exclusion from backup retention.

Complete the original [exercise](exercise.py) with `python scripts/check.py 43-memory-lineage --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
