# Generalized advantage estimation

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../47-discounted-returns/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematics

The TD residual is δ_t=r_t+γ(1-d_t)V_{t+1}-V_t. GAE recursively sums residuals with factor γλ and terminal masks. λ=0 gives the one-step residual; λ=1 telescopes to a bootstrapped return minus V. At a time-limit boundary, distinguish bootstrap masking from cross-episode trace masking in real collectors.

![Generalized advantage estimation](../../docs/diagrams/mermaid/48-gae-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Rewards and values"] -->
    B["TD residual"] -->
    C["Backward γλ scan"] -->
    D["Advantages"]
```
</details>

## 2. Worked example

Rewards [1,2], values [.5,1,9], done [False,True], γ=.9 give δ=[1.4,1]. λ=.5 gives [1.85,1].

## 3. Hands-on lab

Implement gae(rewards,values,done,gamma,lam) with T+1 values and terminal resets.

Read [tests](test_lab.py), implement [exercise.py](exercise.py) independently, then review [solution.py](solution.py).

```bash
python scripts/check.py 48-gae --exercise
python scripts/check.py 48-gae
```

## 4. Ablation and advanced study

Sweep λ on a seeded noisy value estimator; measure variance and error against exact returns.

Freeze seeds, inputs and budgets; define baseline and success metrics before comparison. Record failures and all versions. Distinguish this teaching component from production and full-paper replication.

## 5. Mastery check

Pass tests, add one original counterexample, submit a hand derivation and reproducible experiment report. Explain time/space complexity, assumptions and production gaps.

## 6. Primary reading

- https://arxiv.org/abs/1506.02438
