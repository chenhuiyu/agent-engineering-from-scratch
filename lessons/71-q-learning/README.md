# Tabular Q-learning update

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../70-value-iteration/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

Q-learning updates Q(s,a)←Q(s,a)+α[r+γmax_a'Q(s',a')−Q(s,a)]. It is off-policy: the target uses the greedy action even if behavior explores. At a terminal state omit bootstrap; at a time-limit truncation decide whether continuation value is meaningful. Convergence requires assumptions on visitation, step sizes and stationary dynamics.

![Tabular Q-learning update](../../docs/diagrams/mermaid/71-q-learning-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Observed transition"] -->
    B["Greedy next value"] -->
    C["TD error"] -->
    D["Q update"]
```
</details>

## 2. Worked example

old=2, r=1, next max=4, γ=.5, α=.1 → 2.1; terminal → 1.9.

## 3. Hands-on lab

q_update(old,reward,next_values,done,alpha,gamma) returns the updated scalar; reject empty nonterminal next values.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 71-q-learning --exercise
python scripts/check.py 71-q-learning
```

## 4. Ablation and research assignment

Train on a small grid with ε-greedy exploration; compare Q-learning and SARSA under the same seeds.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://www.andrew.cmu.edu/course/10-703/textbook/BartoSutton.pdf
