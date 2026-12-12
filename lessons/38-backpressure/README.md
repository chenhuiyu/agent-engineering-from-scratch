# Bounded queues and backpressure

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L4 · 60–120 min**

## 1. Theory, mathematics and trade-offs

Little’s Law L=λW relates average in-flight work to throughput and residence time in a stable system. An unbounded queue turns overload into memory growth and latency. Use bounded admission, fixed workers, cancellation and explicit rejection. This lab runs a finite iterable with a bounded asyncio queue; it is not a broker.

Figure: when the queue grows past its limit, the system sheds load — new work is refused rather than piling up without bound.

![Bounded queues and backpressure — diagram](../../docs/diagrams/mermaid/38-backpressure.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Work arrives"] --> B["Queue depth"]
    B --> C["Over limit?"]
    C -->|"no"| D["Accept work"]
    C -->|"yes"| E["Shed load"]
    E --> F["Reject or delay"]
    D --> G["Worker processes"]
    G --> B
```
</details>

## 2. Worked engineering example

With 3 workers and queue capacity 2, active jobs never exceed 3 and waiting jobs never exceed 2.

Figure: active jobs never exceed 3, waiting jobs never exceed 2, and results return in input order.

![Three workers, capacity 2: the bounds hold](../../docs/diagrams/mermaid/38-backpressure-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["process(items, fn, workers=3, capacity=2)"] --> B["Bounded queue, capacity 2"]
    B --> C["Waiting jobs never exceed 2"]
    A --> D["3 workers"]
    D --> E["Active jobs never exceed 3"]
    C --> F["Results in input order"]
    E --> F
    F --> G["Failure: propagate, cancel remaining"]
```
</details>

## 3. Hands-on implementation contract

Implement async process(items,fn,workers=3,capacity=2): return results in input order; use bounded queue, propagate failures and cancel remaining work.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 38-backpressure --exercise
```

## 4. Advanced assignment

Measure queue wait separately from service time, add deadline-based rejection and per-tenant fairness.

Figure: with L = lambda x W, an unbounded queue turns overload into memory growth and latency explosion.

![Little's Law and the unbounded-queue failure](../../docs/diagrams/mermaid/38-backpressure-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Littles Law: L = lambda * W"] --> B["In-flight work grows with arrival rate"]
    C["Unbounded queue"] --> D["Memory growth"]
    C --> E["Latency explosion"]
    D --> F["Bounded admission + fixed workers"]
    E --> F
    F --> G["Explicit rejection, cancellation"]
```
</details>

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://docs.python.org/3/library/asyncio-queue.html

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

A bounded queue limits waiting work; a producer must slow down, block or reject when full. Backpressure protects memory and downstream capacity. Throughput measures processed work; latency includes queue wait. A bounded queue cannot eliminate overload, it makes the response explicit.

### Predict before revealing the answer

**Question:** Queue capacity3, worker stalled, five jobs arrive. How many can wait if no active job counts against queue?

<details><summary>Worked answer</summary>

Three, two must block or reject under policy. If blocked producers themselves retain unlimited request objects, memory can still grow. Bound ingress, queue and active work and propagate cancellation.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
import asyncio
async def process(items,fn,workers=3,capacity=2):
    if workers<1 or capacity<1: raise ValueError('bounds')
    q=asyncio.Queue(capacity); out={}; sentinel=object()
    async def produce():
        for i,item in enumerate(items): await q.put((i,item))
        for _ in range(workers): await q.put(sentinel)
    async def work():
        while True:
            job=await q.get()
            if job is sentinel: return
            i,item=job; out[i]=await fn(item)
    tasks=[asyncio.create_task(produce()),*[asyncio.create_task(work()) for _ in range(workers)]]
    try: await asyncio.gather(*tasks)
    finally:
        for t in tasks:
            if not t.done(): t.cancel()
        await asyncio.gather(*tasks,return_exceptions=True)
    return [out[i] for i in sorted(out)]
```

</details>

```bash
python scripts/check.py 38-backpressure
python scripts/check.py 38-backpressure --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Simulate bursts and a slow consumer; compare unbounded, block, reject and deadline-aware shedding. Track queue high-water, memory objects, goodput, rejected count and p95 queue wait. Ensure canceled queued jobs do not execute and shutdown drains or marks remaining work explicitly.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
