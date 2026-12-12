# Generalized advantage estimation

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../47-discounted-returns/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematics

The TD residual is δ_t=r_t+γ(1-d_t)V_{t+1}-V_t. GAE recursively sums residuals with factor γλ and terminal masks. λ=0 gives the one-step residual; λ=1 telescopes to a bootstrapped return minus V. At a time-limit boundary, distinguish bootstrap masking from cross-episode trace masking in real collectors.

![Generalized advantage estimation](../../docs/diagrams/mermaid/48-gae-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Rewards and values"] -->
    B["TD residual"] -->
    C["Backward γλ scan"] -->
    D["Advantages"]
```
</details>

## 2. Worked example

Rewards [1,2], values [.5,1,9], done [False,True], γ=.9 give δ=[1.4,1]. λ=.5 gives [1.85,1].

## 3. Hands-on lab

Implement gae(rewards,values,done,gamma,lam) with T+1 values and terminal resets.

Read [tests](test_lab.py), implement [exercise.py](exercise.py) independently, then review [solution.py](solution.py).

```bash
python scripts/check.py 48-gae --exercise
python scripts/check.py 48-gae
```

## 4. Ablation and advanced study

Sweep λ on a seeded noisy value estimator; measure variance and error against exact returns.

Freeze seeds, inputs and budgets; define baseline and success metrics before comparison. Record failures and all versions. Distinguish this teaching component from production and full-paper replication.

## 5. Mastery check

Pass tests, add one original counterexample, submit a hand derivation and reproducible experiment report. Explain time/space complexity, assumptions and production gaps.

## 6. Primary reading

- https://arxiv.org/abs/1506.02438

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Generalized advantage estimation combines TD residuals δ_t=r_t+γV_{t+1}−V_t with decaying weights (γλ)^k. λ interpolates between short-horizon TD and longer returns; imperfect value estimates create bias and variance trade-offs. Terminal masking prevents mixing episodes.

### Predict before revealing the answer

**Question:** δ=[1,2,3], γ=.9, λ=.5, terminal after last. Compute A0.

<details><summary>Worked answer</summary>

γλ=.45. A2=3,A1=2+.45*3=3.35,A0=1+.45*3.35=2.5075. λ=0 gives δ; with proper terminal value λ=1 telescopes to discounted return minus V. Truncation needs separate bootstrap convention.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def gae(rewards,values,done,gamma,lam):
    if len(values)!=len(rewards)+1 or len(done)!=len(rewards) or not (0<=gamma<=1 and 0<=lam<=1):
        raise ValueError("invalid trajectory")
    out=[0.0]*len(rewards)
    a=0
    for t in reversed(range(len(rewards))):
        m=not done[t]
        delta=rewards[t]+gamma*m*values[t+1]-values[t]
        a=delta+gamma*lam*m*a
        out[t]=a
    return out
```

</details>

```bash
python scripts/check.py 48-gae
python scripts/check.py 48-gae --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Compare reverse scan to explicit weighted sum; test terminals, truncation, γ/λ extremes. Simulate known-value and biased-value environments, estimate advantage bias/variance across seeds. Freeze reward/value assumptions and distinguish numerical validation from training returns.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
