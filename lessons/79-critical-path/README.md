# Critical-path planning under dependencies

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../07-workflows-planning/README.md)

**L4 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

A DAG's earliest completion time for node v is duration(v)+max completion of its predecessors. The maximum over nodes is a lower bound on makespan with unlimited workers; finite workers and resource contention increase latency. Topological processing detects cycles instead of recursively waiting forever.

![Critical-path planning under dependencies](../../docs/diagrams/mermaid/79-critical-path-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Dependency DAG"] -->
    B["Topological order"] -->
    C["Earliest finish"] -->
    D["Makespan bound"]
```
</details>

## 2. Worked example

A=2,B=4 depend on none; C=3 after A,B. Earliest completion C=7.

## 3. Hands-on lab

critical_path(durations,deps) returns earliest finish map; validate missing nodes, negative durations and cycles.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 79-critical-path --exercise
python scripts/check.py 79-critical-path
```

## 4. Ablation and research assignment

Add a worker limit and compare list scheduling against the critical-path lower bound; explain queueing overhead.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://docs.python.org/3/library/graphlib.html
