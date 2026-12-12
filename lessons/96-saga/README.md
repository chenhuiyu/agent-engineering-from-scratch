# Saga compensation for partial workflows

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../28-outbox/README.md)

**L4 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

A saga sequences local transactions with compensating actions. If a later step fails, run compensations for completed steps in reverse order. Compensation is a new business action, not rollback of an arbitrary external effect, and it can itself fail. Record compensation errors for reconciliation rather than claiming atomic cross-service execution.

![Saga compensation for partial workflows](../../docs/diagrams/mermaid/96-saga-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Execute local steps"] -->
    B["Detect failure"] -->
    C["Reverse compensations"] -->
    D["Reconcile failures"]
```
</details>

## 2. Worked example

Reserve stock, reserve payment, fail shipment: compensate payment then stock.

## 3. Hands-on lab

saga(steps) where each (name,execute,compensate) uses trusted local functions; return status and trace, attempt all completed compensations even if one fails.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 96-saga --exercise
python scripts/check.py 96-saga
```

## 4. Ablation and research assignment

Persist saga events; inject failures before/after external actions and compensation, then specify idempotent compensation and reconciliation.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://dl.acm.org/doi/10.1145/38713.38742
