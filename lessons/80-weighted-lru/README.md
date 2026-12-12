# Byte-budgeted LRU cache

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../56-prefix-cache/README.md)

**L4 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

A count-limited cache fails when entries have unequal sizes. Weighted LRU evicts least-recently accessed entries until total bytes fit the budget. Reads update recency, replacing an entry subtracts its old weight, and oversize entries must not silently violate the budget. This single-process implementation does not address concurrency or distributed coherence.

![Byte-budgeted LRU cache](../../docs/diagrams/mermaid/80-weighted-lru-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Incoming value bytes"] -->
    B["Check byte budget"] -->
    C["Evict oldest"] -->
    D["Store and update weight"]
```
</details>

## 2. Worked example

Budget 5, a=2,b=3; access a, insert c=3 → evict b.

## 3. Hands-on lab

Cache(capacity), get(key)→bytes or None, put(key,value:bytes)→bool; oversized value rejected without modifying cache.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 80-weighted-lru --exercise
python scripts/check.py 80-weighted-lru
```

## 4. Ablation and research assignment

Replay a skewed access trace under entry-count LRU and byte-budget LRU; report byte hit rate and eviction count.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://docs.python.org/3/library/collections.html#collections.OrderedDict
