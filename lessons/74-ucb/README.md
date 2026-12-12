# Upper confidence bound for exploration

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../52-reinforce-bandit/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

UCB1 chooses an action maximizing empirical mean plus sqrt(2 log(t)/n_i) for bounded rewards in [0,1]. An unvisited action is tried first. The bonus decreases with its own sample count, increasing exploration of uncertain actions. It is not a universal confidence interval for nonstationary or correlated rewards.

![Upper confidence bound for exploration](../../docs/diagrams/mermaid/74-ucb-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Reward histories"] -->
    B["Unvisited check"] -->
    C["Exploration bonus"] -->
    D["Choose arm"]
```
</details>

## 2. Worked example

With observations [[1],[]], choose action 1; after all visited, compare means plus bonuses.

## 3. Hands-on lab

choose(history) returns index, using smallest index on ties; validate bounded finite rewards.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 74-ucb --exercise
python scripts/check.py 74-ucb
```

## 4. Ablation and research assignment

Simulate stationary and drifting bandits; compare UCB with ε-greedy using regret, not just final reward.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://www.andrew.cmu.edu/course/10-703/textbook/BartoSutton.pdf
