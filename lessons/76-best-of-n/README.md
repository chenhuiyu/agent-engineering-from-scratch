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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Best-of-N generates several candidates and selects by a verifier. Oracle pass@N measures existence of a correct candidate; a noisy verifier may choose an incorrect one. Increasing N can amplify selection bias, because extreme noise receives high scores. Fix candidates when comparing verifiers.

### Predict before revealing the answer

**Question:** Independent candidate success .3, N=4. Oracle success? If verifier always chooses first?

<details><summary>Worked answer</summary>

Oracle 1−.7⁴=.7599; first selection=.3. The gap .4599 is not automatically recoverable by a learned verifier. Correlated completions invalidate independent formula.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def select(candidates,budget):
    import math,itertools
    if type(budget) is not int or budget<1:raise ValueError("invalid budget")
    best=None
    for a,s in itertools.islice(candidates,budget):
        if not math.isfinite(s):raise ValueError("invalid score")
        if best is None or s>best[1]:best=(a,s)
    return best
```

</details>

```bash
python scripts/check.py 76-best-of-n
python scripts/check.py 76-best-of-n --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Simulate labels and verifier score=quality+noise; sweep N/noise and compare first/random/best/majority/oracle under equal generation. Report selected accuracy, oracle regret, tokens and scoring overhead; freeze verifier on dev. Audit high-score false positives.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
