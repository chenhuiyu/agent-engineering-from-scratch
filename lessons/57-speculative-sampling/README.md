# Speculative sampling distribution correction

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../18-sampling/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematics

Given target p and draft q, accept proposed x~q with min(1,p(x)/q(x)); rejected mass is 1−Σmin(p,q). Resample from normalized positive residual (p−q)+. The sum of accepted and residual masses equals p exactly. This single-token analytic exercise does not implement multi-token draft verification or actual speedup.

![Speculative sampling distribution correction](../../docs/diagrams/mermaid/57-speculative-sampling-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Draft q and target p"] -->
    B["Accepted min(p,q)"] -->
    C["Residual positive mass"] -->
    D["Exact target p"]
```
</details>

## 2. Worked example

p=[.8,.2], q=[.5,.5]: accepted mass [.5,.2], rejection .3, residual [.3,0].

## 3. Hands-on lab

Implement correction(p,q) returning acceptance mass and residual (unnormalized), reject invalid distributions.

Read [tests](test_lab.py), implement [exercise.py](exercise.py) independently, then review [solution.py](solution.py).

```bash
python scripts/check.py 57-speculative-sampling --exercise
python scripts/check.py 57-speculative-sampling
```

## 4. Ablation and advanced study

Sample from the corrected mixture and compare empirical frequencies to target with confidence intervals; measure acceptance as draft divergence increases.

Freeze seeds, inputs and budgets; define baseline and success metrics before comparison. Record failures and all versions. Distinguish this teaching component from production and full-paper replication.

## 5. Mastery check

Pass tests, add one original counterexample, submit a hand derivation and reproducible experiment report. Explain time/space complexity, assumptions and production gaps.

## 6. Primary reading

- https://arxiv.org/abs/2211.17192
