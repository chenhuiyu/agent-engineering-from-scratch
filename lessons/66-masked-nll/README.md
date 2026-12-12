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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Negative log likelihood penalizes low probability assigned to the observed target token. For autoregressive training shift labels to the next position. A mask excludes padding or non-target positions; reduction denominator must be valid-token count, not total tensor length. Average per sequence versus per token gives different weighting.

### Predict before revealing the answer

**Question:** Three target probabilities [.5,.25,.1], mask [1,1,0]. Average NLL? What if all mask0?

<details><summary>Worked answer</summary>

(−ln.5−ln.25)/2≈1.03972. Third is excluded. All masked needs explicit defined skip/error, not divide by zero; for distributed training sum losses and valid counts globally before mean.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def nll(logits,labels,mask):
    import math
    if not len(logits)==len(labels)==len(mask):raise ValueError("length mismatch")
    out=[]
    for row,y,keep in zip(logits,labels,mask):
        if not keep:continue
        if not row or type(y) is not int or not 0<=y<len(row) or not all(math.isfinite(x) for x in row):
            raise ValueError("invalid active row")
        m=max(row)
        out.append(math.log(sum(math.exp(x-m) for x in row))+(m-row[y]))
    if not out:raise ValueError("empty supervision")
    return sum(out)/len(out)
```

</details>

```bash
python scripts/check.py 66-masked-nll
python scripts/check.py 66-masked-nll --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Compare stable logsumexp NLL with naive probability logs for extreme logits; test mask, label shift and invalid index. Construct unequal sequence lengths and show token vs sequence averaging; reproduce summed losses/counts across simulated shards. Use held-out loss to evaluate, not one batch.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
