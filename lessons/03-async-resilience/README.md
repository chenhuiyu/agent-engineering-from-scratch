# 03. Async I/O, bounded concurrency and recovery

[中文](README.zh-CN.md) · [Course home](../../README.md) · [Previous](../02-http-pagination/README.md) · [Next](../04-llm-foundations/README.md)

**Foundation · 90–120 minutes · Python 3.11+**

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/03-async-resilience/notebook.ipynb)

> A retrieval agent must call ten independent APIs, each waiting about 200 ms. How can we overlap waiting without overwhelming the service?

| Learning goals | What you build |
|---|---|
| Coroutines, event loop, await | A first asynchronous program |
| Concurrency limits, queues, backpressure | A bounded concurrent client |
| Timeouts, cancellation, ambiguous effects | Failure tests |
| Complexity versus latency | A controlled experiment |

**Jump to:** [Intuition](#intuition) · [Async basics](#async) · [Capacity](#capacity) · [Implementation](#implementation) · [Failures](#failure) · [Exercises](#practice) · [Advanced](#advanced)

---

<a name="intuition"></a>
## 1. Why does a program spend time waiting?

Imagine querying an order, a shipping record and a return policy in sequence. Each request travels over a network.

Even when CPU work is small, the thread may wait hundreds of milliseconds for another service. This is I/O waiting rather than substantial computation.

### 1.1 Serial and concurrent timelines

Six independent requests each wait 200 ms. Ignore overhead for now.

| Schedule | 0–200ms | 200–400ms | 400–600ms | Ideal total |
|---|---|---|---|---|
| Serial | A | B | C | 1200ms (then D,E,F) |
| Concurrency 2 | A,B | C,D | E,F | 600ms |
| Concurrency 6 | A–F | Done | Done | 200ms |

Overlapping I/O waits can reduce completion time. Unbounded concurrency can instead overload remote services and local resources.

**Concurrency** means multiple tasks make progress during overlapping periods. **Parallelism** means computation occurs simultaneously. A single-thread event loop can overlap I/O without automatically providing CPU parallelism.

<a name="async"></a>
## 2. From ordinary functions to coroutines

### 2.1 Ordinary functions

```python
def double(x):
    return x * 2

print(double(3))  # 6
```

A normal function executes its body and returns a value.

### 2.2 Async functions

```python
async def double(x):
    return x * 2

coro = double(3)
# coro is a coroutine object, not the integer 6
coro.close()
```

Calling an async def function creates a coroutine object. Await it or schedule it in an event loop to execute it.

```python
import asyncio

async def fetch(x):
    await asyncio.sleep(0.1)
    return x * 2

async def main():
    result = await asyncio.gather(fetch(1), fetch(2), fetch(3))
    print(result)

asyncio.run(main())
```

asyncio.run manages an event loop; gather advances several awaitables and collects results in input order.

### 2.3 What does await accomplish?

An await may suspend the current coroutine, allowing other tasks to run. When the awaited operation completes, the event loop can resume it.

Not every await yields: an already-completed awaitable may return immediately.

| Operation | Event-loop behavior |
|---|---|
| await asyncio.sleep(1) | Other tasks can progress |
| time.sleep(1) | Blocks the current thread and possibly the loop |
| Long CPU-bound Python loop | Occupies the thread until it yields or finishes |

For blocking I/O, consider asyncio.to_thread. CPU workloads may need processes, native kernels or other parallel execution according to the workload.

<a name="capacity"></a>
## 3. More concurrency is not always better

### 3.1 Semaphores limit simultaneous operations

A semaphore owns a finite number of permits. At limit=3, at most three operations hold permits; a fourth waits.

![Requests, semaphore, timeout and termination](../../docs/diagrams/localized/03-async-resilience.svg)

**Figure 3.1.** A semaphore bounds active requests. Local cancellation cannot undo a remote effect.

### 3.2 Develop mathematical intuition

For n independent requests of identical duration t and a concurrency cap c, ignoring contention and scheduling overhead:

$$T_{ideal}=\left\lceil\frac{n}{c}\right\rceil t$$

With n=10, t=0.2 seconds and c=3, four ideal batches take 0.8 seconds.

| c | Ideal batches | Ideal time |
|---:|---:|---:|
| 1 | 10 | 2.0s |
| 2 | 5 | 1.0s |
| 3 | 4 | 0.8s |
| 5 | 2 | 0.4s |
| 10 | 1 | 0.2s |

Real requests have different durations and need not finish in discrete batches. This is an analytical illustration, not a measured service result.

### 3.3 Why do we also need backpressure?

Creating a million Task objects and making them wait on a semaphore still consumes memory for those objects.

![Active I/O versus bounded admission](../../docs/diagrams/localized/03-async-resilience-3.svg)

**Figure 3.2.** A semaphore limits active operations. A bounded queue and fixed workers additionally control waiting work.

When consumers cannot keep up, producers must slow down or reject excess load. This is backpressure.

<a name="implementation"></a>
## 4. Implement bounded fetch_all

### 4.1 Specify the contract

**Input:** items, async fetch, concurrency limit and per-operation timeout.

**Output:** results in input order.

**Failure:** reject invalid limits; if an operation fails or times out, clean up outstanding tasks and propagate the failure.

### 4.2 Complete reference implementation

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

This is the actual [solution.py](solution.py).

### 4.3 Three critical pieces

**Semaphore.** async with sem acquires a permit on entry and releases it on exit, including exceptional exit.

**wait_for.** The per-operation timeout starts after the permit is obtained. It excludes semaphore queueing time and is not a global deadline.

**gather.** Returns results in input order rather than completion order. When one task raises, gather normally propagates the exception but does not guarantee cancellation of all other tasks.

### 4.4 Why finally matters

The finally block runs during ordinary and exceptional exits. It cancels unfinished tasks, then awaits their cancellation or cleanup.

![One fetch_all execution and cleanup](../../docs/diagrams/localized/03-async-resilience-2.svg)

**Figure 3.3.** Admission, execution, collection and exceptional cleanup are separate stages.

Cancellation is cooperative. If a coroutine delays cleanup, wait_for may take longer than its configured timeout while awaiting cancellation.

> [!IMPORTANT]
> Cancelling a Python Task controls local execution, not a remote transaction. A TimeoutError is not proof that a write did not happen.

<a name="failure"></a>
## 5. Recovery: when to retry, when to stop

### 5.1 Classify failures

| Error | Typical response |
|---|---|
| Invalid arguments | Fail and correct input |
| 401/403 | Resolve authentication or authorization |
| Transient network failure | Retry safe operations within budget |
| 429 | Honor retry hints and limits |
| Write timeout | Check operation status, reconcile or escalate |

### 5.2 Timeout versus deadline

A one-second operation timeout after ten seconds in the semaphore queue can still yield an eleven-second wait.

Use an absolute deadline:

$$remaining = deadline - now$$

Recompute the remaining budget before each stage. Admission, backoff and I/O consume the same budget.

### 5.3 Retries amplify load

If attempts independently fail with fixed probability p and there are at most R additional retries, expected attempts are

$$E[N]=1+p+p^2+\cdots+p^R$$

At p=0.5 and R=2, E[N]=1.75. During overload, failures are often correlated and retries may change p, invalidating the simple model.

<a name="practice"></a>
## 6. Practice with worked answers

Implement [exercise.py](exercise.py), then run:

```bash
python scripts/check.py 03-async-resilience --exercise
python scripts/check.py 03-async-resilience
```

### Exercise 1 · Ideal latency

Twelve equal I/O requests each take 150ms. At concurrency five, what is the ideal total?

<details>
<summary>Reveal answer</summary>

ceil(12/5)=3 batches, giving 450ms. The final batch contains two requests. Scheduling, connection pools, contention and uneven duration affect real performance.

</details>

### Exercise 2 · Why not completion order?

A takes 300ms and B takes 50ms. What ordering does gather(A,B) return?

<details>
<summary>Reveal answer</summary>

[A result, B result]. asyncio.as_completed can enable earlier processing, but input identifiers must then be tracked separately.

</details>

### Exercise 3 · Measure maximum active concurrency

Create a fake fetch demonstrating that limit=2 never permits more than two active calls.

<details>
<summary>Reveal runnable reference</summary>

```python
import asyncio
from solution import fetch_all

async def check():
    active = peak = 0

    async def fetch(x):
        nonlocal active, peak
        active += 1
        peak = max(peak, active)
        try:
            await asyncio.sleep(0.01)
            return x * 2
        finally:
            active -= 1

    assert await fetch_all(range(8), fetch, limit=2) == list(range(0, 16, 2))
    assert peak == 2
    assert active == 0

asyncio.run(check())
```

Run from the lesson directory. finally decrements the active count on cancellation as well. The repository has a similar test; this snippet additionally checks the final active count.

</details>

### Exercise 4 · Recognize ambiguous effects

A refund commits remotely, but its response is lost. The client times out. Is it safe to retry immediately?

<details>
<summary>Reveal answer</summary>

A timeout alone cannot establish retry safety. Reuse a stable idempotency key bound to the logical operation, or query authoritative status. If neither is supported, report UNKNOWN_EFFECT and reconcile. Semaphores and local cancellation cannot guarantee exactly-once external effects.

</details>

<a name="advanced"></a>
## 7. Advanced: fixed workers and a bounded queue

### 7.1 Replace a million tasks with fixed workers

A producer emits jobs into a bounded queue. When it fills, await queue.put waits for space. Workers take another job only when they finish the current one.

### 7.2 Research exercise and reference implementation

Implement bounded_map, preserving input order while limiting waiting work.

<details>
<summary>Reveal complete reference code</summary>

```python
import asyncio

async def bounded_map(items, fetch, limit=3, queue_size=6):
    if limit < 1 or queue_size < 1:
        raise ValueError("invalid limits")
    queue = asyncio.Queue(maxsize=queue_size)
    result = []

    async def producer():
        for i, item in enumerate(items):
            result.append(None)
            await queue.put((i, item))
        for _ in range(limit):
            await queue.put(None)

    async def worker():
        while True:
            job = await queue.get()
            try:
                if job is None:
                    return
                i, item = job
                result[i] = await fetch(item)
            finally:
                queue.task_done()

    async with asyncio.TaskGroup() as group:
        group.create_task(producer())
        for _ in range(limit):
            group.create_task(worker())
    return result
```

TaskGroup cancels sibling tasks when a child fails and propagates errors. This version has fixed workers and one producer, but retains all outputs, so memory is not entirely independent of input size. It omits per-call timeouts and a shared deadline. This teaching extension is not yet in the automated tests.

</details>

### 7.3 Design a fair experiment

| Control | Comparison |
|---|---|
| Fixed durations, inputs and seed | Serial, unbounded, semaphore, fixed workers |
| Fixed service quota | Active calls and queue depth |
| Injected slow and failed calls | p50/p95, timeouts, cleanup |
| Large input stream | Task count, peak queue and memory |

If asyncio.sleep models network latency, report simulation results rather than measured production service performance.

### Chapter checklist

- [ ] Distinguish concurrency, parallelism and blocking I/O.
- [ ] Explain semaphore versus bounded queue.
- [ ] Explain gather ordering and failure behavior.
- [ ] Distinguish a per-call timeout from a shared deadline.
- [ ] Run the lab and add a cancellation or timeout test.

**Further reading:** [Deep dive](DEEP_DIVE.md) · [asyncio tasks](https://docs.python.org/3/library/asyncio-task.html) · [Synchronization primitives](https://docs.python.org/3/library/asyncio-sync.html) · [HTTP foundations](../../docs/foundations/02-http.md)

[Next → LLMs, tokens and structured outputs](../04-llm-foundations/README.md)
