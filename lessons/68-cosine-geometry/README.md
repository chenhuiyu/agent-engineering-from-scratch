# Cosine geometry and normalization

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../09-rag-retrieval/README.md)

**L1 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

Cosine similarity is dot(u,v)/(||u||₂||v||₂). Unit-normalized Euclidean squared distance equals 2−2cos, so rankings agree for nonzero vectors. Raw dot product also depends on vector magnitude. Zero vectors have undefined cosine. Robust norm computation avoids avoidable overflow or underflow.

![Cosine geometry and normalization](../../docs/diagrams/mermaid/68-cosine-geometry-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Vector pair"] -->
    B["Stable L2 norm"] -->
    C["Normalize"] -->
    D["Dot product"]
```
</details>

## 2. Worked example

[3,4] and [6,8] have cosine 1; [1,0] and [0,1] have 0.

## 3. Hands-on lab

cosine(u,v) returns normalized dot; reject incompatible, nonfinite or zero vectors.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 68-cosine-geometry --exercise
python scripts/check.py 68-cosine-geometry
```

## 4. Ablation and research assignment

Create documents with equal direction but varying norm; compare raw-dot and cosine retrieval with explicit normalization policy.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Dot products combine direction and length; cosine divides by both norms. Unit-normalized embeddings give dot=cos and squared Euclidean distance=2−2cos. Cosine is undefined for zero vectors. Choice must match the embedding training and indexing contract.

### Predict before revealing the answer

**Question:** a=(3,4), b=(6,8), q=(1,0). Compute cosines and dot ranking.

<details><summary>Worked answer</summary>

Both cosines=.6; dots3 and6 favor b. Normalized a and b coincide, distance0. Magnitude might encode useful signal for some models; do not normalize blindly if training expects dot product.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def cosine(u,v):
    import math
    if not u or len(u)!=len(v) or not all(math.isfinite(x) for x in (*u,*v)):
        raise ValueError("invalid vectors")
    a=max(map(abs,u));b=max(map(abs,v))
    if not a or not b:raise ValueError("zero vector")
    x=[z/a for z in u];y=[z/b for z in v]
    return max(-1.,min(1.,sum(i*j for i,j in zip(x,y))/(math.hypot(*x)*math.hypot(*y))))
```

</details>

```bash
python scripts/check.py 68-cosine-geometry
python scripts/check.py 68-cosine-geometry --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Test unit normalization, scale invariance, opposite/perpendicular vectors, zero and extreme values with stable norms. Compare rankings of dot and cosine on a frozen labeled corpus, report retrieval and numerical errors. Avoid interpreting similarity as probability without calibration.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
