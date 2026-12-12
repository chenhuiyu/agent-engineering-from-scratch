# TTL and time-aware memory retrieval

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../25-memory-versioning/README.md)

**L3 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

A fact can expire even when semantically relevant. Use explicit observation time, expiration and a caller-provided monotonic clock for relative TTL. An expired value must not appear in retrieval; TTL is not consent, physical deletion, or a substitute for lineage propagation. Keep time semantics separate from recency ranking.

![TTL and time-aware memory retrieval](../../docs/diagrams/mermaid/81-memory-ttl-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Write fact and expiry"] -->
    B["Trusted monotonic clock"] -->
    C["Expiration filter"] -->
    D["Return valid fact"]
```
</details>

## 2. Worked example

A fact stored at t=10 with TTL=5 is valid at 14.9 and invalid at 15.

## 3. Hands-on lab

Memory.put(key,value,now,ttl) and get(key,now); reject decreasing time and invalid ttl; return None when missing or expired.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 81-memory-ttl --exercise
python scripts/check.py 81-memory-ttl
```

## 4. Ablation and research assignment

Compare TTL policies on synthetic changing facts; report stale-answer rate and unnecessary forgetting, and integrate deletion lineage.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://docs.python.org/3/library/time.html#time.monotonic
