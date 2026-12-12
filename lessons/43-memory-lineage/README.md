# Memory lineage, deletion and derived artifacts

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../25-memory-versioning/README.md)

**L3 · 90–150 minutes · standard-library Python**

## 1. Why this matters and how it works

A memory may appear in raw messages, extracted facts, summaries, retrieval indexes and cached prompts. Deleting one row cannot guarantee removal from derived artifacts. Represent derivation as a directed graph from source to dependent. The transitive closure of a deletion target identifies affected artifacts in O(V+E) time; shared summaries may require regeneration from retained sources instead of blanket erasure. Production systems also need access checks, retention policy, tombstones, cache invalidation, backup expiration and audit evidence. This lab computes an impact set, not physical deletion or legal compliance.

## 2. Worked example

message1 feeds fact1 and summary1; fact1 feeds vector1; summary1 and vector1 feed cached_context. Deleting message1 affects all five nodes, but unrelated message2 survives.

## 3. Implementation lab

Implement affected(edges, targets) where edges are (source, dependent) pairs. Include the targets themselves, handle multiple parents, duplicate edges and cycles, and return a set.

Read the [tests](test_lab.py) and implement [exercise.py](exercise.py) before inspecting [solution.py](solution.py).

```bash
python scripts/check.py 43-memory-lineage --exercise
python scripts/check.py 43-memory-lineage
```

## 4. Failure-driven advanced assignment

Add a regeneration planner that separates exclusive derived data from mixed-source summaries. Simulate stale replicas and out-of-order deletion events. Specify a verification query that checks every online index without treating eventual backup expiration as immediate erasure.

## 5. Mastery check

Submit the passing tests, at least one original counterexample, an experiment or failure trace, and a short design review explaining assumptions, trade-offs and limitations. Distinguish what the code proves from production guarantees it does not provide.

## 6. Primary reading

- https://www.w3.org/TR/prov-dm/

Read the primary source and compare its production contract with the teaching implementation; record the version or access date.
