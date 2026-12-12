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
