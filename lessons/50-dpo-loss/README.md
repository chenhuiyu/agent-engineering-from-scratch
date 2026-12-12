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
