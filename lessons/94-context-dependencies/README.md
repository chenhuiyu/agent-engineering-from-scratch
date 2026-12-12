# Dependency-aware context packing

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../08-context-engineering/README.md)

**L3 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

Context snippets can depend on definitions or evidence. Selecting a high-value snippet without its dependencies creates dangling references. Treat each candidate as a closure of transitive prerequisites and charge only newly added tokens. Greedy value per marginal cost is a heuristic, not exact knapsack; dependencies must be authorized before selection.

![Dependency-aware context packing](../../docs/diagrams/mermaid/94-context-dependencies-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Candidate snippets"] -->
    B["Transitive closure"] -->
    C["Marginal token cost"] -->
    D["Closed context"]
```
</details>

## 2. Worked example

A costs 4 depends on B cost 3; budget 6 cannot include A; B may still fit independently.

## 3. Hands-on lab

pack(items,deps,budget) items ID→(cost,utility), choose dependency-closed set under integer budget by greedy positive marginal utility/cost; reject unknown deps.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 94-context-dependencies --exercise
python scripts/check.py 94-context-dependencies
```

## 4. Ablation and research assignment

Compare relevance-only packing against closure-aware packing; evaluate missing-definition rate and task success under equal tokens.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://docs.python.org/3/library/graphlib.html

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Some context items require other items to be useful: a function snippet needs definitions, a claim needs supporting source. Feasible selected sets are closed under prerequisite edges. Shared prerequisites cost once, making marginal cost dependent on existing selection. Authorization applies to every node in closure.

### Predict before revealing the answer

**Question:** A and B each cost4,value8, both need C cost3,value0. Cost of A alone and A+B? Budget8 vs11?

<details><summary>Worked answer</summary>

A closure cost7; both cost11, not14. Budget8 fits one,11 fits both. If C unauthorized both invalid. Greedy independent value/cost ignores shared dependencies; exact small oracle enumerates feasible closed subsets.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def pack(items,deps,budget):
    import math
    if type(budget) is not int or budget<0 or set(deps)-set(items) or any(p not in items for ps in deps.values() for p in ps) or any(type(c) is not int or c<=0 or not math.isfinite(v) or v<0 for c,v in items.values()):
        raise ValueError("invalid items")
    def closure(x):
        seen={x};stack=[x]
        while stack:
            for p in deps.get(stack.pop(),()):
                if p not in seen:seen.add(p);stack.append(p)
        return seen
    selected=set()
    while True:
        choices=[]
        for x in set(items)-selected:
            added=closure(x)-selected;c=sum(items[i][0] for i in added);v=sum(items[i][1] for i in added)
            if c<=budget and v>0:choices.append((-v/c,x,c,added))
        if not choices:break
        _,_,cost,added=min(choices,key=lambda x:(x[0],x[1]));selected|=added;budget-=cost
    return selected
```

</details>

```bash
python scripts/check.py 94-context-dependencies
python scripts/check.py 94-context-dependencies --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Implement transitive closure with visited set and missing-prerequisite rejection; compare greedy marginal closure gain/cost to exhaustive small oracle. Include cycles, mandatory items, shared dependencies and unauthorized nodes. Report utility gap and missing-definition/evidence errors.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
