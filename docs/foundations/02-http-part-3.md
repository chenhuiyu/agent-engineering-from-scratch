# HTTP, APIs, databases and async I/O (Part 3 of 3)

[中文讲义](02-http-part-3.zh-CN.md)

Part 3 of 3. [← Part 2](02-http-part-2.md) · [Foundations index](README.md)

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
![index lookup on 1,000,000 orders: a scan averages 500,000 rows, a B-tree index about 20 comparisons, paid for on every write.](../diagrams/mermaid/foundations-02-http-part-3-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Table: 1,000,000 orders"] --> B["Find one order by ID<br/>no index: scan about 500,000 rows<br/>on average"]
    A --> C["With B-tree index:<br/>about log2(1,000,000)<br/>= 20 comparisons"]
    C --> D["Price of the index:<br/>paid on every write"]
    D --> E["5 indexes = about 6 writes<br/>per insert"]
    E --> F["16-byte ID x 1M rows<br/>= about 16 MB per index"]
    F --> G["Index only the columns<br/>you filter or join on"]
```
</details>

*Figure 1: index lookup on 1,000,000 orders: a scan averages 500,000 rows, a B-tree index about 20 comparisons, paid for on every write.*


A transaction makes several writes atomic: either all of them commit or none do. The agent-relevant rule is scope: a database transaction covers the database, not the world. Recording "refund issued" in SQLite and then calling the payment API is not atomic — if the process dies between the two, the database and the payment provider disagree, and no transaction can fix that. The pattern that does fix it is the outbox: write the intent ("refund order A100") and the record in one transaction, then let a separate worker deliver the intent and mark it delivered — exactly what [Lesson 28](../../lessons/28-outbox/README.md) implements. And the tenant rule from the query above is absolute: the `owner` in a `WHERE` clause comes from the authenticated session, never from a string the model produced. A model that can set `owner` can read anyone's orders; [Lesson 30](../../lessons/30-tenant-isolation/README.md) is built around exactly that bug.
![a transaction covers the database, not the world: the outbox writes the intent and the record in one transaction, then a worker delivers it.](../diagrams/mermaid/foundations-02-http-part-3-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Refund order A100"] --> B["One DB transaction:<br/>record the refund<br/>and write the outbox intent"]
    B --> C["Commit: both or neither"]
    C --> D["Separate worker reads the outbox<br/>and calls the payment API"]
    D --> E["Mark the intent delivered"]
    E --> F["Process dies between DB and API?<br/>Worker retries from the outbox<br/>no double refund, no lost refund"]
    G["A transaction covers the database,<br/>not the world"] --> B
```
</details>

*Figure 2: a transaction covers the database, not the world: the outbox writes the intent and the record in one transaction, then a worker delivers it.*


### Connection pools and backpressure

A connection pool is a semaphore for the database: with a pool of 10 connections and 50 concurrent requests, 40 requests wait for a connection. If each query takes 200 ms, the pool serves 10 / 0.2 = 50 queries per second, and a request arriving at the back of a 40-deep queue waits about 40 / 10 × 0.2 = 0.8 s before its query even starts — latency the query itself never sees. When the pool is exhausted the correct response is to wait briefly, fail fast with a clear error, or shed load — never to open an unbounded number of new connections, because each connection costs the database memory and file descriptors, and an unbounded pool turns a slow database into a crashed one. Size the pool from Little's Law (rate × latency), set a wait timeout on checkout, and log pool wait time as its own metric.
![the connection pool: 10 connections and 50 concurrent requests leave 40 waiting, about 0.8 s at the back of the queue.](../diagrams/mermaid/foundations-02-http-part-3-3.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Pool: 10 connections<br/>50 concurrent requests"] --> B["10 requests run queries<br/>40 wait for a connection"]
    B --> C["Each query 200 ms<br/>pool serves 10 / 0.2<br/>= 50 queries per second"]
    C --> D["Request at the back of the queue<br/>waits about 40 / 10 x 0.2<br/>= 0.8 s before its query starts"]
    D --> E["Fix: size the pool from<br/>rate x latency, set a checkout<br/>timeout, fail fast"]
    E --> F["Never open unbounded<br/>connections: each costs the DB<br/>memory and file descriptors"]
    F --> G["Log pool wait time separately<br/>from query time"]
```
</details>

*Figure 3: the connection pool: 10 connections and 50 concurrent requests leave 40 waiting, about 0.8 s at the back of the queue.*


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

---

← [Previous: Part 2](02-http-part-2.md) · [Foundations index](README.md)
