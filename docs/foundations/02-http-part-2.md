# HTTP, APIs, databases and async I/O (Part 2 of 3)

[中文讲义](02-http-part-2.zh-CN.md)

Part 2 of 3. [← Part 1](02-http.md) · [Foundations index](README.md)

## Retries and deadlines

Retry transient failures, not every exception. A request timeout is a local observation; the server may still have completed a write. A safe retry of a write requires a server-side deduplication contract or reconciliation. Exponential backoff with jitter reduces synchronized retry storms. Bound attempts and total elapsed time.

```python
# An illustrative delay schedule, not a complete HTTP client.
import random
rng = random.Random(42)
delays = [rng.uniform(0, min(8, 0.25 * 2**i)) for i in range(5)]
```

### Worked example: what a retry schedule actually waits

That snippet is full-jitter exponential backoff: attempt `i` waits a uniform random amount between 0 and `min(8, 0.25 × 2^i)` seconds. The caps are 0.25, 0.5, 1, 2 and 4 seconds, which sum to 7.75 s of worst-case waiting across 5 retries; with seed 42 the actual draws are 0.16, 0.01, 0.28, 0.45 and 2.95 s, totalling 3.84 s. Two numbers follow from that. First, the *worst case* matters more than the average: with a per-request timeout of 2 s, five attempts can take 5 × 2 s of request time plus 7.75 s of backoff, about 17.75 s end to end — so a retry policy without an overall deadline can turn a 2-second operation into an 18-second one, and the deadline is what bounds it. Second, jitter is what makes the average survivable: if 100 clients all retry at exactly 0.25, 0.5, 1, 2 and 4 s, their retries arrive in five synchronized waves of 100 requests; with full jitter the same 500 retries spread across the same window, and the peak load on the recovering server drops by roughly the number of waves. [Lesson 20](../../lessons/20-retry/README.md) practices tuning these numbers.
![the retry schedule: caps 0.25/0.5/1/2/4 s sum to 7.75 s of backoff, so five 2 s attempts can take 17.75 s end to end.](../diagrams/mermaid/foundations-02-http-part-2-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Attempt 1, timeout 2 s"] --> B["Backoff cap 0.25 s<br/>seed 42 drew 0.16 s"]
    B --> C["Attempt 2, timeout 2 s"] --> D["Backoff cap 0.5 s<br/>drew 0.01 s"]
    D --> E["Attempt 3, timeout 2 s"] --> F["Backoff cap 1 s<br/>drew 0.28 s"]
    F --> G["Attempt 4, timeout 2 s"] --> H["Backoff cap 2 s<br/>drew 0.45 s"]
    H --> I["Attempt 5, timeout 2 s"] --> J["Backoff cap 4 s<br/>drew 2.95 s"]
    J --> K["Worst case: 5 x 2 s + 7.75 s<br/>= 17.75 s end to end<br/>actual draws total 3.84 s"]
    K --> L["A retry policy without<br/>an overall deadline turns<br/>a 2 s operation into 18 s"]
```
</details>

*Figure 2: the retry schedule: caps 0.25/0.5/1/2/4 s sum to 7.75 s of backoff, so five 2 s attempts can take 17.75 s end to end.*


### The timeout that does not tell you what happened

A timeout is not a failure — it is an absence of information. Consider `POST /refunds` with a 2-second timeout. The request reaches the server at t = 0.1 s, the refund is written at t = 0.5 s, and the response is lost on the way back; at t = 2 s the client sees a timeout and knows nothing. Retrying blindly creates a second refund; not retrying leaves the user unsure whether the refund happened. There are exactly three ways out, and only one is available after the fact:

1. **Idempotency key (before):** send `Idempotency-Key: <uuid>` with the first attempt and reuse the same key on retry. The server stores the key with the result and returns the stored result for the duplicate. This is the standard answer; [Lesson 28](../../lessons/28-outbox/README.md) shows the server-side pattern.
2. **Reconciliation (after):** query the refund status by a client-generated reference and act on what the server says actually happened.
3. **Accept the ambiguity (never for money):** record the outcome as unknown and surface it to a human. Acceptable for a log line, not for a charge.

The rule: a write whose outcome is unknown must never be retried without a key, and must never be reported as failed. It is *unknown*.

```python
import uuid

def refund(client, order_id, amount_cents):
    key = str(uuid.uuid4())  # one key per logical refund, reused across retries
    return client.post("/refunds",
                       json={"order_id": order_id, "amount_cents": amount_cents},
                       headers={"Idempotency-Key": key})
```

## Async and concurrency

Coroutines suspend at await points. A semaphore bounds in-flight requests; a queue bounds pending work. `asyncio.gather` preserves input order in results, not completion order. Use a monotonic clock for elapsed time. Timeouts should include an end-to-end budget, not just independent request limits. For a service that allows 10 QPS, a concurrency limit alone does not enforce QPS.

Example: ten independent requests each take 100 ms. Sequential latency is roughly 1000 ms; concurrency five gives two waves and roughly 200 ms, ignoring scheduling, queueing and provider limits. These are illustrative calculations, not measurements.

![one request's lifecycle — success, retryable failure, and the timeout branch that must reconcile instead of retrying.](../diagrams/mermaid/foundations-02-http-part-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Start request"] --> B["Send HTTP request"]
    B --> C{"Response received?"}
    C -- "Yes, 2xx" --> D["Return result"]
    C -- "Yes, 429 / 5xx" --> E{"Retries left and\nwithin deadline?"}
    E -- Yes --> F["Wait backoff + jitter"]
    F --> B
    E -- No --> G["Fail with last status"]
    C -- "Timeout" --> H["Outcome unknown:\ndo NOT retry blindly"]
    H --> I["Reconcile by idempotency key\nor reference lookup"]
```
</details>

*Figure 1: one request's lifecycle — success, retryable failure, and the timeout branch that must reconcile instead of retrying.*

### Worked example: Little's Law and what a semaphore really limits

Little's Law says the average number of requests in flight equals arrival rate × average latency: L = λW. If a service allows 10 requests per second and each request takes 0.2 s, the system holds on average 10 × 0.2 = 2 requests in flight. At 100 QPS with 0.5 s latency, that is 50 in flight — a semaphore of 10 would throttle you to 10 / 0.5 = 20 QPS, far below the allowance, while a semaphore of 50 would just fit. The semaphore bounds *concurrency*, not *rate*: with a semaphore of 5 and 200 ms latency, the maximum throughput is 5 / 0.2 = 25 requests per second, no matter what the service allows — and with 20 ms latency the same semaphore allows 250 QPS, which can blow past a 10 QPS limit ten times over. So a concurrency limit and a rate limit are two different instruments: the semaphore protects your own resources (sockets, memory), and a token bucket or a fixed inter-request delay enforces the provider's QPS. Use both, and compute the numbers before choosing either. [Lesson 03](../../lessons/03-async-resilience/README.md) practices measuring the actual in-flight count rather than assuming it.
![a semaphore bounds concurrency, not rate: semaphore 5 at 20 ms latency allows 250 QPS against a 10 QPS limit.](../diagrams/mermaid/foundations-02-http-part-2-3.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Service allows 10 QPS"] --> B["Semaphore = 5, latency 200 ms<br/>max throughput 5 / 0.2 = 25 QPS"]
    A --> C["Semaphore = 5, latency 20 ms<br/>max throughput 5 / 0.02 = 250 QPS"]
    C --> D["250 QPS blows past the<br/>10 QPS limit 25x over"]
    B --> E["Semaphore bounds concurrency,<br/>not rate"]
    E --> F["Token bucket or fixed delay<br/>enforces the provider QPS<br/>e.g. 1 request per 100 ms"]
    F --> G["Use both: semaphore protects<br/>your sockets, bucket protects<br/>the provider"]
    A --> H["Little's Law: L = rate x latency<br/>10 QPS x 0.2 s = 2 in flight<br/>100 QPS x 0.5 s = 50 in flight"]
```
</details>

*Figure 3: a semaphore bounds concurrency, not rate: semaphore 5 at 20 ms latency allows 250 QPS against a 10 QPS limit.*


```python
import asyncio, time

async def fetch_all(urls, limit=5):
    sem = asyncio.Semaphore(limit)
    async def one(url):
        async with sem:
            await asyncio.sleep(0.1)  # stand-in for a real request
            return url
    start = time.monotonic()
    results = await asyncio.gather(*(one(u) for u in urls))
    elapsed = time.monotonic() - start
    return results, elapsed

# 10 requests, 100 ms each, concurrency 5 -> ~0.2 s, not ~1.0 s.
```

Two `asyncio` details that bite: `asyncio.gather` returns results in *input* order, so a slow first request delays nothing but the result list still lines up with the input list — use `asyncio.as_completed` when you want to process results as they finish; and a timeout must be measured with `time.monotonic()`, because the wall clock can jump backwards (NTP correction, daylight saving) and a `time.time()`-based deadline can then wait forever or expire instantly.

---

← [Previous: Part 1](02-http.md) · [Foundations index](README.md) · [Next: Part 3](02-http-part-3.md) →
