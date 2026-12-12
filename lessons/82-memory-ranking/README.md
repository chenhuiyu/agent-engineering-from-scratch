# Recency, relevance and importance scoring

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../81-memory-ttl/README.md)

**L3 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

A simple retrieval ranker combines normalized relevance, importance and exponential time decay exp(−ln2·age/half_life). The half-life is the age at which recency becomes .5. Weights encode a policy, not universal relevance. Authorization and expiration must filter candidates before scoring. The lab assumes candidates already pass those checks.

![Recency, relevance and importance scoring](../../docs/diagrams/mermaid/82-memory-ranking-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Authorized candidates"] -->
    B["Time decay"] -->
    C["Weighted signals"] -->
    D["Rank memories"]
```
</details>

## 2. Worked example

Two equally relevant memories with equal importance: age 0 outranks age=half_life when recency weight is positive.

## 3. Hands-on lab

rank(rows,half_life,weights) rows=(id,relevance,importance,age); return sorted IDs by weighted score then ID.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 82-memory-ranking --exercise
python scripts/check.py 82-memory-ranking
```

## 4. Ablation and research assignment

Ablate recency, relevance and importance on labeled corrections and preference queries; evaluate stale facts separately.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://arxiv.org/abs/2304.03442
