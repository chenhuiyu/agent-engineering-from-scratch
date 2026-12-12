# Reverse dependency change-impact analysis

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../89-import-graph/README.md)

**L3 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

If module A imports B, a change to B may affect A and transitive importers. Build reverse edges and compute reachable nodes with BFS/DFS in O(V+E). Cycles in imports are valid graph structures and must not loop forever. The result is a conservative candidate impact set, not a proof of behavior change.

![Reverse dependency change-impact analysis](../../docs/diagrams/mermaid/90-change-impact-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Import graph"] -->
    B["Reverse edges"] -->
    C["Reachability traversal"] -->
    D["Affected modules"]
```
</details>

## 2. Worked example

A→B,B→C and D independent; change C affects {A,B,C}.

## 3. Hands-on lab

impact(dependencies,changed) where dependencies maps module to imports, return all transitively affected modules including changed.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 90-change-impact --exercise
python scripts/check.py 90-change-impact
```

## 4. Ablation and research assignment

Combine static graph and test coverage to select a regression subset; measure missed failures under dynamic imports.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://docs.python.org/3/library/collections.html#collections.deque

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

If A depends on B, a change to B can affect A. Reverse adjacency lets BFS/DFS collect transitive dependents. Strongly connected components group cycles. Static impact is conservative only under modeled dependency completeness; use as test-selection signal, not proof of behavioral safety.

### Predict before revealing the answer

**Question:** A→B,B→C,C→B,D independent. Change C. Impact set?

<details><summary>Worked answer</summary>

{A,B,C}; B/C form SCC. D unaffected under modeled graph. A comment-only change still selects affected nodes, illustrating conservative overapproximation. Missing dynamic edge can cause false negatives.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def impact(dependencies,changed):
    from collections import defaultdict,deque
    reverse=defaultdict(set)
    for module,imports in dependencies.items():
        for target in imports:reverse[target].add(module)
    seen=set(changed);todo=deque(seen)
    while todo:
        for parent in reverse[todo.popleft()]:
            if parent not in seen:seen.add(parent);todo.append(parent)
    return seen
```

</details>

```bash
python scripts/check.py 90-change-impact
python scripts/check.py 90-change-impact --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Implement reverse reachability and SCC condensation, test cycles, multiple changes and missing modules. Compare direct vs transitive vs coverage-assisted tests on seeded regressions, report missed failures and extra tests. Retain full release regression and document unknown dependencies.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
