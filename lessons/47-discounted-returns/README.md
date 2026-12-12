# Discounted returns and terminal masks

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../18-sampling/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematics

In an episodic MDP, G_t=r_t+γ(1-d_t)G_{t+1}. A true terminal resets the future return; a time-limit truncation may bootstrap from a value estimate. Backward recursion costs O(T), unlike independently summing each suffix.

![Discounted returns and terminal masks](../../docs/diagrams/mermaid/47-discounted-returns-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Reward sequence"] -->
    B["Terminal mask"] -->
    C["Backward return"] -->
    D["Target"]
```
</details>

## 2. Worked example

For rewards [1,2,3], done=[False,True,False], γ=.5 and bootstrap=4, returns are [2,2,5].

## 3. Hands-on lab

Implement returns(rewards,done,gamma,bootstrap=0); reject inconsistent lengths and invalid gamma.

Read [tests](test_lab.py), implement [exercise.py](exercise.py) independently, then review [solution.py](solution.py).

```bash
python scripts/check.py 47-discounted-returns --exercise
python scripts/check.py 47-discounted-returns
```

## 4. Ablation and advanced study

Compare Monte Carlo returns with bootstrapped targets on a truncated chain; track bias when the value estimate is wrong.

Freeze seeds, inputs and budgets; define baseline and success metrics before comparison. Record failures and all versions. Distinguish this teaching component from production and full-paper replication.

## 5. Mastery check

Pass tests, add one original counterexample, submit a hand derivation and reproducible experiment report. Explain time/space complexity, assumptions and production gaps.

## 6. Primary reading

- https://www.andrew.cmu.edu/course/10-703/textbook/BartoSutton.pdf

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

A return sums future rewards with discount γ, prioritizing nearer rewards and bounding infinite series when rewards are bounded and γ<1. G_t=r_t+γG_{t+1}. Terminal state has no future reward unless a bootstrap value is explicitly used for a truncated trajectory. Reward and return differ.

### Predict before revealing the answer

**Question:** Rewards [1,0,2], γ=.5. Compute returns for each position.

<details><summary>Worked answer</summary>

Backwards: G2=2,G1=0+.5*2=1,G0=1+.5*1=1.5. A terminal flag resets future continuation; truncation is not always terminal. Reverse scan is O(T) vs naive all suffix sums O(T²).

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def returns(rewards, done, gamma, bootstrap=0):
    if len(rewards)!=len(done) or not 0<=gamma<=1:
        raise ValueError("invalid trajectory")
    out=[]
    g=bootstrap
    for r,d in zip(reversed(rewards),reversed(done)):
        g=r+gamma*(not d)*g
        out.append(g)
    return out[::-1]
```

</details>

```bash
python scripts/check.py 47-discounted-returns
python scripts/check.py 47-discounted-returns --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Compare reverse recurrence to direct summation on random finite sequences and γ=0,1 boundaries. Add done masks and bootstrap value for truncation; verify no reward from next episode crosses boundary. Sweep γ, report effective horizon and numerical error, not policy improvement without training.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
