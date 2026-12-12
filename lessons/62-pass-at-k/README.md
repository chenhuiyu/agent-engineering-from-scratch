# Unbiased finite-sample pass@k

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../46-grouped-eval-splits/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematics

If n sampled completions contain c correct solutions, the HumanEval estimator is 1−C(n−c,k)/C(n,k), assuming exchangeable independent generation across completions and n≥k. Compute the no-success probability as a product rather than huge binomial coefficients. Aggregate per-problem estimates, not pooled completions. Correlated samples or test leakage change interpretation.

![Unbiased finite-sample pass@k](../../docs/diagrams/mermaid/62-pass-at-k-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Sample n completions"] -->
    B["Count c correct"] -->
    C["No-success probability"] -->
    D["One minus product"]
```
</details>

## 2. Worked example

n=5,c=2,k=2: 1−3/5×2/4=.7.

## 3. Hands-on lab

Implement pass_at_k(n,c,k) validating integer constraints and using a stable product.

Read [tests](test_lab.py), implement [exercise.py](exercise.py) independently, then review [solution.py](solution.py).

```bash
python scripts/check.py 62-pass-at-k --exercise
python scripts/check.py 62-pass-at-k
```

## 4. Ablation and advanced study

Compare pass@1, pass@5 and token cost with fixed n and task sets; bootstrap over problems, not individual completions.

Freeze seeds, inputs and budgets; define baseline and success metrics before comparison. Record failures and all versions. Distinguish this teaching component from production and full-paper replication.

## 5. Mastery check

Pass tests, add one original counterexample, submit a hand derivation and reproducible experiment report. Explain time/space complexity, assumptions and production gaps.

## 6. Primary reading

- https://arxiv.org/abs/2107.03374
