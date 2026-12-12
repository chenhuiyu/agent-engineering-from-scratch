# HTTP, APIs, databases and async I/O

[中文讲义](02-http.zh-CN.md)

This reading accompanies lessons 2–3. It assumes you can write basic Python but not that you have called a web API or run concurrent code. Everything here is practiced in [Lesson 02](../../lessons/02-http-pagination/README.md), [Lesson 03](../../lessons/03-async-resilience/README.md) and [Lesson 20](../../lessons/20-retry/README.md); the idempotency and tenant-isolation points return in [Lesson 28](../../lessons/28-outbox/README.md) and [Lesson 30](../../lessons/30-tenant-isolation/README.md).

New to these prerequisites? Start with the companion page [HTTP basics](../basics/http-basics.md), which explains requests, URLs and status codes in plain language with tiny examples, then come back here.

## What this is and why it matters

An agent does almost nothing by itself. It reads the world through HTTP requests — to a model API, to a tool server, to a database — and every one of those calls can be slow, can fail halfway, or can succeed on the server while the client never hears about it. This reading is about making those calls behave: fetching a complete list without missing or duplicating records, retrying a failure without turning one failure into a hundred, and knowing, when a write times out, whether it happened or not.

Why it matters: the failure modes here are silent. A pagination bug does not raise an exception — it quietly returns 97 records out of 100, and the agent summarizes the wrong 97. A retry storm does not look like your bug — it looks like the provider being down, because your retries are what took it down. And a write retried after a timeout does not look like a bug at all until the customer is charged twice. The numbers in this reading are the whole point: if you can compute how long a retry schedule takes, how many requests a concurrency limit actually allows, and how many records an offset page can skip, you can reason about these failures before they happen instead of debugging them after.

## Request and response

An HTTP request combines a method, target URL, headers and optional body. A response has a status, headers and optional body. TLS protects transport; it does not decide whether a user may read another user's order. Authentication establishes identity; authorization decides permitted actions. A bearer token belongs in an authorization header, never in source code or logs.

```http
GET /orders?limit=2 HTTP/1.1
Host: example.invalid
Accept: application/json
```

The fictional endpoint might respond with `{"items":[{"id":"A100"}],"next_cursor":"opaque-7"}`. The server chooses the continuation token. The client sends it back unchanged.

### Methods, idempotency and status codes

The method states intent. `GET` reads and must not change server state; `POST` usually creates; `PUT` usually replaces a resource at a known URL; `DELETE` removes. Idempotency is a property of the *effect*, not of the response: repeating an idempotent request leaves the server in the same state it would have reached after one request, even if the second response differs (a timestamp, a "created" flag). `GET`, `PUT` and `DELETE` are idempotent by convention; `POST` is not, which is why a `POST /refunds` needs an idempotency key — the key is what makes a non-idempotent method safe to retry.

Status codes fall into classes: 2xx success (200 OK, 201 Created, 204 No Content), 3xx redirection, 4xx client error (400 bad request, 401 unauthenticated, 403 forbidden, 404 not found, 429 rate-limited), 5xx server error (500 internal error, 502/503/504 gateway and availability failures). The class decides the retry policy: never retry a 400 or 403 — the request itself is wrong and will be wrong again; retry a 429 only after the `Retry-After` delay; retry a 5xx or a network error with backoff. A 401 means "I don't know who you are" and a 403 means "I know who you are and the answer is no" — retrying a 403 with the same credentials is pointless, and escalating it to a retry loop is a common way to get an account locked.

### Headers that carry the contract

Three headers do most of the coordination work. `Authorization: Bearer <token>` carries identity; `Idempotency-Key: <uuid>` makes a write retry-safe; `Retry-After: 120` tells a throttled client exactly how long to wait, and a client that ignores it is choosing to be throttled again. Two more matter for agents: `Content-Type: application/json` says how to parse the body, and a `request-id` the client generates and sends lets both sides correlate one logical call across logs. Log the request ID, never the token.

