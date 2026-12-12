# Async I/O and bounded concurrency

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/03-async-resilience/notebook.ipynb)

[中文讲义](README.zh-CN.md) · [Previous lesson](../02-http-pagination/) · [Course home](../../README.md) · [Next lesson](../04-llm-foundations/)

**Level:** Foundation · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/02-http.md)

## 1. Learn the foundations

Concurrency overlaps waiting, while parallelism executes work simultaneously. Python asyncio schedules coroutines cooperatively; blocking calls can stall the event loop. A semaphore bounds simultaneous operations; wait_for sets a deadline on an awaitable. A timeout is not proof that a remote write failed. Use idempotency keys and reconcile ambiguous outcomes before retrying writes. Backpressure limits queued work rather than letting demand grow without bound.

Figure: concurrent requests pass through a semaphore with a timeout — a slow request is cancelled, never left hanging.

![Async I/O and bounded concurrency — diagram](../../docs/diagrams/localized/03-async-resilience.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Requests"] --> B["Semaphore"]
    B --> C["Run up to N"]
    C --> D["Timeout?"]
    D -->|"no"| E["Collect result"]
    D -->|"yes"| F["Cancel task"]
    F --> G["Reconcile before retry"]
    E --> H["Ordered results"]
```
</details>

## 2. Walk through a concrete example

A retrieval agent must fetch independent records. Launch coroutines but guard each request with a semaphore. Await all results in input order. Use a fake asynchronous fetch to test maximum concurrency and a slow fetch to demonstrate cancellation. This small lab bounds active I/O, not total task allocation; for huge streams use a bounded queue and fixed workers.

Figure: each call acquires the semaphore, at most 3 run at once, results return in input order, and a slow call is cancelled by wait_for.

![fetch_all with a semaphore and timeout — diagram](../../docs/diagrams/localized/03-async-resilience-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant C as Caller
    participant S as Semaphore limit 3
    participant F as fetch
    C->>S: acquire per call
    S->>F: run up to 3 at once
    F-->>C: results in input order
    Note over C,F: wait_for timeout 1s cancels a slow call
    C->>C: reconcile before retrying a write
```
</details>

## 3. Read and run the example

The reference implementation is in [solution.py](solution.py). Read it line by line and predict the output for the examples in [test_lab.py](test_lab.py) before running them.

```bash
# From the repository root
python -m unittest discover -s lessons/03-async-resilience -p 'test_lab.py' -v
```

## 4. Hands-on lab

Implement fetch_all(items, fetch, limit=3, timeout=1). Keep input order, bound active calls, enforce per-call timeout; reject a nonpositive limit or timeout.

1. Open [exercise.py](exercise.py). Implement the contract without copying the reference solution.
2. Run the same acceptance tests against your work:

```bash
python scripts/check.py 03-async-resilience --exercise
```

3. Add at least two negative or boundary cases to the tests. Compare your approach with the reference only after attempting the lab.

## 5. Stretch assignment

Implement bounded retries with exponential backoff and jitter for an injected transient error; use a global deadline.

Figure: spawning all n tasks grows memory with n and blows remote quotas; a semaphore bounds active I/O and turns the rest into a queue.

![Unbounded vs bounded concurrency — diagram](../../docs/diagrams/localized/03-async-resilience-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Unbounded: spawn all n tasks"] --> B["Memory grows with n"]
    A --> C["Remote quota blown"]
    D["Bounded: semaphore limit 3"] --> E["At most 3 active calls"]
    D --> F["Rest wait in queue"]
    D --> G["Backpressure, not pile-up"]
    H["Rule"] --> I["Bound active I/O, not just tasks"]
```
</details>

## 6. Check your understanding

- Explain the core mechanism without using a framework name. Draw the input, state, output and failure path.
- Which assumption does this toy implementation make that would break at production scale?
- How would you measure correctness, latency and failure recovery? Give one concrete test case for each.

## 7. Further study (primary references where possible)

- [asyncio tasks](https://docs.python.org/3/library/asyncio-task.html)
- [Synchronization primitives](https://docs.python.org/3/library/asyncio-sync.html)

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Advanced engineering analysis

If n independent calls each take t, ideal bounded-concurrency makespan is ceil(n/c)*t, not a guarantee under tail latency or quotas. Task allocation here is O(n); for a streaming workload, use a queue with capacity B and c workers.

## Run it

Two ways to run this lesson: locally with `python scripts/check.py 03-async-resilience` from the repository root, or click the **Open in Colab** badge at the top to run the interactive notebook in your browser — no setup needed. The notebook compares sequential vs concurrent latency and plots in-flight requests over time.

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Concurrency overlaps waiting; parallelism performs CPU work simultaneously. An async task yields at await, so a slow network call need not block another. Unbounded gather creates too many queued requests and memory objects; a semaphore bounds active work, not necessarily the number of created tasks. Cancellation must propagate to children and cleanup resources, and a remote mutation can outlive cancellation.

### Predict before revealing the answer

**Question:** Four independent requests each take 100 ms; at most two active calls are allowed. What is the ideal minimum completion time, and why might measured time be larger?

<details><summary>Worked answer</summary>

Two waves give 200 ms, assuming identical duration and no overhead. Scheduling, queueing, connection limits and tail latency can increase it. A semaphore alone still allows many waiting tasks; use a bounded queue and fixed workers to limit backlog.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
import asyncio

async def fetch_all(items, fetch, limit=3, timeout=1):
    if limit < 1 or timeout <= 0:
        raise ValueError("invalid limits")
    sem = asyncio.Semaphore(limit)
    async def one(item):
        async with sem:
            return await asyncio.wait_for(fetch(item), timeout)
    tasks = [asyncio.create_task(one(item)) for item in items]
    try:
        return await asyncio.gather(*tasks)
    finally:
        for task in tasks:
            if not task.done(): task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
```

</details>

```bash
python scripts/check.py 03-async-resilience
python scripts/check.py 03-async-resilience --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Compare sequential, unbounded and bounded variants using identical synthetic delays and a fake concurrency counter. Assert peak active ≤ limit, all accepted jobs either finish or are canceled, and no worker survives teardown. Measure queue wait, service time, timeout and rejected work. Do not infer CPU speedup from an async sleep experiment.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
