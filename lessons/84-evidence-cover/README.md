# Budgeted evidence coverage

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../37-grounding/README.md)

**L3 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

Multi-hop answers often require a set of complementary evidence facts. A greedy set-cover heuristic chooses the largest uncovered fact gain per unit cost. This is a heuristic for the budgeted maximum coverage variant, not a guarantee of optimality for arbitrary costs. Verify coverage against explicit required fact IDs rather than fluent citations.

![Budgeted evidence coverage](../../docs/diagrams/mermaid/84-evidence-cover-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Required fact IDs"] -->
    B["Marginal coverage/cost"] -->
    C["Budget check"] -->
    D["Missing evidence"]
```
</details>

## 2. Worked example

Budget 3; A covers {x,y} costs 2, B covers {z} costs 1, C covers {x} costs 2. A and B cover all.

## 3. Hands-on lab

cover(required,candidates,budget), candidates maps ID→(cost,fact_set), returns chosen IDs and uncovered facts.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 84-evidence-cover --exercise
python scripts/check.py 84-evidence-cover
```

## 4. Ablation and research assignment

Compare greedy and exhaustive optimal coverage on small instances; report uncovered constraints and cost gaps.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://en.wikipedia.org/wiki/Maximum_coverage_problem
