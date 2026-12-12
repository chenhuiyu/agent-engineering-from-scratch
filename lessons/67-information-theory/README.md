# Entropy, cross-entropy and KL divergence

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../66-masked-nll/README.md)

**L1 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

For categorical p,q, H(p)=−Σp log p and KL(p||q)=Σp log(p/q). The relation H(p,q)=H(p)+KL holds on compatible support. A p>0 event with q=0 has infinite KL; p=0 contributes zero. KL is asymmetric and cannot be used as a metric distance. Natural logs use nats.

![Entropy, cross-entropy and KL divergence](../../docs/diagrams/mermaid/67-information-theory-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Probability distributions"] -->
    B["Entropy terms"] -->
    C["Support check"] -->
    D["KL divergence"]
```
</details>

## 2. Worked example

For p=[.5,.5], H=log2; KL(p||p)=0; KL([1,0]||[0,1])=∞.

## 3. Hands-on lab

information(p,q) returns entropy and KL; validate categorical probabilities and support.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 67-information-theory --exercise
python scripts/check.py 67-information-theory
```

## 4. Ablation and research assignment

Plot entropy for a temperature sweep; compare KL in both directions when one distribution is sharply peaked.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.entropy.html

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Entropy H(P)=−Σp log p measures uncertainty; cross entropy H(P,Q)=−Σp log q measures coding cost using Q for P. KL(P||Q)=H(P,Q)−H(P)≥0, asymmetric and infinite if P has positive mass where Q is zero. Zero times log zero contributes zero by limit.

### Predict before revealing the answer

**Question:** P=[.5,.5], Q=[.9,.1]. Compute entropy and KL in nats.

<details><summary>Worked answer</summary>

H=ln2≈.6931; cross entropy=−.5 ln(.09)≈1.2040; KL≈.5108. Reverse KL is different. A zero q for positive p yields infinity, not a finite penalty unless smoothing changes the distributions.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def information(p,q):
    import math
    if not p or len(p)!=len(q) or any(not math.isfinite(x) or x<0 for x in (*p,*q)) or not all(math.isclose(sum(v),1,abs_tol=1e-9) for v in (p,q)):
        raise ValueError("invalid distributions")
    entropy=-sum(x*math.log(x) for x in p if x>0)
    if any(x>0 and y==0 for x,y in zip(p,q)):return entropy,math.inf
    return entropy,sum(x*(math.log(x)-math.log(y)) for x,y in zip(p,q) if x>0)
```

</details>

```bash
python scripts/check.py 67-information-theory
python scripts/check.py 67-information-theory --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Check entropy maximum for uniform finite distribution and KL identity on random normalized inputs; test zeros, invalid sums and log base. Plot temperature vs entropy on fixed logits. Explain entropy measures uncertainty, not answer correctness, and monitor calibrated outcomes separately.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
