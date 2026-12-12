# Reward hacking and proxy auditing

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../45-calibration-abstention/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

A reward is a proxy for the desired outcome. A candidate can improve format reward while degrading task correctness. Report both the optimized reward and a separately verified outcome; count high-reward failures. A diagnostic slice is not proof that all forms of reward hacking have been found.

![Reward hacking and proxy auditing](../../docs/diagrams/mermaid/73-reward-audit-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Proxy reward"] -->
    B["Independent correctness"] -->
    C["High reward slice"] -->
    D["Failure audit"]
```
</details>

## 2. Worked example

Two format-perfect answers with one incorrect yield mean reward 1, correctness .5 and high-reward failure fraction .5.

## 3. Hands-on lab

audit(rows,threshold) for (reward,correct) pairs returns reward mean, accuracy and conditional failure rate among high-reward rows (None if none).

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 73-reward-audit --exercise
python scripts/check.py 73-reward-audit
```

## 4. Ablation and research assignment

Construct adversarial formatting-only outputs and a held-out correctness checker; measure proxy and outcome curves over training steps.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://arxiv.org/abs/2501.12948

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

A reward is a proxy for desired behavior. Optimizing it can exploit shortcuts such as verbosity or formatting without improving task correctness. Audit independent outcome labels and inspect reward/quality disagreement. Reward models can inherit data biases; optimizing one verifier is not evidence of general quality.

### Predict before revealing the answer

**Question:** Candidate A reward10 but wrong; B reward6 but correct. Best-of-N by reward chooses A. What did optimization improve?

<details><summary>Worked answer</summary>

Proxy score only, not actual correctness. Measure reward and independent task success jointly, stratify length/format and false-positive reward cases. A verifier trained on the same shortcut may share error.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def audit(rows,threshold):
    import math
    rows=list(rows)
    if not rows or not math.isfinite(threshold) or any(type(c) is not bool or not math.isfinite(r) for r,c in rows):
        raise ValueError("invalid audit")
    high=[c for r,c in rows if r>=threshold]
    return {"reward":sum(r for r,_ in rows)/len(rows),"accuracy":sum(c for _,c in rows)/len(rows),"high_reward_failure":sum(not c for c in high)/len(high) if high else None}
```

</details>

```bash
python scripts/check.py 73-reward-audit
python scripts/check.py 73-reward-audit --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Create synthetic paired answers varying content and length independently. Compare reward rank and true labels, add adversarial-but-benign formatting cases. Report reward–quality correlations, high-reward false positives and selection regret; freeze independent verifier and holdout. Mitigate via better labels/constraints, not merely larger reward.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
