# Leave-one-out reward baselines

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../51-grpo-advantages/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

For K independent samples under one prompt, b_i=Σ_{j≠i}r_j/(K−1); A_i=r_i−b_i. Unlike subtracting the inclusive mean, the baseline excludes the action's own reward, making it action-independent under independent sampling. The sum of advantages is zero; correlated completions violate the independence assumption.

![Leave-one-out reward baselines](../../docs/diagrams/mermaid/72-rloo-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Independent completions"] -->
    B["Exclude own reward"] -->
    C["Leave-one-out mean"] -->
    D["Centered advantages"]
```
</details>

## 2. Worked example

Rewards [0,1,2] give [-1.5,0,1.5]. K=1 is undefined.

## 3. Hands-on lab

rloo(rewards) returns advantages for at least two finite values.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 72-rloo --exercise
python scripts/check.py 72-rloo
```

## 4. Ablation and research assignment

Estimate gradient variance for independent and deliberately correlated samples; compare inclusive mean and leave-one-out scaling.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://arxiv.org/abs/2402.14740
