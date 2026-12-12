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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

A* searches a graph using priority f=g+h: known path cost plus estimated remaining cost. With nonnegative edges, admissible heuristic never overestimates; inconsistent heuristic may require reopening improved states. Consistency supports simpler closed-set handling. Stale heap entries must be ignored.

### Predict before revealing the answer

**Question:** S→A=4,S→B=1,B→A=1,A→G=1. Optimal path? If h(B)=100 and h(A)=0?

<details><summary>Worked answer</summary>

S-B-A-G cost3. An overestimate can pop G via A cost5 first, losing optimality. With h=0, A* becomes Dijkstra. Goal-on-pop optimality relies on appropriate assumptions and reopening when needed.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def astar(graph,start,goal,heuristic):
    import heapq,itertools,math
    if any(w<0 or not math.isfinite(w) for edges in graph.values() for _,w in edges):raise ValueError("invalid edge")
    if heuristic.get(goal,0)!=0 or any(not math.isfinite(h) for h in heuristic.values()):raise ValueError("invalid heuristic")
    seq=itertools.count();best={start:0};heap=[(heuristic.get(start,0),next(seq),0,(start,))]
    while heap:
        _,_,g,path=heapq.heappop(heap);u=path[-1]
        if g!=best[u]:continue
        if u==goal:return g,path
        for v,w in graph.get(u,()):
            n=g+w
            if n<best.get(v,math.inf):
                best[v]=n;heapq.heappush(heap,(n+heuristic.get(v,0),next(seq),n,path+(v,)))
    return None
```

</details>

```bash
python scripts/check.py 77-a-star
python scripts/check.py 77-a-star --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Use weighted grids with exact Dijkstra oracle; compare zero, admissible Manhattan and overestimate. Report expansions, heap peak and optimality gap; test unreachable, stale entries and improved path reopening. Reject negative edges for this implementation.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
