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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Value iteration computes optimal discounted state values with Bellman max updates. V(s)=max_a ΣP(s'|s,a)[r+γV(s')]. With γ<1 and bounded rewards the Bellman operator is a contraction in sup norm; synchronous updates converge to unique fixed point. The model must know transitions/rewards.

### Predict before revealing the answer

**Question:** One state, stay reward1 forever, γ=.9. Value? First three updates from0?

<details><summary>Worked answer</summary>

V=1+.9V=10; updates1,1.9,2.71. With two actions compare full immediate+future value, not immediate reward alone. γ=1 continuing positive reward has no finite value.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def value_iteration(mdp,gamma,steps):
    import math
    if not 0<=gamma<1 or type(steps) is not int or steps<0:raise ValueError("invalid settings")
    for actions in mdp.values():
        for transitions in actions.values():
            if not transitions or not math.isclose(sum(p for p,_,_ in transitions),1,abs_tol=1e-9) or any(not math.isfinite(p) or p<0 or s not in mdp or not math.isfinite(r) for p,s,r in transitions):
                raise ValueError("invalid transition")
    values={s:0. for s in mdp}
    for _ in range(steps):
        values={s:max((sum(p*(r+gamma*values[t]) for p,t,r in tr) for tr in actions.values()),default=0.) for s,actions in mdp.items()}
    return values
```

</details>

```bash
python scripts/check.py 70-value-iteration
python scripts/check.py 70-value-iteration --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Build finite MDP with known analytic optimum; compare synchronous and asynchronous updates, residual and iterations for γ sweep. Validate transition probabilities, terminal and unreachable states; extract greedy policy from final V. Report convergence error vs oracle, not model training reward.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
