# Deficit round-robin for variable-cost tools

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../38-backpressure/README.md)

**L4 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

Round robin by request can be unfair when tool jobs have unequal costs. Deficit round-robin adds a quantum to each tenant's credit per round, executes FIFO jobs while credit covers cost and resets credit when the queue empties. Costs represent estimated work units, not exact execution time. The finite workload simulation does not implement arrivals or concurrent resource isolation.

![Deficit round-robin for variable-cost tools](../../docs/diagrams/mermaid/88-fair-queue-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Per-tenant FIFO"] -->
    B["Add quantum"] -->
    C["Spend deficit"] -->
    D["Next tenant"]
```
</details>

## 2. Worked example

Tenant A job cost 3 and B three jobs cost 1, quantum 1: B completes small jobs while A accumulates credit.

## 3. Hands-on lab

schedule(queues,quantum) maps tenant→positive integer job costs and returns (tenant,cost) execution order; deterministic sorted tenants.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 88-fair-queue --exercise
python scripts/check.py 88-fair-queue
```

## 4. Ablation and research assignment

Simulate skewed tenant workloads and compare FIFO, round robin and DRR work share, tail delay and starvation.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://dl.acm.org/doi/10.1145/217382.217453
