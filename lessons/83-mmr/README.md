# Maximal marginal relevance for context diversity

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../23-hybrid/README.md)

**L3 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

MMR greedily picks argmax λrel(d)−(1−λ)max_{s∈S}sim(d,s). It trades relevance against redundancy and can improve coverage under a limited context budget. Similarities and relevance should be on comparable scales; greedy MMR is not globally optimal. First selection uses redundancy zero.

![Maximal marginal relevance for context diversity](../../docs/diagrams/mermaid/83-mmr-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Relevance scores"] -->
    B["Selected context"] -->
    C["Redundancy penalty"] -->
    D["Greedy next document"]
```
</details>

## 2. Worked example

A relevance 1,B .9,C .7; sim(A,B)=1,sim(A,C)=0, λ=.5: after A choose C.

## 3. Hands-on lab

mmr(relevance,similarity,k,lam) with similarity mapping of unordered ID pairs (frozenset), default 0; return distinct IDs.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 83-mmr --exercise
python scripts/check.py 83-mmr
```

## 4. Ablation and research assignment

Measure retrieval recall and duplicate-content ratio across λ; do not tune λ using final test qrels.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://aclanthology.org/W98-0205/