## Offset versus cursor pagination

Offset: `GET /orders?offset=20&limit=10`. Easy to implement, but inserts and deletes between pages can shift records. Cursor: `GET /orders?cursor=opaque-7&limit=10`. It can represent a stable sort position or a snapshot; guarantees depend on the API. A cursor is not necessarily a numeric ID. An empty page with a next cursor is not necessarily terminal.

| Failure | Expected client behavior |
|---|---|
| Missing next cursor | Stop if the contract defines absence as end |
| Repeated cursor | Fail visibly instead of looping |
| New cursor forever | Stop at a page/deadline budget |
| 429 rate limit | Honor Retry-After when supported; cap retries |
| Expired cursor | Restart or surface error according to API contract |
| Duplicate records | Deduplicate by stable ID if required; record that choice |

### Worked example: what offset drift costs

Take a list of 100 orders, fetched 10 per page. After page 2 (items 1–20 read), 3 new orders are inserted at the top of the list. The next request, `offset=20`, now returns the items that used to sit at positions 18–27: items 18, 19 and 20 are read a second time. The client still finishes with all 100 items, but 3 of them are duplicates — and if the client sums order totals, it double-counts 3 orders. Now the opposite case: instead of inserts, 3 orders are deleted from the top before page 3. `offset=20` now returns the items that used to sit at positions 24–33, so items 21, 22 and 23 are never returned at all. The client finishes believing it has 97 orders out of 100, with no error anywhere. That is the asymmetry to remember: inserts cause duplicates, deletes cause silent omissions, and only deletes lose data. A cursor pinned to a stable sort key (for example, "everything created before timestamp T, ordered by ID") does not drift, because the position is defined by the data, not by a count that shifts underneath it.

The collector's defenses are cheap and mechanical: keep a `seen` set of IDs and count duplicates; keep a `visited` set of cursors and fail loudly on a repeat; cap total pages (for 100 items at 10 per page the honest count is 10, so a budget of 50 pages leaves room for empty pages while still bounding a runaway loop); and cap total elapsed time. [Lesson 02](../../lessons/02-http-pagination/README.md) practices all four.

```python
def collect_pages(fetch, first_cursor=None, max_pages=50):
    seen, visited, out = set(), set(), []
    cursor = first_cursor
    for _ in range(max_pages):
        page = fetch(cursor)
        if page["cursor"] in visited:
            raise ValueError(f"cursor repeated: {page['cursor']!r}")
        visited.add(page["cursor"])
        for item in page["items"]:
            if item["id"] not in seen:
                seen.add(item["id"])
                out.append(item)
        cursor = page.get("next_cursor")
        if cursor is None:
            return out
    raise TimeoutError(f"pagination exceeded {max_pages} pages")
```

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

```mermaid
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

*Figure 1: one request's lifecycle — success, retryable failure, and the timeout branch that must reconcile instead of retrying.*

### Worked example: Little's Law and what a semaphore really limits

Little's Law says the average number of requests in flight equals arrival rate × average latency: L = λW. If a service allows 10 requests per second and each request takes 0.2 s, the system holds on average 10 × 0.2 = 2 requests in flight. At 100 QPS with 0.5 s latency, that is 50 in flight — a semaphore of 10 would throttle you to 10 / 0.5 = 20 QPS, far below the allowance, while a semaphore of 50 would just fit. The semaphore bounds *concurrency*, not *rate*: with a semaphore of 5 and 200 ms latency, the maximum throughput is 5 / 0.2 = 25 requests per second, no matter what the service allows — and with 20 ms latency the same semaphore allows 250 QPS, which can blow past a 10 QPS limit ten times over. So a concurrency limit and a rate limit are two different instruments: the semaphore protects your own resources (sockets, memory), and a token bucket or a fixed inter-request delay enforces the provider's QPS. Use both, and compute the numbers before choosing either. [Lesson 03](../../lessons/03-async-resilience/README.md) practices measuring the actual in-flight count rather than assuming it.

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

## Database basics

A row is a record; a primary key uniquely identifies it. An index speeds appropriate queries at the cost of storage and update work. A transaction groups operations that must succeed or fail together. Use parameterized queries instead of interpolating untrusted strings. A user-scoped query needs the actor identity from authentication, not from a model-generated argument.

```python
import sqlite3
with sqlite3.connect(":memory:") as db:
    db.execute("CREATE TABLE orders(owner TEXT, id TEXT, PRIMARY KEY(owner,id))")
    db.execute("INSERT INTO orders VALUES (?,?)", ("alice", "A100"))
    assert db.execute("SELECT id FROM orders WHERE owner=?", ("bob",)).fetchall() == []
