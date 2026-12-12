# End-to-end deadline propagation

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../20-retry/README.md)

**L4 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

A timeout per RPC is not an end-to-end deadline: retries can multiply total wait. Pass one absolute monotonic deadline down the call tree and cap each child by its local maximum. No child starts if remaining time is nonpositive. Clock values must share one monotonic time domain; distributed services need relative budgets and transport semantics.

![End-to-end deadline propagation](../../docs/diagrams/mermaid/97-deadline-propagation-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Root deadline"] -->
    B["Read monotonic now"] -->
    C["Cap local timeout"] -->
    D["Stop exhausted calls"]
```
</details>

## 2. Worked example

deadline=10, now=8, local limit=5 → 2 seconds; now=10 → 0.

## 3. Hands-on lab

remaining(deadline,now,local_limit) returns capped nonnegative timeout, reject nonfinite or negative local limit.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 97-deadline-propagation --exercise
python scripts/check.py 97-deadline-propagation
```

## 4. Ablation and research assignment

Combine with retries and a fake monotonic clock; prove the cumulative schedule never exceeds the root deadline when calls honor their timeout.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://grpc.io/docs/guides/deadlines/
