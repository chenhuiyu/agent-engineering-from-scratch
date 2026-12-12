# REINFORCE on a verifiable bandit

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../47-discounted-returns/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematics

For a Bernoulli policy p=sigmoid(θ), ∂logπ(a)/∂θ=a−p. An unbiased single-sample gradient for expected reward is (R−b)(a−p) if b is action-independent. This one-step environment isolates the estimator from long-horizon credit assignment. Use a seeded simulator and do not infer LLM training performance from it.

![REINFORCE on a verifiable bandit](../../docs/diagrams/mermaid/52-reinforce-bandit-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Bernoulli policy"] -->
    B["Sample action"] -->
    C["Verifiable reward"] -->
    D["Score gradient"]
```
</details>

## 2. Worked example

Reward is 1 for action 1, else 0. Exact gradient is p(1−p); repeated updates should increase p.

## 3. Hands-on lab

Implement train(seed,steps,lr,baseline) returning final probability from θ=0; use a local RNG and stable sigmoid.

Read [tests](test_lab.py), implement [exercise.py](exercise.py) independently, then review [solution.py](solution.py).

```bash
python scripts/check.py 52-reinforce-bandit --exercise
python scripts/check.py 52-reinforce-bandit
```

## 4. Ablation and advanced study

Run 30 seeds with baseline 0 and .5; compare mean final reward, standard deviation and learning curves, not only the best seed.

Freeze seeds, inputs and budgets; define baseline and success metrics before comparison. Record failures and all versions. Distinguish this teaching component from production and full-paper replication.

## 5. Mastery check

Pass tests, add one original counterexample, submit a hand derivation and reproducible experiment report. Explain time/space complexity, assumptions and production gaps.

## 6. Primary reading

- https://arxiv.org/abs/2402.14740
