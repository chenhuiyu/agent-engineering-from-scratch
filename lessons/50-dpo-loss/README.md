# Direct preference optimization loss

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../49-ppo-objective/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematics

DPO compares chosen and rejected sequence log-probability differences against a frozen reference. For margin m=(logπ_c−logπ_r)−(logπref_c−logπref_r), the loss is softplus(−βm). Compute softplus stably with max(x,0)+log1p(exp(−abs(x))). Sequence tokenization and masking must match the policy/reference scoring.

![Direct preference optimization loss](../../docs/diagrams/mermaid/50-dpo-loss-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Chosen vs rejected"] -->
    B["Reference correction"] -->
    C["β scaled margin"] -->
    D["Stable softplus"]
```
</details>

## 2. Worked example

Identical policy/reference margins give loss log(2). A large positive preference margin approaches zero loss.

## 3. Hands-on lab

Implement dpo_loss(chosen,rejected,ref_chosen,ref_rejected,beta) for finite scalar log probabilities and positive beta.

Read [tests](test_lab.py), implement [exercise.py](exercise.py) independently, then review [solution.py](solution.py).

```bash
python scripts/check.py 50-dpo-loss --exercise
python scripts/check.py 50-dpo-loss
```

## 4. Ablation and advanced study

Compare sequence-summed and length-normalized margins on unequal-length pairs; report the objective changes, not a claim of equivalent DPO.

Freeze seeds, inputs and budgets; define baseline and success metrics before comparison. Record failures and all versions. Distinguish this teaching component from production and full-paper replication.

## 5. Mastery check

Pass tests, add one original counterexample, submit a hand derivation and reproducible experiment report. Explain time/space complexity, assumptions and production gaps.

## 6. Primary reading

- https://arxiv.org/abs/2305.18290

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

DPO learns from chosen/rejected responses relative to a reference policy. The logit compares policy log-ratio differences relative to reference; logistic loss prefers increasing the chosen margin. β sets scale and reflects the derived KL-regularized objective under assumptions. Preference quality and length confounds remain important.

### Predict before revealing the answer

**Question:** Policy chosen/rejected logp −2,−3; reference −2.5,−3.5. β=.1. What is margin and loss?

<details><summary>Worked answer</summary>

Policy gap1, reference gap1, relative margin0. Loss −log sigmoid(0)=log2≈.6931. Raising both policy logp equally does not change this pairwise margin. Stable softplus avoids overflow for large negative logits.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def dpo_loss(chosen,rejected,ref_chosen,ref_rejected,beta):
    import math
    if not all(math.isfinite(x) for x in (chosen,rejected,ref_chosen,ref_rejected,beta)) or beta<=0:
        raise ValueError("invalid parameters")
    x=-beta*((chosen-rejected)-(ref_chosen-ref_rejected))
    return max(x,0)+math.log1p(math.exp(-abs(x)))
```

</details>

```bash
python scripts/check.py 50-dpo-loss
python scripts/check.py 50-dpo-loss --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Verify analytic gradient of softplus(−βΔ) with finite differences, test β and extreme logits. Build length-balanced preference pairs; compare reference-free gap vs DPO margin on frozen examples and monitor held-out preference accuracy, length and KL. Do not infer alignment or training quality from one scalar loss.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
