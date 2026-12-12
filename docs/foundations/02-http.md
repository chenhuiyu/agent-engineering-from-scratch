# HTTP, APIs, databases and async I/O

[中文讲义](02-http.zh-CN.md)

## Request and response

An HTTP request combines a method, target URL, headers and optional body. A response has a status, headers and optional body. TLS protects transport; it does not decide whether a user may read another user's order. Authentication establishes identity; authorization decides permitted actions. A bearer token belongs in an authorization header, never in source code or logs.

```http
GET /orders?limit=2 HTTP/1.1
Host: example.invalid
Accept: application/json
```

The fictional endpoint might respond with `{"items":[{"id":"A100"}],"next_cursor":"opaque-7"}`. The server chooses the continuation token. The client sends it back unchanged.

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

## Retries and deadlines

Retry transient failures, not every exception. A request timeout is a local observation; the server may still have completed a write. A safe retry of a write requires a server-side deduplication contract or reconciliation. Exponential backoff with jitter reduces synchronized retry storms. Bound attempts and total elapsed time.

```python
# An illustrative delay schedule, not a complete HTTP client.
import random
rng = random.Random(42)
delays = [rng.uniform(0, min(8, 0.25 * 2**i)) for i in range(5)]
```

## Async and concurrency

Coroutines suspend at await points. A semaphore bounds in-flight requests; a queue bounds pending work. `asyncio.gather` preserves input order in results, not completion order. Use a monotonic clock for elapsed time. Timeouts should include an end-to-end budget, not just independent request limits. For a service that allows 10 QPS, a concurrency limit alone does not enforce QPS.

Example: ten independent requests each take 100 ms. Sequential latency is roughly 1000 ms; concurrency five gives two waves and roughly 200 ms, ignoring scheduling, queueing and provider limits. These are illustrative calculations, not measurements.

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

## Practice

Implement a fake paginated endpoint and client. Add a transient 429 case, repeated cursor, empty page and a slow response. Measure maximum active calls. Design a POST refund request with an idempotency key and explain why the server must enforce it.

Read [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110), [Python asyncio](https://docs.python.org/3/library/asyncio.html) and [sqlite3](https://docs.python.org/3/library/sqlite3.html).