db.close()
```

### Indexes, transactions and the numbers behind them

An index is a second copy of one column, sorted for lookup. On a table of 1,000,000 orders, finding one order by ID without an index scans on average 500,000 rows; with a B-tree index it costs about log2(1,000,000) ≈ 20 comparisons. The price is paid on every write: each insert updates the table plus every index, so a table with 5 indexes does roughly 6 writes per insert, and each index costs storage — a 16-byte ID indexed over a million rows is ~16 MB plus overhead. Index the columns you filter or join on, and no others.

A transaction makes several writes atomic: either all of them commit or none do. The agent-relevant rule is scope: a database transaction covers the database, not the world. Recording "refund issued" in SQLite and then calling the payment API is not atomic — if the process dies between the two, the database and the payment provider disagree, and no transaction can fix that. The pattern that does fix it is the outbox: write the intent ("refund order A100") and the record in one transaction, then let a separate worker deliver the intent and mark it delivered — exactly what [Lesson 28](../../lessons/28-outbox/README.md) implements. And the tenant rule from the query above is absolute: the `owner` in a `WHERE` clause comes from the authenticated session, never from a string the model produced. A model that can set `owner` can read anyone's orders; [Lesson 30](../../lessons/30-tenant-isolation/README.md) is built around exactly that bug.

### Connection pools and backpressure

A connection pool is a semaphore for the database: with a pool of 10 connections and 50 concurrent requests, 40 requests wait for a connection. If each query takes 200 ms, the pool serves 10 / 0.2 = 50 queries per second, and a request arriving at the back of a 40-deep queue waits about 40 / 10 × 0.2 = 0.8 s before its query even starts — latency the query itself never sees. When the pool is exhausted the correct response is to wait briefly, fail fast with a clear error, or shed load — never to open an unbounded number of new connections, because each connection costs the database memory and file descriptors, and an unbounded pool turns a slow database into a crashed one. Size the pool from Little's Law (rate × latency), set a wait timeout on checkout, and log pool wait time as its own metric.

## Common failure modes

Each entry follows the same shape: symptom → root cause → how to detect → how to fix or prevent.

1. **Retry storm.**
   Symptom: a provider recovers from a 30-second outage and immediately falls over again, with request volume 5–10× normal. Root cause: every client retries on a fixed schedule with no jitter, so retries synchronize into waves. Detect: plot request rate during and after an outage; synchronized spikes at fixed intervals are the signature. Fix: exponential backoff with full jitter, a cap on attempts, and an overall deadline; add a circuit breaker that stops calling a failing dependency entirely for a cooldown period. Practiced in [Lesson 20](../../lessons/20-retry/README.md).

2. **Timeout treated as failure on a write.**
   Symptom: duplicate charges or duplicate refunds after a slow response; the client log says "failed" while the server log says "succeeded". Root cause: retrying a timed-out write without an idempotency key, or reporting an unknown outcome as a failure. Detect: reconcile — count refunds per order; any order with two refunds for one request is this bug. Fix: one idempotency key per logical operation, reused across retries; reconcile by reference before deciding the outcome is a failure.

3. **Cursor cycle: the collector that never finishes.**
   Symptom: a pagination job runs for hours, fetches the same pages repeatedly, and returns a growing list of duplicates. Root cause: the server repeats a cursor (a bug, or a cursor that expired and reset to an earlier page) and the client follows it forever. Detect: a `visited` set of cursors — a repeat is a hard failure, not a warning — plus a page budget. Fix: fail visibly on a repeated cursor, cap total pages and total time, and deduplicate by ID on the way in.

4. **Offset pagination silently skipping records.**
   Symptom: a report totals 97 orders when the database holds 100, with no error. Root cause: rows deleted between pages shift every later offset, so three records are never returned (worked example above). Detect: compare the collected count against a server-provided total when one exists; reconcile IDs against a second source. Fix: use cursor pagination on a stable sort key, or snapshot the query, and treat a missing total as a reason to reconcile, not to trust the count.

5. **Semaphore mistaken for a rate limiter.**
   Symptom: a 10 QPS provider throttles the client even though "concurrency is only 5". Root cause: at 20 ms latency a semaphore of 5 permits 250 QPS — concurrency is not rate. Detect: measure actual requests per second, not in-flight count. Fix: add a token bucket or a minimum inter-request interval (for 10 QPS, one request per 100 ms) alongside the semaphore; the semaphore protects your sockets, the bucket protects the provider.

6. **Connection-pool exhaustion.**
   Symptom: requests time out with plenty of CPU free, and latency grows linearly with load. Root cause: the pool is smaller than Little's Law requires for the offered load, so requests queue for a connection. Detect: log pool checkout wait time separately from query time; if checkout dominates, the pool is the bottleneck. Fix: size the pool from rate × latency, set a checkout timeout, and fail fast rather than queueing unboundedly.

7. **Idempotency-key collision.**
   Symptom: two different refunds return the first refund's result, and the second refund never happens. Root cause: the key was generated per *attempt* instead of per *logical operation* — or worse, a fixed key like `"refund"` was reused for every operation. Detect: log key, payload hash and result together; a key that maps to two different payloads is a collision. Fix: generate one UUID per logical operation, reuse it across retries, and have the server reject a reused key carrying a different payload instead of silently returning the stored result.

8. **Empty page mistaken for the end.**
   Symptom: collection stops early on a large dataset, returning a fraction of the records. Root cause: the client treated "this page has no items" as "there are no more pages", but the API returned an empty page with a next cursor (a filtered or eventually-consistent page). Detect: log page sizes; a run that ends on an empty page with a cursor present is suspect. Fix: only stop when the contract's end signal appears — a missing next cursor — and keep following a cursor through empty pages, within the page budget.

## Practice

1. Implement a fake paginated endpoint and client. Add a transient 429 case, repeated cursor, empty page and a slow response. Measure maximum active calls.
2. Design a POST refund request with an idempotency key and explain why the server must enforce it.
3. Reproduce the offset-drift example with a 100-item list: insert 3 items at the top between pages and count the duplicates; delete 3 and count the skipped items.
4. Compute a retry budget: per-request timeout 2 s, 5 attempts, caps 0.25/0.5/1/2/4 s — what is the worst-case total time, and what end-to-end deadline would you set?
5. Use Little's Law to size a pool: 50 QPS, 200 ms latency — how many in-flight requests, and what semaphore would you choose? What changes if latency doubles to 400 ms?
6. Write a token-bucket limiter that allows 10 QPS and show, with a counter, that a semaphore of 5 at 20 ms latency would otherwise allow ~250 QPS.
7. Simulate a timed-out write: a fake server that applies the refund but drops the response. Show that a blind retry double-charges, and that reusing one idempotency key does not.
8. Write a collector that fails loudly on a repeated cursor and stops at a page budget; test it against a fake endpoint that cycles cursors after page 3.

Read [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110), [Python asyncio](https://docs.python.org/3/library/asyncio.html) and [sqlite3](https://docs.python.org/3/library/sqlite3.html).
