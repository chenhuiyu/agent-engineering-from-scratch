# Async I/O and bounded concurrency

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/03-async-resilience/notebook.ipynb)

[中文讲义](README.zh-CN.md) · [Previous lesson](../02-http-pagination/) · [Course home](../../README.md) · [Next lesson](../04-llm-foundations/)

**Level:** Foundation · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/02-http.md)

## 1. Learn the foundations

Concurrency overlaps waiting, while parallelism executes work simultaneously. Python asyncio schedules coroutines cooperatively; blocking calls can stall the event loop. A semaphore bounds simultaneous operations; wait_for sets a deadline on an awaitable. A timeout is not proof that a remote write failed. Use idempotency keys and reconcile ambiguous outcomes before retrying writes. Backpressure limits queued work rather than letting demand grow without bound.

Figure: concurrent requests pass through a semaphore with a timeout — a slow request is cancelled, never left hanging.

```mermaid
graph LR
    A["Requests"] --> B["Semaphore"]
    B --> C["Run up to N"]
    C --> D["Timeout?"]
    D -->|"no"| E["Collect result"]
    D -->|"yes"| F["Cancel task"]
    F --> G["Reconcile before retry"]
    E --> H["Ordered results"]
```

## 2. Walk through a concrete example

A retrieval agent must fetch independent records. Launch coroutines but guard each request with a semaphore. Await all results in input order. Use a fake asynchronous fetch to test maximum concurrency and a slow fetch to demonstrate cancellation. This small lab bounds active I/O, not total task allocation; for huge streams use a bounded queue and fixed workers.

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
