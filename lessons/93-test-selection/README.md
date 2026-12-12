# Regression test selection from coverage

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../90-change-impact/README.md)

**L4 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

Given changed units and historical coverage sets, choose tests that cover changed units under a cost budget. Greedy maximum marginal coverage per second is a practical approximation. Coverage is neither assertion strength nor guarantee of no regression; a full suite still belongs in release gates. Uncovered units are explicit risk.

![Regression test selection from coverage](../../docs/diagrams/mermaid/93-test-selection-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Changed units"] -->
    B["Historical coverage"] -->
    C["Budgeted selection"] -->
    D["Uncovered risk"]
```
</details>

## 2. Worked example

t1 covers a,b costs 2; t2 covers c costs 1; budget 3 covers a,b,c.

## 3. Hands-on lab

select_tests(changed,tests,budget) maps test ID→(cost,covered set); returns selected and missing units with deterministic ties.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 93-test-selection --exercise
python scripts/check.py 93-test-selection
```

## 4. Ablation and research assignment

Inject seeded code faults, compare selected and full test detection rates, and document stale coverage risks.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://coverage.readthedocs.io/
