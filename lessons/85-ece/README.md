# Expected calibration error and reliability bins

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../45-calibration-abstention/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

Equal-width ECE partitions confidence p into bins and computes Σ(n_b/N)|mean(p_b)−accuracy_b|. The binning estimator depends on bin count and sample size; different adaptive bins can give different ECE. p=1 belongs to the last bin. ECE is complementary to proper scoring rules like Brier, not a replacement.

![Expected calibration error and reliability bins](../../docs/diagrams/mermaid/85-ece-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Confidence values"] -->
    B["Fixed bins"] -->
    C["Confidence vs accuracy"] -->
    D["Weighted gaps"]
```
</details>

## 2. Worked example

Rows (.9,true),(.1,false), 2 bins: both absolute gaps .1, ECE .1.

## 3. Hands-on lab

ece(rows,bins) returns scalar ECE and nonempty bin summaries (count,confidence,accuracy).

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 85-ece --exercise
python scripts/check.py 85-ece
```

## 4. Ablation and research assignment

Plot reliability diagrams with multiple bin counts and group slices; compare ECE and Brier with bootstrap uncertainty.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://arxiv.org/abs/1706.04599

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Expected calibration error bins predicted confidence and computes weighted absolute difference between mean confidence and accuracy. Binning choice changes estimate; coarse bins can cancel opposing errors. Finite-sample absolute deviations can be positive even under calibration. Brier and NLL provide complementary proper scores.

### Predict before revealing the answer

**Question:** p=[.4,.4,.6,.6], y=[1,1,0,0]. ECE with one bin vs two bins splitting .5?

<details><summary>Worked answer</summary>

One bin mean confidence=.5, accuracy=.5 →0. Two bins each absolute gap=.6, ECE=.6. A single coarse bin hides systematic under/overconfidence. ECE depends on sample size and binning.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def ece(rows,bins):
    import math
    rows=list(rows)
    if type(bins) is not int or bins<1 or not rows:raise ValueError("invalid input")
    groups=[[] for _ in range(bins)]
    for p,y in rows:
        if type(y) is not bool or not math.isfinite(p) or not 0<=p<=1:raise ValueError("invalid sample")
        groups[min(int(p*bins),bins-1)].append((p,y))
    summary=[(len(g),sum(p for p,_ in g)/len(g),sum(y for _,y in g)/len(g)) for g in groups if g]
    return sum(n*abs(p-a) for n,p,a in summary)/len(rows),summary
```

</details>

```bash
python scripts/check.py 85-ece
python scripts/check.py 85-ece --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Simulate calibrated Bernoulli labels and biased confidence, compare equal-width/equal-mass 5/10/20 bins with reliability curves, bootstrap intervals, Brier and NLL. Fit calibration on dev only and stratify by task. Handle empty bins and confidence endpoints.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
