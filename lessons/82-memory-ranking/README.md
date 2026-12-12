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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Memory ranking may combine relevance, importance and freshness. Exponential decay with half-life T gives freshness 2^(−age/T). Normalize signals before weighted sum; changed score scales alter effective weights. Corrections, revocation and eligibility should be hard filters, not merely soft rank penalties.

### Predict before revealing the answer

**Question:** Old relevance .9, age10; new .7,age0, T10, equal importance. When does new outrank old?

<details><summary>Worked answer</summary>

Old−new=.2w_r−.5w_t, so new wins if w_t>.4w_r. A revoked fact must never win regardless of weights. Historical queries may intentionally seek old eligible revisions.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def rank(rows,half_life,weights):
    import math
    if not math.isfinite(half_life) or half_life<=0 or len(weights)!=3 or any(not math.isfinite(w) or w<0 for w in weights) or sum(weights)<=0:
        raise ValueError("invalid ranking settings")
    scored=[]
    for i,r,importance,age in rows:
        if not all(math.isfinite(x) for x in (r,importance,age)) or not 0<=r<=1 or not 0<=importance<=1 or age<0:raise ValueError("invalid signals")
        score=weights[0]*r+weights[1]*importance+weights[2]*2**(-age/half_life)
        scored.append((-score,i))
    return [i for _,i in sorted(scored)]
```

</details>

```bash
python scripts/check.py 82-memory-ranking
python scripts/check.py 82-memory-ranking --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Label current, historical and stable preference queries; tune half-life/weights only on dev and ablate each signal. Report top-k relevant recall, stale retrieval and downstream use separately, including future timestamps, scale shifts and hard scope constraints.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
