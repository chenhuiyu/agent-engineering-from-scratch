# Paired binary testing: exact McNemar

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../33-paired-evals/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

For two systems on identical tasks, McNemar uses discordant counts b=old success/new failure and c=old failure/new success. Under equal marginal success and independent task pairs, the number of wins among b+c discordant pairs follows Binomial(n,.5). A two-sided exact p-value is twice the smaller tail, capped at 1. It does not measure effect size or handle correlated task clusters.

![Paired binary testing: exact McNemar](../../docs/diagrams/mermaid/86-mcnemar-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Same task outcomes"] -->
    B["Discordant pairs"] -->
    C["Binomial exact tail"] -->
    D["p-value"]
```
</details>

## 2. Worked example

b=0,c=4 gives two-sided p=.125; no discordance p=1.

## 3. Hands-on lab

mcnemar(old,new) for equal nonempty bool lists returns b,c,p. Teaching exact integer calculation for up to 10000 discordances.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 86-mcnemar --exercise
python scripts/check.py 86-mcnemar
```

## 4. Ablation and research assignment

Compare paired and unpaired significance tests on identical marginal success rates but different discordance; report paired delta and intervals.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://www.statsmodels.org/stable/generated/statsmodels.stats.contingency_tables.mcnemar.html
