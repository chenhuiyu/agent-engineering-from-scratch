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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Deficit round robin allocates work credit per tenant and serves FIFO jobs while cost fits deficit. Remaining credit carries for backlogged tenants, resets when empty. Fairness in work units differs from request counts, especially for variable-length jobs. Accuracy of estimated job cost affects actual fairness.

### Predict before revealing the answer

**Question:** A jobs cost10,B cost1,Q=2 each round. How long before A first serves? What does request-RR do?

<details><summary>Worked answer</summary>

A accumulates5 rounds; B can serve up to2 per round if backlogged. Request RR alternates one each, so A receives ten times the work per turn. Long-term DRR approximates equal work under assumptions, not equal wait.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def schedule(queues,quantum):
    from collections import deque
    if type(quantum) is not int or quantum<1 or any(type(c) is not int or c<1 for q in queues.values() for c in q):raise ValueError("invalid jobs")
    q={k:deque(v) for k,v in queues.items()};credit=dict.fromkeys(q,0);out=[]
    active=sorted(k for k,v in q.items() if v)
    while active:
        # Jump idle rounds when no head can fit after one quantum.
        jump=max(1,min((q[k][0]-credit[k]+quantum-1)//quantum for k in active))
        for k in active:
            credit[k]+=jump*quantum
            while q[k] and q[k][0]<=credit[k]:
                c=q[k].popleft();credit[k]-=c;out.append((k,c))
        active=[k for k in active if q[k]]
    return out
```

</details>

```bash
python scripts/check.py 88-fair-queue
python scripts/check.py 88-fair-queue --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Simulate persistent tenants, mixed sizes and arrivals; compare FIFO/request RR/DRR/weighted DRR under actual work. Report shares, Jain index, tail wait and starvation; add cost-estimation error and deadlines. Idle tenants cannot accumulate unlimited credit.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
