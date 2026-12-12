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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Regression selection balances time budget and risk. Historical coverage records executed code, not assertion quality. Greedy changed-code coverage per time may pick cheap shallow tests over important expensive tests. Mandatory safety/release suites override discretionary optimization.

### Predict before revealing the answer

**Question:** Budget3s: smoke1s covers A,B,C but no assertions; focused3s covers A and catches bug. Which is better for bug detection?

<details><summary>Worked answer</summary>

Focused. Coverage greedy would favor smoke but mutation testing exposes its weakness. Select risk-critical tests first and use coverage as a heuristic for remaining budget, not proof of correctness.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def select_tests(changed,tests,budget):
    import math
    if not math.isfinite(budget) or budget<0 or any(not math.isfinite(c) or c<=0 for c,_ in tests.values()):raise ValueError("invalid cost")
    missing=set(changed);pool=dict(tests);chosen=[]
    while missing:
        feasible=[name for name,(c,covered) in pool.items() if c<=budget and missing&covered]
        if not feasible:break
        name=min(feasible,key=lambda t:(-len(missing&pool[t][1])/pool[t][0],t))
        cost,covered=pool.pop(name);budget-=cost;missing-=covered;chosen.append(name)
    return chosen,missing
```

</details>

```bash
python scripts/check.py 93-test-selection
python scripts/check.py 93-test-selection --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Seed mutations in a trusted toy repo; compare full, coverage-greedy and risk-weighted test sets at fixed time. Report mutation kill, false green, runtime and uncovered changed units. Simulate stale coverage; keep mandatory and full release checks.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
