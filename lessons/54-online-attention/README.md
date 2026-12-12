# Online softmax and tiled attention

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../18-sampling/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematics

For a scalar query's scores s_i and vector values v_i, maintain max m, normalizer z and numerator u. When new max m' arrives, rescale old state by exp(m−m') before adding exp(s−m'). The result u/z matches exact softmax attention up to floating-point error without materializing a probability vector. This is a CPU teaching recurrence, not a CUDA FlashAttention kernel.

![Online softmax and tiled attention](../../docs/diagrams/mermaid/54-online-attention-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["New score and value"] -->
    B["Update running max"] -->
    C["Rescale old sums"] -->
    D["Return numerator / z"]
```
</details>

## 2. Worked example

Scores [1000,1000] with values [2,4] yield 3 without overflow; adding score 1001 must rescale prior terms.

## 3. Hands-on lab

Implement attention(pairs) streaming (score, vector) items; reject empty input, nonfinite values and dimension mismatch.

Read [tests](test_lab.py), implement [exercise.py](exercise.py) independently, then review [solution.py](solution.py).

```bash
python scripts/check.py 54-online-attention --exercise
python scripts/check.py 54-online-attention
```

## 4. Ablation and advanced study

Implement a merge operation for two independently accumulated blocks; verify associativity up to floating point and explain GPU IO vs FLOPs.

Freeze seeds, inputs and budgets; define baseline and success metrics before comparison. Record failures and all versions. Distinguish this teaching component from production and full-paper replication.

## 5. Mastery check

Pass tests, add one original counterexample, submit a hand derivation and reproducible experiment report. Explain time/space complexity, assumptions and production gaps.

## 6. Primary reading

- https://arxiv.org/abs/2205.14135
