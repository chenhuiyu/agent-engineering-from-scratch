# SLO error budgets and burn rates

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../15-observability/README.md)

**L4 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

A request-based SLO of s permits failure fraction 1−s. Burn rate is observed error fraction divided by the allowed fraction. Remaining error budget over a fixed window uses actual request counts; short-window burn is an alert signal, not a prediction of future traffic. An empty observation has undefined burn.

![SLO error budgets and burn rates](../../docs/diagrams/mermaid/87-error-budget-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["SLO target"] -->
    B["Allowed failure ratio"] -->
    C["Observed failures"] -->
    D["Budget and burn"]
```
</details>

## 2. Worked example

SLO .99, 1000 requests, 20 failures: budget 10, remaining −10, burn 2.

## 3. Hands-on lab

budget(total,failures,slo) returns allowed,remaining,burn (None if total zero), validate counts and 0<slo<1.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 87-error-budget --exercise
python scripts/check.py 87-error-budget
```

## 4. Ablation and research assignment

Design multi-window alerting on a traffic trace; compare incident detection and false alarms under varying request volume.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://sre.google/workbook/alerting-on-slos/

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

An SLO specifies acceptable service quality; error budget=(1−SLO)×eligible requests for a request-based objective. Burn rate is observed error fraction divided by allowed fraction. Time windows trade detection speed and statistical noise; quality, latency and availability may have separate SLIs.

### Predict before revealing the answer

**Question:** SLO .999, 10,000 requests, 100 failures. Budget and burn rate?

<details><summary>Worked answer</summary>

Allowed10, actual100, remaining−90; burn .01/.001=10×. This is request-based, not necessarily ten times calendar time until exhaustion under changing traffic. Low-count windows are noisy.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def budget(total,failures,slo):
    if type(total) is not int or type(failures) is not int or not 0<=failures<=total or not 0<slo<1:
        raise ValueError("invalid SLO observation")
    allowed=(1-slo)*total
    return allowed,allowed-failures,failures/allowed if total else None
```

</details>

```bash
python scripts/check.py 87-error-budget
python scripts/check.py 87-error-budget --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Replay short spikes, sustained degradation and no traffic. Compare single and multi-window alerts, report detection delay/false alerts and consumed budget. Define eligible denominator incl rejected/canceled requests and separate correctness SLI. Freeze rollout/rollback thresholds.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
