# Leave-one-out reward baselines

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../51-grpo-advantages/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

For K independent samples under one prompt, b_i=Σ_{j≠i}r_j/(K−1); A_i=r_i−b_i. Unlike subtracting the inclusive mean, the baseline excludes the action's own reward, making it action-independent under independent sampling. The sum of advantages is zero; correlated completions violate the independence assumption.

![Leave-one-out reward baselines](../../docs/diagrams/mermaid/72-rloo-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Independent completions"] -->
    B["Exclude own reward"] -->
    C["Leave-one-out mean"] -->
    D["Centered advantages"]
```
</details>

## 2. Worked example

Rewards [0,1,2] give [-1.5,0,1.5]. K=1 is undefined.

## 3. Hands-on lab

rloo(rewards) returns advantages for at least two finite values.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 72-rloo --exercise
python scripts/check.py 72-rloo
```

## 4. Ablation and research assignment

Estimate gradient variance for independent and deliberately correlated samples; compare inclusive mean and leave-one-out scaling.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://arxiv.org/abs/2402.14740

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Leave-one-out baseline uses other samples from the same group to estimate expected reward, not the selected sample itself. For iid samples the baseline is action-independent conditional on prompt. Centered numerator equals G/(G−1) times group-mean-centered reward. Correlation can invalidate independence assumptions.

### Predict before revealing the answer

**Question:** Rewards [0,0,1]. Compute RLOO advantages and ordinary centered rewards.

<details><summary>Worked answer</summary>

RLOO: [−.5,−.5,1]; centered [−1/3,−1/3,2/3]. Ratio G/(G−1)=1.5. G=1 has no other samples; reject or use a separate declared baseline.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def rloo(rewards):
    import math
    r=list(rewards)
    if len(r)<2 or not all(math.isfinite(x) for x in r):raise ValueError("need finite group")
    total=math.fsum(r)
    return [x-(total-x)/(len(r)-1) for x in r]
```

</details>

```bash
python scripts/check.py 72-rloo
python scripts/check.py 72-rloo --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Freeze a Bernoulli policy and enumerate exact expected gradient. Compare REINFORCE, group mean and LOO at equal rollouts over many seeds; report bias and variance, including correlated-group failure. Then separately train policies and compare returns; do not conflate normalization with full algorithms.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
