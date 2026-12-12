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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

A saga coordinates multiple local transactions with compensating business actions if a later step fails. Compensation is not necessarily exact undo and may itself fail. A step with lost acknowledgment must be reconciled before deciding compensation. Persist saga events and stable operation IDs.

### Predict before revealing the answer

**Question:** Reserve seat, reserve funds, issue ticket times out. Should immediately release funds and seat?

<details><summary>Worked answer</summary>

No until issuance outcome is known. If ticket actually issued, releasing reservations could create inconsistent state. Query authoritative receipt by operation ID, then complete or compensate in reverse dependency order. Expose unknown/compensation failure for reconciliation.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def saga(steps):
    done=[];trace=[]
    for name,execute,compensate in steps:
        try:execute()
        except Exception as e:
            trace.append((name,"failed",type(e).__name__))
            bad=False
            for n,undo in reversed(done):
                try:undo();trace.append((n,"compensated"))
                except Exception as ce:bad=True;trace.append((n,"compensation_failed",type(ce).__name__))
            return {"status":"reconcile" if bad else "compensated","trace":trace}
        done.append((name,compensate));trace.append((name,"completed"))
    return {"status":"finished","trace":trace}
```

</details>

```bash
python scripts/check.py 96-saga
python scripts/check.py 96-saga --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Build fake booking services and persistent event log; inject crashes before/after effect and compensation, include irreversible steps and approval. Compare naive reverse compensation with reconciliation-aware saga, assert business invariant and report duplicate compensation, unresolved effects and recovery time.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
