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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Evidence coverage selects documents to support required atomic facts under budget. A candidate may cover several facts, and overlap reduces marginal gain. Greedy gain per cost is not generally optimal for variable costs. A missing mandatory fact needs more retrieval or abstention.

### Predict before revealing the answer

**Question:** Budget4. X costs3 covers5 facts, Y/Z each cost2 cover3 disjoint facts. Greedy ratio picks which? Optimal?

<details><summary>Worked answer</summary>

X ratio5/3>1.5, leaves1 so covers5. Y+Z covers6 within4, better. Coverage must be validated by source spans; document title alone is not evidence. Required facts can be hard constraints.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def cover(required,candidates,budget):
    if type(budget) is not int or budget<0 or any(type(cost) is not int or cost<=0 for cost,_ in candidates.values()):
        raise ValueError("invalid budget")
    left=set(required);remaining=dict(candidates);out=[]
    while left:
        feasible=[d for d,(c,f) in remaining.items() if c<=budget and left&f]
        if not feasible:break
        best=min(feasible,key=lambda d:(-len(left&remaining[d][1])/remaining[d][0],d))
        cost,facts=remaining.pop(best);budget-=cost;left-=facts;out.append(best)
    return out,left
```

</details>

```bash
python scripts/check.py 84-evidence-cover
python scripts/check.py 84-evidence-cover --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Enumerate subsets on small labeled fact sets, compare largest gain, gain/cost and exact oracle. Add overlapping and multi-hop evidence, mandatory dependencies and unauthorized docs; report coverage/cost gap, unsupported claims and abstention. Use actual serialized token cost if available.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
