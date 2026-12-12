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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

An end-to-end deadline limits total elapsed time, not each attempt separately. Child call timeout is min(local cap, remaining budget minus cleanup reserve). A local monotonic timestamp is not comparable across processes; propagate remaining time or protocol deadline with transport accounting. Cancellation does not prove remote effects stopped.

### Predict before revealing the answer

**Question:** Root2s, retrieval takes1.4s, cleanup reserve .1s, child local cap1s. Timeout?

<details><summary>Worked answer</summary>

Remaining 2−1.4−.1=.5s, use .5s. Retry must share that remaining budget; reset1s violates root. If no remaining time stop before executing. Mutation canceled after send needs reconciliation.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def remaining(deadline,now,local_limit):
    import math
    if not all(math.isfinite(x) for x in (deadline,now,local_limit)) or local_limit<0:raise ValueError("invalid time")
    return max(0.,min(local_limit,deadline-now))
```

</details>

```bash
python scripts/check.py 97-deadline-propagation
python scripts/check.py 97-deadline-propagation --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Fake clock nested sequential/parallel calls compare local timeouts and shared deadline. Record late-start work, total elapsed and premature timeouts. Inject late responses, cancellation and cleanup; classify ambiguous effects. Allocate subbudgets by expected duration and reserve terminal work.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
