# Bounded queues and backpressure

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L4 · 60–120 min**

## 1. Theory, mathematics and trade-offs

Little’s Law L=λW relates average in-flight work to throughput and residence time in a stable system. An unbounded queue turns overload into memory growth and latency. Use bounded admission, fixed workers, cancellation and explicit rejection. This lab runs a finite iterable with a bounded asyncio queue; it is not a broker.

Figure: when the queue grows past its limit, the system sheds load — new work is refused rather than piling up without bound.

```mermaid
graph TD
    A["Work arrives"] --> B["Queue depth"]
    B --> C["Over limit?"]
    C -->|"no"| D["Accept work"]
    C -->|"yes"| E["Shed load"]
    E --> F["Reject or delay"]
    D --> G["Worker processes"]
    G --> B
```

## 2. Worked engineering example

With 3 workers and queue capacity 2, active jobs never exceed 3 and waiting jobs never exceed 2.

## 3. Hands-on implementation contract

Implement async process(items,fn,workers=3,capacity=2): return results in input order; use bounded queue, propagate failures and cancel remaining work.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 38-backpressure --exercise
```

## 4. Advanced assignment

Measure queue wait separately from service time, add deadline-based rejection and per-tenant fairness.

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://docs.python.org/3/library/asyncio-queue.html
