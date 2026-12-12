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
