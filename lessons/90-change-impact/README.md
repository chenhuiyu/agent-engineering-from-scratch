# Reverse dependency change-impact analysis

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../89-import-graph/README.md)

**L3 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

If module A imports B, a change to B may affect A and transitive importers. Build reverse edges and compute reachable nodes with BFS/DFS in O(V+E). Cycles in imports are valid graph structures and must not loop forever. The result is a conservative candidate impact set, not a proof of behavior change.

![Reverse dependency change-impact analysis](../../docs/diagrams/mermaid/90-change-impact-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Import graph"] -->
    B["Reverse edges"] -->
    C["Reachability traversal"] -->
    D["Affected modules"]
```
</details>

## 2. Worked example

A→B,B→C and D independent; change C affects {A,B,C}.

## 3. Hands-on lab

impact(dependencies,changed) where dependencies maps module to imports, return all transitively affected modules including changed.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 90-change-impact --exercise
python scripts/check.py 90-change-impact
```

## 4. Ablation and research assignment

Combine static graph and test coverage to select a regression subset; measure missed failures under dynamic imports.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://docs.python.org/3/library/collections.html#collections.deque
