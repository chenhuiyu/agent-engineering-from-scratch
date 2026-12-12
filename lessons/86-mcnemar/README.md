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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

For paired binary outcomes, only discordant pairs distinguish marginal success rates. Under null equal marginal success and independent pairs, conditional number of new-only successes among discordances is Binomial(n,.5). McNemar exact test uses both tails; statistical significance and practical importance differ.

### Predict before revealing the answer

**Question:** N100, old-only2, new-only8. Delta and exact two-sided p-value?

<details><summary>Worked answer</summary>

Delta=(8−2)/100=.06. Discordances10, p=2*(1+10+45)/1024≈.1094. No discordance gives p=1, not equivalence. Clustered pairs need group-aware inference.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def mcnemar(old,new):
    import math
    if not old or len(old)!=len(new) or any(type(x) is not bool for x in [*old,*new]):raise ValueError("invalid paired outcomes")
    b=sum(x and not y for x,y in zip(old,new));c=sum(y and not x for x,y in zip(old,new));n=b+c
    if n>10000:raise ValueError("teaching limit")
    if not n:return b,c,1.
    tail=sum(math.comb(n,i) for i in range(min(b,c)+1))
    return b,c,min(1.,(2*tail)/(2**n))
```

</details>

```bash
python scripts/check.py 86-mcnemar
python scripts/check.py 86-mcnemar --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Enumerate exact binomial tails for small tables and compare implementation; simulate matched pairs with same marginal delta but different discordance, report effect and interval. Add clustered users and contrast naive vs cluster-aware uncertainty. Predefine minimum useful effect.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
