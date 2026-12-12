# MDP value iteration and Bellman optimality

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../47-discounted-returns/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

For a finite discounted MDP, V(s)=max_a ΣP(s'|s,a)[r+γV(s')]. With γ<1 the Bellman operator is a contraction under sup norm; synchronous iteration converges. A terminal state with no actions has value zero. Model-based planning assumes transition probabilities are known, unlike policy-gradient learning from sampled trajectories.

![MDP value iteration and Bellman optimality](../../docs/diagrams/mermaid/70-value-iteration-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Transition model"] -->
    B["Expected action values"] -->
    C["Bellman max"] -->
    D["Repeated update"]
```
</details>

## 2. Worked example

A state with self-loop reward 1 and γ=.5 has V=2; a terminal with no actions has 0.

## 3. Hands-on lab

value_iteration(mdp,gamma,steps) where mdp maps state→action→[(prob,next,reward)]; synchronous updates from zero.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 70-value-iteration --exercise
python scripts/check.py 70-value-iteration
```

## 4. Ablation and research assignment

Compute policy extraction, residual-based stopping and empirical convergence for γ=.5,.9,.99; compare with model-free updates.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://www.andrew.cmu.edu/course/10-703/textbook/BartoSutton.pdf
