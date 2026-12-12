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
