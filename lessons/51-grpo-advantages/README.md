# GRPO group-relative advantages

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../49-ppo-objective/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematics

For a group of completions of one prompt, a teaching variant uses A_i=(r_i−mean(r))/(population_std(r)+ε). Equal-reward groups contribute zero normalized advantage. Group size and reward variance affect gradient scale and bias; this computes advantages only, not the clipped policy objective, token masking or reference KL of full GRPO.

![GRPO group-relative advantages](../../docs/diagrams/mermaid/51-grpo-advantages-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Sample same prompt"] -->
    B["Group rewards"] -->
    C["Mean and variance"] -->
    D["Relative advantages"]
```
</details>

## 2. Worked example

For [0,2] the normalized values approach [-1,1]. For [3,3] both are zero.

## 3. Hands-on lab

Implement advantages(rewards,eps=1e-8) for a nonempty group of finite rewards.

Read [tests](test_lab.py), implement [exercise.py](exercise.py) independently, then review [solution.py](solution.py).

```bash
python scripts/check.py 51-grpo-advantages --exercise
python scripts/check.py 51-grpo-advantages
```

## 4. Ablation and advanced study

Compare population and sample standard deviation, group size 2/8/32 and all-zero groups; separate prompt-level weighting from token-level weighting.

Freeze seeds, inputs and budgets; define baseline and success metrics before comparison. Record failures and all versions. Distinguish this teaching component from production and full-paper replication.

## 5. Mastery check

Pass tests, add one original counterexample, submit a hand derivation and reproducible experiment report. Explain time/space complexity, assumptions and production gaps.

## 6. Primary reading

- https://arxiv.org/abs/2402.03300

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Group-relative learning samples several responses for the same prompt and compares their rewards. Normalizing by group mean and standard deviation centers advantages, but a group with identical rewards has no relative signal. Group size affects sample cost and informative-group probability. The objective, reference KL, clipping and token weighting are separate components.

### Predict before revealing the answer

**Question:** Rewards [0,0,0,1]. Compute mean, population standard deviation and relative advantages (ignore tiny epsilon).

<details><summary>Worked answer</summary>

μ=.25, σ=sqrt(.1875)=.433; advantages [−.577,−.577,−.577,1.732]. Sum is zero. All-correct and all-wrong groups both have zero relative advantage. For independent success p, zero-signal probability p^G+(1−p)^G.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def advantages(rewards,eps=1e-8):
    import math,statistics
    r=list(rewards)
    if not r or not all(math.isfinite(x) for x in r) or not math.isfinite(eps) or eps<=0:
        raise ValueError("invalid rewards")
    mean=statistics.mean(r)
    std=statistics.pstdev(r)
    return [(x-mean)/(std+eps) for x in r]
```

</details>

```bash
python scripts/check.py 51-grpo-advantages
python scripts/check.py 51-grpo-advantages --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Sweep G and p with fixed total rollouts, report informative groups, gradient variance and cost separately. Population variance divides G, sample variance G−1; changing choice changes scale. Add correlated completions and show independence formula failure. Compare RLOO and group normalization with frozen policy; do not label scalar normalization full GRPO.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
