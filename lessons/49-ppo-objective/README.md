# PPO clipped surrogate

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../48-gae/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematics

The importance ratio r=exp(logπ_new−logπ_old) changes the weight of a sampled action. PPO maximizes min(rA,clip(r,1−ε,1+ε)A). For positive A it caps incentive to increase probability; for negative A the lower bound caps incentive to decrease it. Clipping is not a guarantee of bounded KL or monotonic improvement.

![PPO clipped surrogate](../../docs/diagrams/mermaid/49-ppo-objective-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Old and new log-probability"] -->
    B["Importance ratio"] -->
    C["Clip with signed advantage"] -->
    D["Surrogate"]
```
</details>

## 2. Worked example

At ratio 1.5, A=2 and ε=.2, surrogate=2.4; at ratio .5, A=-2, surrogate=-1.6.

## 3. Hands-on lab

Implement objective(ratio,advantage,epsilon) returning the scalar objective to maximize; validate inputs.

Read [tests](test_lab.py), implement [exercise.py](exercise.py) independently, then review [solution.py](solution.py).

```bash
python scripts/check.py 49-ppo-objective --exercise
python scripts/check.py 49-ppo-objective
```

## 4. Ablation and advanced study

Plot objective vs ratio for A=±1; explain why value loss, entropy and KL monitoring are separate parts of training.

Freeze seeds, inputs and budgets; define baseline and success metrics before comparison. Record failures and all versions. Distinguish this teaching component from production and full-paper replication.

## 5. Mastery check

Pass tests, add one original counterexample, submit a hand derivation and reproducible experiment report. Explain time/space complexity, assumptions and production gaps.

## 6. Primary reading

- https://arxiv.org/abs/1707.06347
