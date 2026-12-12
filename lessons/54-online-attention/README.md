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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Attention is a normalized weighted sum. Direct exponentials overflow on large logits. Subtracting a common maximum preserves ratios. Online attention keeps state (m,z,u), rescales old sums when a new maximum arrives, then adds new contributions. A block merge is associative in exact arithmetic, not bitwise identical in floating point.

### Predict before revealing the answer

**Question:** Scores [1000,999], scalar values [2,4]. Compute stable output and explain why naive exp fails.

<details><summary>Worked answer</summary>

Weights proportional [1,e^-1], normalized [.7311,.2689]; output≈2.53788. Direct exp(1000) exceeds ordinary floating range. For vector values, u is a vector and uses the same rescale factor componentwise.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def attention(pairs):
    import math
    m=float("-inf");z=0.;u=None
    for s,v in pairs:
        v=list(v)
        if not math.isfinite(s) or not v or not all(math.isfinite(x) for x in v):
            raise ValueError("invalid score or value")
        if u is None:u=[0.]*len(v)
        if len(v)!=len(u):raise ValueError("dimension mismatch")
        nxt=max(m,s)
        a=math.exp(m-nxt);b=math.exp(s-nxt)
        z=a*z+b
        u=[a*x+b*y for x,y in zip(u,v)]
        m=nxt
    if u is None:raise ValueError("empty input")
    return [x/z for x in u]
```

</details>

```bash
python scripts/check.py 54-online-attention
python scripts/check.py 54-online-attention --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Compare dense stable reference, streaming recurrence and tiled merges over fixed random shapes and extreme scores; test empty/all-masked input policy and dimensions. Check sequential/reverse/tree reduction tolerance by dtype. GPU IO/latency requires real kernel and synchronized profiling, not a CPU loop inference.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
