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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Maximal marginal relevance balances relevance to query with novelty relative to selected results. At each step maximize λ rel−(1−λ) max similarity to selected. Greedy selection is not a global optimum guarantee. First selection needs a defined policy and comparable similarity scales.

### Predict before revealing the answer

**Question:** A=.95,B=.9,C=.7 relevance. sim(A,B)=.98, sim(A,C)=.1. After A, λ=.5, choose?

<details><summary>Worked answer</summary>

B=.45−.49=−.04; C=.35−.05=.30, choose C. Diversity may omit highly relevant duplicate but also select irrelevant outliers if λ too low. Use hard relevance/permission eligibility first.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def mmr(relevance,similarity,k,lam):
    import math
    if type(k) is not int or k<0 or not 0<=lam<=1 or any(not math.isfinite(v) or not 0<=v<=1 for v in [*relevance.values(),*similarity.values()]):
        raise ValueError("invalid input")
    remaining=set(relevance);chosen=[]
    while remaining and len(chosen)<k:
        def score(d):
            red=max((similarity.get(frozenset((d,s)),0) for s in chosen),default=0)
            return lam*relevance[d]-(1-lam)*red
        d=min(remaining,key=lambda x:(-score(x),x))
        chosen.append(d);remaining.remove(d)
    return chosen
```

</details>

```bash
python scripts/check.py 83-mmr
python scripts/check.py 83-mmr --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Implement cached maximum similarity for each remaining item, compare to naive recomputation. Sweep λ on redundant evidence tasks and report fact coverage, relevance, duplicate tokens and latency at same budget. Include ties, negative similarities and first-selection policy.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
