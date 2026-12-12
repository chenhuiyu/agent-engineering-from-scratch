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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Beam search keeps a fixed number of partial sequences scored by accumulated log probability. It is approximate search: a prefix with low probability may later lead to the best complete sequence. EOS, length normalization and completed hypothesis bookkeeping change selection. Greedy is beam width one.

### Predict before revealing the answer

**Question:** First token A=.6,B=.4. Best next completion under A=.5, under B=1. Which whole sequence is best? What does greedy choose?

<details><summary>Worked answer</summary>

A path probability .3, B path .4. Greedy discards B at first token, misses global optimum. Width2 preserves both in this tiny example. Log scores add instead of multiplying; EOS sequences must not be extended.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def search(tree,start,width,depth):
    if type(width) is not int or width<1 or type(depth) is not int or depth<0:
        raise ValueError("invalid search budget")
    beam=[(0,(start,))]
    for _ in range(depth):
        candidates=[(s+w,p+(v,)) for s,p in beam for v,w in tree.get(p[-1],[])]
        beam=sorted(candidates,key=lambda x:(-x[0],x[1]))[:width]
        if not beam:return None
    return beam[0]
```

</details>

```bash
python scripts/check.py 53-beam-search
python scripts/check.py 53-beam-search --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Generate finite probability trees with exact exhaustive oracle; sweep beam width and length penalty. Track complete-sequence probability, oracle gap, nodes expanded and memory, including EOS early and ties. Model decoding quality must be evaluated independently from sequence probability; beam search is not generally a sampler.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
