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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

TTL bounds record freshness relative to a time source. It is not a deletion or consent policy. For in-process relative time use monotonic clock; across restarts use a defined persistent timestamp or authoritative service time. Filter expired records before ranking; lazy cleanup may retain bytes physically.

### Predict before revealing the answer

**Question:** Write t=10, TTL5. Valid at14.999? At15? Does expired necessarily mean erased?

<details><summary>Worked answer</summary>

Valid before15, expired at15 with half-open validity [10,15). Logical exclusion does not prove physical erasure, including caches, backups and derived summaries. Wall-clock rollback can extend naive TTL; use appropriate clock and explicit policy.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
class Memory:
    def __init__(self):
        self.data={};self.last=float("-inf")
    def clock(self,now):
        import math
        if not math.isfinite(now) or now<self.last:raise ValueError("invalid clock")
        self.last=now
    def put(self,key,value,now,ttl):
        import math
        if not math.isfinite(ttl) or ttl<=0 or not math.isfinite(now+ttl):raise ValueError("invalid ttl")
        self.clock(now);self.data[key]=(value,now+ttl)
    def get(self,key,now):
        self.clock(now)
        row=self.data.get(key)
        if row is None or now>=row[1]:return None
        return row[0]
```

</details>

```bash
python scripts/check.py 81-memory-ttl
python scripts/check.py 81-memory-ttl --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Virtual clock test exact boundary, overwrite, late ingestion and rollback. Compare no TTL, fixed and type-specific TTL on changing facts; report stale-use, unnecessary forgetting and refresh cost. Invalidate caches at expiry; document logical versus physical retention and deletion.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
