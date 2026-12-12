# Critical-path planning under dependencies

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../07-workflows-planning/README.md)

**L4 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

A DAG's earliest completion time for node v is duration(v)+max completion of its predecessors. The maximum over nodes is a lower bound on makespan with unlimited workers; finite workers and resource contention increase latency. Topological processing detects cycles instead of recursively waiting forever.

![Critical-path planning under dependencies](../../docs/diagrams/mermaid/79-critical-path-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Dependency DAG"] -->
    B["Topological order"] -->
    C["Earliest finish"] -->
    D["Makespan bound"]
```
</details>

## 2. Worked example

A=2,B=4 depend on none; C=3 after A,B. Earliest completion C=7.

## 3. Hands-on lab

critical_path(durations,deps) returns earliest finish map; validate missing nodes, negative durations and cycles.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 79-critical-path --exercise
python scripts/check.py 79-critical-path
```

## 4. Ablation and research assignment

Add a worker limit and compare list scheduling against the critical-path lower bound; explain queueing overhead.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://docs.python.org/3/library/graphlib.html

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

A DAG task's earliest finish is duration plus maximum predecessor finish. The longest such dependency path is a lower bound on makespan with unlimited resources; finite workers add the work/W lower bound. Scheduling choices and affinities can prevent attaining either bound. Slack is relative to an assumed deadline.

### Predict before revealing the answer

**Question:** A=4,B=3,C=2 independent; D=5 after A,B. Critical path and total work? Two-worker bound?

<details><summary>Worked answer</summary>

CP=max(4,3)+5=9, work14, two-worker bound max(9,7)=9. This particular graph can attain9 by starting A/B, then C while D runs. A different order may delay D.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def critical_path(durations,deps):
    from graphlib import TopologicalSorter,CycleError
    import math
    if set(deps)-set(durations) or any(p not in durations for ps in deps.values() for p in ps) or any(not math.isfinite(d) or d<0 for d in durations.values()):
        raise ValueError("invalid DAG")
    try:order=list(TopologicalSorter({v:deps.get(v,()) for v in durations}).static_order())
    except CycleError as e:raise ValueError("cycle") from e
    done={}
    for v in order:done[v]=durations[v]+max((done[p] for p in deps.get(v,())),default=0)
    return done
```

</details>

```bash
python scripts/check.py 79-critical-path
python scripts/check.py 79-critical-path --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Compute topological earliest finish and reverse latest start/slack; compare FIFO, longest-duration and critical-path-priority finite scheduling. Report makespan/lower-bound ratio, idle time and dependency violations; inject task failure and mark descendants blocked. Test cycles and zero durations.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
