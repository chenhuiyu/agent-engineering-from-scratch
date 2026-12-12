# Bounded beam search and planning

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../07-workflows-planning/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematics

Beam search retains k partial states by a ranking function after each expansion. It trades breadth for memory but can prune the global optimum; it is not A* and is not optimal in general. This finite tree uses additive edge scores and an exact depth budget. Deterministic tie-breaking makes replay and evaluation reproducible.

![Bounded beam search and planning](../../docs/diagrams/mermaid/53-beam-search-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Expand states"] -->
    B["Accumulate scores"] -->
    C["Keep top k"] -->
    D["Repeat to depth"]
```
</details>

## 2. Worked example

Greedy picks A (+4) then 0; width 2 retains B (+3) then +10, finding total 13.

## 3. Hands-on lab

Implement search(tree,start,width,depth) returning (score,path) or None if no full-depth path. Edges map node to (next_node,score) pairs.

Read [tests](test_lab.py), implement [exercise.py](exercise.py) independently, then review [solution.py](solution.py).

```bash
python scripts/check.py 53-beam-search --exercise
python scripts/check.py 53-beam-search
```

## 4. Ablation and advanced study

Compare width 1,2,4 on the same generated trees; count expanded states and optimum gap using exhaustive search on small trees.

Freeze seeds, inputs and budgets; define baseline and success metrics before comparison. Record failures and all versions. Distinguish this teaching component from production and full-paper replication.

## 5. Mastery check

Pass tests, add one original counterexample, submit a hand derivation and reproducible experiment report. Explain time/space complexity, assumptions and production gaps.

## 6. Primary reading

- https://arxiv.org/abs/2305.10601
