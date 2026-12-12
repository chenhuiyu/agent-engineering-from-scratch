# Speculative sampling distribution correction

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../18-sampling/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematics

Given target p and draft q, accept proposed x~q with min(1,p(x)/q(x)); rejected mass is 1−Σmin(p,q). Resample from normalized positive residual (p−q)+. The sum of accepted and residual masses equals p exactly. This single-token analytic exercise does not implement multi-token draft verification or actual speedup.

![Speculative sampling distribution correction](../../docs/diagrams/mermaid/57-speculative-sampling-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Draft q and target p"] -->
    B["Accepted min(p,q)"] -->
    C["Residual positive mass"] -->
    D["Exact target p"]
```
</details>

## 2. Worked example

p=[.8,.2], q=[.5,.5]: accepted mass [.5,.2], rejection .3, residual [.3,0].

## 3. Hands-on lab

Implement correction(p,q) returning acceptance mass and residual (unnormalized), reject invalid distributions.

Read [tests](test_lab.py), implement [exercise.py](exercise.py) independently, then review [solution.py](solution.py).

```bash
python scripts/check.py 57-speculative-sampling --exercise
python scripts/check.py 57-speculative-sampling
```

## 4. Ablation and advanced study

Sample from the corrected mixture and compare empirical frequencies to target with confidence intervals; measure acceptance as draft divergence increases.

Freeze seeds, inputs and budgets; define baseline and success metrics before comparison. Record failures and all versions. Distinguish this teaching component from production and full-paper replication.

## 5. Mastery check

Pass tests, add one original counterexample, submit a hand derivation and reproducible experiment report. Explain time/space complexity, assumptions and production gaps.

## 6. Primary reading

- https://arxiv.org/abs/2211.17192

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Speculative sampling proposes tokens from a draft q and uses target p to accept or correct them. Accepted mass is min(p,q); rejection mass is the positive residual sum. Sampling from normalized residual restores exactly the target distribution under valid probabilities. Multi-token verification needs conditional prefix handling.

### Predict before revealing the answer

**Question:** p=[.8,.2], q=[.5,.5]. Derive accepted, rejected and final masses.

<details><summary>Worked answer</summary>

Proposed token0 always accepts, token1 accepts .4. Accepted [.5,.2], R=.3, residual [.3,0], final [.8,.2]. When q(x)=0 that token is never proposed; when R=0 rejection never occurs. Acceptance=1−TV, not speedup.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def correction(p,q):
    import math
    if not p or len(p)!=len(q) or any(not math.isfinite(x) or x<0 for x in (*p,*q)) or not all(math.isclose(sum(x),1,abs_tol=1e-9) for x in (p,q)):
        raise ValueError("invalid distributions")
    return [min(a,b) for a,b in zip(p,q)],[max(0,a-b) for a,b in zip(p,q)]
```

</details>

```bash
python scripts/check.py 57-speculative-sampling
python scripts/check.py 57-speculative-sampling --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Sweep q with fixed p, sample naive draft and corrected outputs, compare empirical frequencies with binomial uncertainty and exact acceptance. Extend two-step conditional tree and enumerate sequence oracle. To evaluate speed, specify draft cost, target verification, block length, bonus token and batching; real engine measurement separate.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
