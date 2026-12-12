# Self-consistency and answer aggregation

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../18-sampling/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

Self-consistency samples several candidate reasoning paths and aggregates normalized final answers. Majority voting reduces some independent errors, but correlated failure can dominate; answer normalization must be fixed before evaluation. An abstention should not be silently dropped when reporting total coverage.

![Self-consistency and answer aggregation](../../docs/diagrams/mermaid/75-self-consistency-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Sample answers"] -->
    B["Normalize"] -->
    C["Count votes"] -->
    D["Report coverage"]
```
</details>

## 2. Worked example

Answers ['2',' 2 ','3',None] give winner '2', support 2/4, one abstention.

## 3. Hands-on lab

vote(answers) strips and casefolds nonempty strings; returns winner or None, support over all samples, and abstention count. Ties lexicographic.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 75-self-consistency --exercise
python scripts/check.py 75-self-consistency
```

## 4. Ablation and research assignment

Compare independent and shared-error sampling at fixed candidate count, including abstention and output-token cost.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://arxiv.org/abs/2203.11171

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Self-consistency samples several reasoning outputs and aggregates normalized final answers, often by majority vote. It exploits disagreement when correct solutions appear consistently, but correlated mistakes or answer-normalization errors reduce benefit. It consumes additional generation and does not verify evidence.

### Predict before revealing the answer

**Question:** Five independent binary answers each correct with p=.6. Probability majority correct?

<details><summary>Worked answer</summary>

Σ_{j=3..5} C(5,j).6^j.4^(5−j)=.68256. If all answers share a perfectly correlated error, majority correct remains .6. With multiclass answers, plurality differs from binary majority.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def vote(answers):
    from collections import Counter
    answers=list(answers)
    if not answers:raise ValueError("no samples")
    counts=Counter()
    abstain=0
    for a in answers:
        if a is None or isinstance(a,str) and not a.strip():abstain+=1
        elif isinstance(a,str):counts[a.strip().casefold()]+=1
        else:raise ValueError("invalid answer")
    if not counts:return None,0.,abstain
    winner=min(counts,key=lambda a:(-counts[a],a))
    return winner,counts[winner]/len(answers),abstain
```

</details>

```bash
python scripts/check.py 75-self-consistency
python scripts/check.py 75-self-consistency --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Freeze candidate pools and answer normalizer; compare first, plurality, verifier and oracle at matched samples. Sweep sample count and correlation using latent error model, report accuracy, ties, tokens and uncertainty. Do not expose private reasoning as a requirement; evaluate final answers and evidence.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
