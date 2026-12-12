# Best-of-N with an independent verifier

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../75-self-consistency/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

Best-of-N generates candidates then selects the largest verifier score; oracle selection is an upper bound, not a deployable method. A biased verifier can amplify errors as N grows. Use an explicit budget and report selection regret against oracle labels only during offline evaluation.

![Best-of-N with an independent verifier](../../docs/diagrams/mermaid/76-best-of-n-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Candidate stream"] -->
    B["Budget"] -->
    C["Verifier scores"] -->
    D["Select best"]
```
</details>

## 2. Worked example

Candidates [(A,.9),(B,.8)], budget 1 selects A; ties use first position.

## 3. Hands-on lab

select(candidates,budget) considers the first budget items, each (answer,score); returns the chosen pair or None for no candidates.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 76-best-of-n --exercise
python scripts/check.py 76-best-of-n
```

## 4. Ablation and research assignment

Sweep N with noisy verifier scores, plot oracle vs actual accuracy and compute cost; freeze verifier before test evaluation.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://arxiv.org/abs/2203.02155
