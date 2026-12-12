# PPO clipped surrogate

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../48-gae/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematics

The importance ratio r=exp(logπ_new−logπ_old) changes the weight of a sampled action. PPO maximizes min(rA,clip(r,1−ε,1+ε)A). For positive A it caps incentive to increase probability; for negative A the lower bound caps incentive to decrease it. Clipping is not a guarantee of bounded KL or monotonic improvement.

![PPO clipped surrogate](../../docs/diagrams/mermaid/49-ppo-objective-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Old and new log-probability"] -->
    B["Importance ratio"] -->
    C["Clip with signed advantage"] -->
    D["Surrogate"]
```
</details>

## 2. Worked example

At ratio 1.5, A=2 and ε=.2, surrogate=2.4; at ratio .5, A=-2, surrogate=-1.6.

## 3. Hands-on lab

Implement objective(ratio,advantage,epsilon) returning the scalar objective to maximize; validate inputs.

Read [tests](test_lab.py), implement [exercise.py](exercise.py) independently, then review [solution.py](solution.py).

```bash
python scripts/check.py 49-ppo-objective --exercise
python scripts/check.py 49-ppo-objective
```

## 4. Ablation and advanced study

Plot objective vs ratio for A=±1; explain why value loss, entropy and KL monitoring are separate parts of training.

Freeze seeds, inputs and budgets; define baseline and success metrics before comparison. Record failures and all versions. Distinguish this teaching component from production and full-paper replication.

## 5. Mastery check

Pass tests, add one original counterexample, submit a hand derivation and reproducible experiment report. Explain time/space complexity, assumptions and production gaps.

## 6. Primary reading

- https://arxiv.org/abs/1707.06347

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

PPO's clipped surrogate compares new and old probabilities on sampled actions via r=exp(logp_new−logp_old). Advantage sign determines which direction of change is desirable. The minimum of unclipped and clipped products removes incentive beyond one boundary; it is not a hard KL or parameter constraint.

### Predict before revealing the answer

**Question:** ε=.2, r=1.5. Compute objective for A=2 and A=−2. Then for r=.5,A=−2.

<details><summary>Worked answer</summary>

Positive min(3,2.4)=2.4; negative min(−3,−2.4)=−3; r=.5 negative min(−1,−1.6)=−1.6. Multiply by negative A reverses inequality. An optimizer minimizing loss must negate the maximized surrogate.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def objective(ratio,advantage,epsilon):
    import math
    if not all(math.isfinite(x) for x in (ratio,advantage,epsilon)) or ratio<0 or not 0<=epsilon<1:
        raise ValueError("invalid surrogate inputs")
    clipped=max(1-epsilon,min(1+epsilon,ratio))
    return min(ratio*advantage,clipped*advantage)
```

</details>

```bash
python scripts/check.py 49-ppo-objective
python scripts/check.py 49-ppo-objective --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Plot signed objectives and finite-difference slopes away from kinks for ε=.1/.2/.4. Freeze old log-probabilities and mask invalid tokens. In a toy policy update record KL, return and clip fraction across epochs; value loss, entropy and rollout are separate. Component correctness is not full PPO training reproduction.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
