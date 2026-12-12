# Memory lineage, deletion and derived artifacts

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../25-memory-versioning/README.md)

**L3 · 90–150 minutes · standard-library Python**

## 1. Why this matters and how it works

A memory may appear in raw messages, extracted facts, summaries, retrieval indexes and cached prompts. Deleting one row cannot guarantee removal from derived artifacts. Represent derivation as a directed graph from source to dependent. The transitive closure of a deletion target identifies affected artifacts in O(V+E) time; shared summaries may require regeneration from retained sources instead of blanket erasure. Production systems also need access checks, retention policy, tombstones, cache invalidation, backup expiration and audit evidence. This lab computes an impact set, not physical deletion or legal compliance.

Figure: derivation is a directed graph from source to dependent; the transitive closure of a deletion target is the impact set, in O(V+E).

![Derivation graph and the transitive impact set](../../docs/diagrams/mermaid/43-memory-lineage-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Sources"] --> B["Derived artifacts"]
    B --> C["Derivation DAG"]
    C --> D["affected(edges, targets)"]
    D --> E["Transitive closure"]
    E --> F["Impact set in O(V+E)"]
    F --> G["Delete target + all dependents"]
```
</details>

## 2. Worked example

message1 feeds fact1 and summary1; fact1 feeds vector1; summary1 and vector1 feed cached_context. Deleting message1 affects all five nodes, but unrelated message2 survives.

Figure: message1 feeds fact1, summary1, vector1 and cached_context; unrelated message2 survives.

![Worked example: deleting message1 affects five nodes](../../docs/diagrams/mermaid/43-memory-lineage-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["message1"] --> B["fact1"]
    A --> C["summary1"]
    B --> D["vector1"]
    C --> E["cached_context"]
    D --> E
    F["Delete message1"] --> G["Affects: message1, fact1, summary1, vector1, cached_context"]
    H["message2"] --> I["Unrelated: survives"]
```
</details>

## 3. Implementation lab

Implement affected(edges, targets) where edges are (source, dependent) pairs. Include the targets themselves, handle multiple parents, duplicate edges and cycles, and return a set.

Read the [tests](test_lab.py) and implement [exercise.py](exercise.py) before inspecting [solution.py](solution.py).

```bash
python scripts/check.py 43-memory-lineage --exercise
python scripts/check.py 43-memory-lineage
```

## 4. Failure-driven advanced assignment

Add a regeneration planner that separates exclusive derived data from mixed-source summaries. Simulate stale replicas and out-of-order deletion events. Specify a verification query that checks every online index without treating eventual backup expiration as immediate erasure.

Figure: a summary mixing sources must be regenerated from retained sources; backup expiration is not immediate erasure.

![Shared summaries: regenerate, do not blanket-erase](../../docs/diagrams/mermaid/43-memory-lineage-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Shared summary mixes sources"] --> B["Blanket erasure destroys retained data"]
    B --> C["Regenerate from retained sources"]
    C --> D["Exclusive derived data: erase"]
    D --> E["Mixed summaries: rebuild, not just delete"]
    F["Backups and caches"] --> G["Expiration is not immediate erasure"]
    G --> E
```
</details>

## 5. Mastery check

Submit the passing tests, at least one original counterexample, an experiment or failure trace, and a short design review explaining assumptions, trade-offs and limitations. Distinguish what the code proves from production guarantees it does not provide.

## 6. Primary reading

- https://www.w3.org/TR/prov-dm/

Read the primary source and compare its production contract with the teaching implementation; record the version or access date.

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

A derived summary or embedding depends on source facts. Lineage records that relationship so updates or deletion invalidate every dependent record. A single-source delete is insufficient if stale derived artifacts remain retrievable. The dependency graph may have cycles or shared descendants; traverse with visited set.

### Predict before revealing the answer

**Question:** Source A feeds summary B and embedding C; B feeds answer cache D. Delete A. Which must be invalidated?

<details><summary>Worked answer</summary>

A,B,C,D, unless a derived artifact is recomputed without A and reauthorized. Use reverse dependency reachability and versioned source IDs. Logical invalidation must happen before retrieval, while physical removal may be asynchronous.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def affected(edges, targets):
    from collections import defaultdict, deque
    children = defaultdict(set)
    for source, dependent in edges:
        children[source].add(dependent)
    seen = set(targets)
    pending = deque(seen)
    while pending:
        node = pending.popleft()
        for child in children[node]:
            if child not in seen:
                seen.add(child)
                pending.append(child)
    return seen
```

</details>

```bash
python scripts/check.py 43-memory-lineage
python scripts/check.py 43-memory-lineage --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Build graph with shared dependencies and cycles; invalidate transitive dependents in O(V+E) reachable subgraph. Compare direct-only and closure invalidation, track stale retrieval and unnecessary invalidation. Test recomputation with new revision, missing lineage fail-closed policy and backup retention separately.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
