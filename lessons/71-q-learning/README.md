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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Q-learning updates an action value using observed reward and best next action estimate: Q←Q+α[r+γ max Qnext−Q]. It is off-policy because target is greedy while behavior may explore. Tabular convergence requires conditions on visits, learning rates and stationary finite environment; function approximation changes guarantees.

### Predict before revealing the answer

**Question:** Q(s,a)=2, reward1, maxQnext=4, γ=.9, α=.5. New Q? If terminal?

<details><summary>Worked answer</summary>

Target=1+3.6=4.6, update=2+.5×2.6=3.3. Terminal target=1, Q=1.5. Bootstrapping across terminal leaks rewards from another episode. Exploration affects data coverage.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def q_update(old,reward,next_values,done,alpha,gamma):
    import math
    if not 0<alpha<=1 or not 0<=gamma<=1 or not all(math.isfinite(x) for x in (old,reward)):
        raise ValueError("invalid settings")
    if not done and (not next_values or not all(math.isfinite(x) for x in next_values)):
        raise ValueError("missing next values")
    target=reward if done else reward+gamma*max(next_values)
    return old+alpha*(target-old)
```

</details>

```bash
python scripts/check.py 71-q-learning
python scripts/check.py 71-q-learning --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Use small gridworld with value-iteration oracle. Sweep learning rate, ε-greedy and seeds; record visits, return and Q error, terminal masking and stochastic rewards. Separate exploration policy from greedy evaluation, compare fixed vs decaying schedules, and avoid claiming general neural RL convergence.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
