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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Monte Carlo tree search estimates action values through repeated selection, expansion, rollout and backup. UCT adds an exploration bonus to empirical reward. Each backup updates the selected path; unvisited children need explicit handling. Stochastic or adversarial environments require appropriate transition and value perspective.

### Predict before revealing the answer

**Question:** Parent N=100, A mean .8,n90, B mean .6,n10. UCT bonus sqrt(2ln100/n), which selected?

<details><summary>Worked answer</summary>

A≈1.12, B≈1.56, so B. Lower empirical mean can be worth exploring. A deterministic terminal tree needs only one perspective; zero-sum adversarial backup must handle whose turn/value is represented.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def mcts(tree,rewards,root,steps,seed):
    import math,random
    from collections import defaultdict
    if type(steps) is not int or steps<1 or not tree.get(root):raise ValueError("invalid budget/root")
    rng=random.Random(seed);n=defaultdict(int);total=defaultdict(float)
    for _ in range(steps):
        path=[root];u=root
        while tree.get(u):
            children=tree[u];unseen=[v for v in children if n[tuple(path+[v])]==0]
            if unseen:
                u=rng.choice(unseen);path.append(u)
                leaf=u;seen=set(path)
                while tree.get(leaf):
                    leaf=rng.choice(tree[leaf])
                    if leaf in seen:raise ValueError("cycle")
                    seen.add(leaf)
                reward=rewards[leaf];break
            u=max(children,key=lambda v:total[tuple(path+[v])]/n[tuple(path+[v])]+math.sqrt(2*math.log(n[tuple(path)])/n[tuple(path+[v])]))
            if u in path:raise ValueError("cycle")
            path.append(u)
        else:reward=rewards[u]
        if not 0<=reward<=1:raise ValueError("invalid reward")
        for i in range(1,len(path)+1):
            key=tuple(path[:i]);n[key]+=1;total[key]+=reward
    return max(tree[root],key=lambda v:(n[(root,v)],total[(root,v)]))
```

</details>

```bash
python scripts/check.py 78-mcts
python scripts/check.py 78-mcts --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Create deceptive finite trees with exact optimal terminal branch. Compare random rollout, greedy and UCT at equal simulated calls over seeds. Sweep exploration constant, report reward, oracle gap and visits. Add stochastic terminal rewards and distinguish planning simulation from actual model reasoning.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
