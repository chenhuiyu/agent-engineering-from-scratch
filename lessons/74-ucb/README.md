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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

A bandit balances exploitation of known high reward and exploration of uncertain actions. UCB adds an exploration bonus to sample mean, typically proportional to sqrt(log(total pulls)/arm pulls). Initialize unvisited arms explicitly. Guarantees depend on bounded stationary independent rewards and the specific UCB variant.

### Predict before revealing the answer

**Question:** Total100, A mean.8,n90; B mean.6,n10. Bonus sqrt(2ln100/n). Which index larger?

<details><summary>Worked answer</summary>

A≈.8+.320=1.120; B≈.6+.960=1.560, select B despite lower mean. Bonus rewards uncertainty. Recompute after observation; nonstationarity may need windows or decay.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def choose(history):
    import math
    if not history or any(not math.isfinite(r) or not 0<=r<=1 for arm in history for r in arm):
        raise ValueError("invalid rewards")
    for i,arm in enumerate(history):
        if not arm:return i
    t=sum(map(len,history))
    return max(range(len(history)),key=lambda i:(sum(history[i])/len(history[i])+math.sqrt(2*math.log(t)/len(history[i])),-i))
```

</details>

```bash
python scripts/check.py 74-ucb
python scripts/check.py 74-ucb --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Simulate Bernoulli arms with known rates, compare random, ε-greedy and UCB at equal pulls over seeds. Report cumulative regret, reward and arm counts; test initial unvisited arms and shifting probabilities. Do not apply stationary regret guarantees to drifting workload without qualification.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
