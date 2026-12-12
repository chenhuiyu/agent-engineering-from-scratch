# Late-interaction token retrieval

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../09-rag-retrieval/README.md)

**L3 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematics

ColBERT-style MaxSim sums, for each query token, its maximum dot product against document token vectors. It preserves a token-level match even if irrelevant document tokens dilute a mean embedding. Cost O(QDdim) without indexing; normalization, learned encoders and compression are separate from this kernel.

![Late-interaction token retrieval](../../docs/diagrams/mermaid/63-maxsim-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Query token vectors"] -->
    B["Document token vectors"] -->
    C["Max per query token"] -->
    D["Sum maxima"]
```
</details>

## 2. Worked example

q=[[1,0],[0,1]], d=[[1,0],[0,1],[-1,0]] gives MaxSim=2.

## 3. Hands-on lab

Implement maxsim(query,doc) using dot products and reject empty or incompatible vectors.

Read [tests](test_lab.py), implement [exercise.py](exercise.py) independently, then review [solution.py](solution.py).

```bash
python scripts/check.py 63-maxsim --exercise
python scripts/check.py 63-maxsim
```

## 4. Ablation and advanced study

Compare mean pooling and MaxSim on controlled distractor tokens; include latency and memory as well as ranking.

Freeze seeds, inputs and budgets; define baseline and success metrics before comparison. Record failures and all versions. Distinguish this teaching component from production and full-paper replication.

## 5. Mastery check

Pass tests, add one original counterexample, submit a hand derivation and reproducible experiment report. Explain time/space complexity, assumptions and production gaps.

## 6. Primary reading

- https://arxiv.org/abs/2004.12832
