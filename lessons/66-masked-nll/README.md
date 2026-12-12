# Masked sequence negative log-likelihood

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../18-sampling/README.md)

**L1 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

For a token target y, NLL=logsumexp(logits)−logit_y. The supervised loss averages only valid labeled positions; padding and prompt tokens may be excluded. Compute logsumexp with a maximum shift to avoid overflow. This input assumes logits already aligned with next-token labels; actual causal LM training must shift labels correctly.

![Masked sequence negative log-likelihood](../../docs/diagrams/mermaid/66-masked-nll-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Aligned logits"] -->
    B["Active label mask"] -->
    C["Stable logsumexp"] -->
    D["Mean NLL"]
```
</details>

## 2. Worked example

[1000,1000] for either target gives log(2); a masked position contributes no loss.

## 3. Hands-on lab

nll(logits,labels,mask) returns mean valid-position NLL; reject mismatched dimensions, no valid targets, and invalid active rows.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 66-masked-nll --exercise
python scripts/check.py 66-masked-nll
```

## 4. Ablation and research assignment

Compare per-token and per-sequence averaging for unequal response lengths; inspect how instruction masking changes supervision.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html
