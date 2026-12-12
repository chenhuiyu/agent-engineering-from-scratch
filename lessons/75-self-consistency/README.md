# Self-consistency and answer aggregation

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../18-sampling/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

Self-consistency samples several candidate reasoning paths and aggregates normalized final answers. Majority voting reduces some independent errors, but correlated failure can dominate; answer normalization must be fixed before evaluation. An abstention should not be silently dropped when reporting total coverage.

![Self-consistency and answer aggregation](../../docs/diagrams/mermaid/75-self-consistency-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Sample answers"] -->
    B["Normalize"] -->
    C["Count votes"] -->
    D["Report coverage"]
```
</details>

## 2. Worked example

Answers ['2',' 2 ','3',None] give winner '2', support 2/4, one abstention.

## 3. Hands-on lab

vote(answers) strips and casefolds nonempty strings; returns winner or None, support over all samples, and abstention count. Ties lexicographic.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 75-self-consistency --exercise
python scripts/check.py 75-self-consistency
```

## 4. Ablation and research assignment

Compare independent and shared-error sampling at fixed candidate count, including abstention and output-token cost.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://arxiv.org/abs/2203.11171
