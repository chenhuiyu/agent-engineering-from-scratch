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
