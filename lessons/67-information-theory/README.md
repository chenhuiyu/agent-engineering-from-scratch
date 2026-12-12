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
