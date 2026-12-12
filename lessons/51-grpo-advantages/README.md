# GRPO group-relative advantages

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../49-ppo-objective/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematics

For a group of completions of one prompt, a teaching variant uses A_i=(r_i−mean(r))/(population_std(r)+ε). Equal-reward groups contribute zero normalized advantage. Group size and reward variance affect gradient scale and bias; this computes advantages only, not the clipped policy objective, token masking or reference KL of full GRPO.

![GRPO group-relative advantages](../../docs/diagrams/mermaid/51-grpo-advantages-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Sample same prompt"] -->
    B["Group rewards"] -->
    C["Mean and variance"] -->
    D["Relative advantages"]
```
</details>

## 2. Worked example

For [0,2] the normalized values approach [-1,1]. For [3,3] both are zero.

## 3. Hands-on lab

Implement advantages(rewards,eps=1e-8) for a nonempty group of finite rewards.

Read [tests](test_lab.py), implement [exercise.py](exercise.py) independently, then review [solution.py](solution.py).

```bash
python scripts/check.py 51-grpo-advantages --exercise
python scripts/check.py 51-grpo-advantages
```

## 4. Ablation and advanced study

Compare population and sample standard deviation, group size 2/8/32 and all-zero groups; separate prompt-level weighting from token-level weighting.

Freeze seeds, inputs and budgets; define baseline and success metrics before comparison. Record failures and all versions. Distinguish this teaching component from production and full-paper replication.

## 5. Mastery check

Pass tests, add one original counterexample, submit a hand derivation and reproducible experiment report. Explain time/space complexity, assumptions and production gaps.

## 6. Primary reading

- https://arxiv.org/abs/2402.03300
