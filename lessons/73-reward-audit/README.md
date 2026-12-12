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
