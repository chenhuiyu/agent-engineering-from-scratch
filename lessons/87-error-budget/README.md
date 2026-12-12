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
