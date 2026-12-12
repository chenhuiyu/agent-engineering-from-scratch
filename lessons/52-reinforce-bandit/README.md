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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Policy gradient learns from sampled actions by weighting the score gradient ∇logπ(a) with reward or return. The score has mean zero under a normalized policy, so subtracting an action-independent baseline does not change expected gradient. It may reduce variance, but action-dependent baselines can introduce bias.

### Predict before revealing the answer

**Question:** Bernoulli action a∈{0,1}, p=.25, reward=a, logit θ. What is exact expected reward gradient?

<details><summary>Worked answer</summary>

E[r(a−p)]=p(1−p)=.1875. a=1 contributes .25×.75, a=0 reward zero. For constant baseline b, E[b(a−p)]=0. Enumerating two actions gives a reference for sampled estimators.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def train(seed,steps,lr,baseline=0):
    import random,math
    if type(steps) is not int or steps<0 or not math.isfinite(lr) or lr<=0 or not math.isfinite(baseline):
        raise ValueError("invalid training settings")
    rng=random.Random(seed)
    theta=0.
    def sigmoid(x):
        return 1/(1+math.exp(-x)) if x>=0 else math.exp(x)/(1+math.exp(x))
    for _ in range(steps):
        p=sigmoid(theta)
        a=int(rng.random()<p)
        theta+=lr*(a-baseline)*(a-p)
    return sigmoid(theta)
```

</details>

```bash
python scripts/check.py 52-reinforce-bandit
python scripts/check.py 52-reinforce-bandit --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Freeze θ and reward table. Compare no baseline, constant and deliberately action-dependent baseline across seeds; estimate mean, bias, variance vs exact gradient. Then separately train with fixed learning rate and report return curves; training changes the policy and cannot be equated with frozen-policy variance.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
