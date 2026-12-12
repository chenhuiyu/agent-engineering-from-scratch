# Monte Carlo tree search with UCT

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../74-ucb/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

MCTS alternates selection, expansion, simulation and backpropagation. UCT selects an explored child using mean return plus c·sqrt(log(parent visits)/child visits). The finite deterministic single-player tree below backs up leaf rewards; adversarial games need perspective-aware rewards. A fixed simulation budget gives reproducible comparisons.

![Monte Carlo tree search with UCT](../../docs/diagrams/mermaid/78-mcts-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Select UCT child"] -->
    B["Expand new child"] -->
    C["Roll out to leaf"] -->
    D["Backpropagate return"]
```
</details>

## 2. Worked example

A root has terminal children A=.2 and B=.9. After repeated UCT simulations B should receive more visits.

## 3. Hands-on lab

mcts(tree,rewards,root,steps,seed) returns root child with most visits; finite acyclic tree, leaf rewards in [0,1].

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 78-mcts --exercise
python scripts/check.py 78-mcts
```

## 4. Ablation and research assignment

Compare greedy leaf heuristic, random rollouts and UCT at fixed simulations; test deceptive delayed rewards and branching factors.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://arxiv.org/abs/2310.04406
