# A* graph search and admissible heuristics

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../53-beam-search/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

A* prioritizes f=g+h, where g is path cost and h estimates remaining cost. With nonnegative edges and admissible heuristic satisfying h(goal)=0, graph search that reopens improved states returns an optimal path. Overestimating h may sacrifice optimality. The heap holds stale entries that must be ignored.

![A* graph search and admissible heuristics](../../docs/diagrams/mermaid/77-a-star-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Open heap"] -->
    B["Best g score"] -->
    C["Expand/reopen"] -->
    D["Goal path"]
```
</details>

## 2. Worked example

S→A costs 4, S→B costs 1, B→A costs 1, A→G costs 1: optimal path S,B,A,G costs 3.

## 3. Hands-on lab

astar(graph,start,goal,heuristic) returns (cost,path) or None, graph contains nonnegative weighted edges; heuristic is a mapping defaulting to zero.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 77-a-star --exercise
python scripts/check.py 77-a-star
```

## 4. Ablation and research assignment

Compare zero heuristic (Dijkstra), admissible heuristic and an overestimate; count node expansions and optimality gap.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://en.wikipedia.org/wiki/A*_search_algorithm
