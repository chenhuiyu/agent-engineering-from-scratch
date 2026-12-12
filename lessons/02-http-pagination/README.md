# 02. HTTP, REST APIs and cursor pagination

[中文](README.zh-CN.md) · [Course home](../../README.md) · [Previous](../01-python-data/README.md) · [Next](../03-async-resilience/README.md)

**Foundation · 90–120 minutes · Python 3.11+**

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/02-http-pagination/notebook.ipynb)

> You are building an agent that reads all orders. The server returns at most 100 records per request. How do you collect the complete result, terminate reliably and avoid duplicating effects after a timeout?

| Learning goal | Lab |
|---|---|
| HTTP requests and responses | Interpret status codes and paginated responses |
| Offset, keyset and cursor | Derive a concurrent-insertion counterexample |
| Termination, deduplication and budgets | Implement an offline client |
| Retries, idempotency and consistency | Design fault experiments |

**Jump to:** [HTTP](#http) · [Pagination](#pagination) · [Consistency](#consistency) · [Implementation](#implementation) · [Retries](#retry) · [Exercises](#practice)

---

<a name="http"></a>
## 1. Understand one HTTP request

An agent often cannot access a database directly. Instead, its tool calls an API. A request to read two orders might look like this:

```http
GET /orders?limit=2 HTTP/1.1
Host: api.example.com
Accept: application/json
Authorization: Bearer <token>
```

This is illustrative, not a live order service.

### 1.1 Components of a request

| Component | Example | Meaning |
|---|---|---|
| Method | GET | Requested operation type |
| Path | /orders | Resource location |
| Query | limit=2 | Query parameters |
| Headers | Authorization | Authentication and metadata |
| Body | JSON | Optional request data |

The server returns a status, headers and body, for example:

```json
{
  "items": [{"id": 101}, {"id": 102}],
  "next_cursor": "opaque-token-a"
}
```

REST is an architectural style for organizing resources and interfaces; HTTP is the protocol carrying requests and responses. Not every HTTP API follows REST strictly.

### 1.2 Status codes guide recovery

![HTTP status and recovery decisions](../../docs/diagrams/localized/02-http-pagination-2.svg)

**Figure 2.1.** Different failures require different handling, not unconditional retries.

| Status | Meaning | Typical action |
|---|---|---|
| 2xx | Success | Parse the response contract |
| 401 | Missing valid authentication | Check credentials; refresh when appropriate |
| 403 | Request refused | Stop and investigate permission |
| 429 | Rate limit | Honor valid Retry-After within budget |
| 5xx | Server failure | Assess transience and retry safety |

> [!NOTE]
> These are common strategies, not universal API rules. Follow the actual service contract.

<a name="pagination"></a>
## 2. Why pagination exists

Returning a million records at once consumes network, memory and processing capacity. Pagination divides the response into bounded batches.

### 2.1 Offset: read by position

Suppose the ordered records are:

| Zero-based position | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| Order ID | 10 | 20 | 30 | 40 |

With offset=0, limit=2, the first page is [10,20]. Offset=2 yields [30,40]. This works on a static collection, but positions shift under concurrent writes.

### 2.2 Keyset: resume after a known ordering key

Remember the last ID=20. Query the first two records with ID greater than 20.

This avoids certain duplicates caused by inserts before the boundary. It does not necessarily discover new records inserted behind that boundary.

### 2.3 Cursor: a server-defined continuation

A cursor may encode an ordering key, filter, snapshot version or other state. The client stores and returns the opaque token, rather than editing or incrementing it.

![Offset versus cursor pagination](../../docs/diagrams/localized/02-http-pagination-3.svg)

**Figure 2.2.** Offset describes position; cursor semantics come from the server. A cursor alone does not imply snapshot isolation.

<a name="consistency"></a>
## 3. Work through concurrent insertion on paper

### Step 1 · Fetch the first page

Initial collection [10,20,30,40], page size two. First page [10,20].

### Step 2 · Another process inserts ID=5

| Position | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| After insertion | 5 | 10 | 20 | 30 | 40 |

### Step 3 · Compare three methods

| Method | Next page | Duplicate | Potential omission |
|---|---|---|---|
| Offset=2 | [20,30] | 20 | 5 |
| Keyset >20 | [30,40] | None | 5 |
| Original snapshot | [30,40] | None | New record outside snapshot |

First define completeness: all records at the start, or all records at the end? A changing collection makes these different requirements.

### 3.1 An experimental result: deduplication is not completeness

![Duplicate counts in three methods](../../docs/diagrams/textbook/02-quantitative.svg)

**Figure 2.3.** Deterministic list experiment from research.py. The plot counts duplicates only; zero duplicates does not establish zero omissions.

[Research textbook](TEXTBOOK.md) · [Runnable experiment](research.py) · [Research notebook](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/02-http-pagination/research.ipynb)

Reliable incremental synchronization can combine stable IDs, modification timestamps, overlapping windows and idempotent writes. Exact snapshots require a server-provided consistency contract.

<a name="implementation"></a>
## 4. Build a client that cannot loop indefinitely

### 4.1 Specify the interface

The teaching fetch(cursor) function returns (items, next_cursor).

| Condition | Action |
|---|---|
| Initial cursor None | Request first page |
| next_cursor None | Normal termination |
| Empty items, new cursor | Continue |
| Cursor repeats | Raise RuntimeError |
| Page cap reached before termination | Raise RuntimeError |

Real APIs may instead expose next URLs, has_more, or other continuation conventions.

![Cursor control flow](../../docs/diagrams/localized/02-http-pagination.svg)

**Figure 2.4.** An empty page may continue. Cycles and exhausted budgets are failures. Record deduplication in the diagram is a production extension; the basic lab appends items.

### 4.2 Trace a concrete example

```python
pages = {
    None: ([1], "a"),
    "a": ([], "b"),
    "b": ([2], None),
}
```

| Iteration | Input cursor | items | New cursor | Accumulated |
|---|---|---|---|---|
| 1 | None | [1] | a | [1] |
| 2 | a | [] | b | [1] |
| 3 | b | [2] | None | [1,2] |

The second page has no records, but b indicates continuation. Breaking when items is empty loses record 2.

### 4.3 Complete reference implementation

```python
def collect(fetch, max_pages=100):
    cursor, seen, out = None, set(), []
    for _ in range(max_pages):
        if cursor in seen:
            raise RuntimeError("cursor cycle")
        seen.add(cursor)
        items, cursor = fetch(cursor)
        out.extend(items)
        if cursor is None:
            return out
    raise RuntimeError("page limit")
```

This is the actual [solution.py](solution.py). It does not make HTTP requests itself: fetch is supplied as an argument. This is a small example of **dependency injection**, which enables offline deterministic tests.

### 4.4 Walk through the implementation

**Initialize.** cursor=None represents the first request; seen remembers previous cursors; out collects records.

**Guard the loop.** range(max_pages) bounds calls. Detect a repeated cursor before invoking fetch, then mark it visited.

**Fetch and accumulate.** fetch returns the batch and a continuation. extend adds each item to the result.

**Terminate.** Only a None continuation establishes normal completion. Falling out of the loop means the budget expired; do not report a partial result as complete.

### 4.5 Complexity and iteration versus recursion

Pagination could be expressed recursively, but a long chain consumes stack space. Iteration gives an explicit state machine and budget.

Let P be page count and N total returned records. Assuming amortized O(1) cursor hashing and excluding network latency, client processing costs O(P+N) time and O(P+N) storage. Streaming pages can reduce record buffering, though termination detection still requires state.

<a name="retry"></a>
## 5. Recover from failures reliably

### 5.1 Read and write timeouts differ

A GET timeout may mean its response was not received. Repeating a read is usually acceptable, though concurrent changes may alter the result.

A POST creating a refund may already have executed when its acknowledgment was lost. Blindly retrying can duplicate the effect.

| Operation | Before retrying |
|---|---|
| Paginated read | Is the same cursor replayable and valid? |
| Resource creation | Is there an idempotency key or receipt? |
| State mutation | Is there a concurrent revision conflict? |
| Deletion | Does the contract and authorization permit repetition? |

### 5.2 Exponential backoff

A simple capped delay schedule is

$$d_i = \min(d_{\max}, d_0 2^i)$$

For a base of 0.5 seconds and a cap of four seconds:

| Backoff index i | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| Delay / seconds | 0.5 | 1 | 2 | 4 | 4 |

Distributed clients also introduce jitter to avoid synchronized retry storms.

### 5.3 Share one deadline

A task has a five-second budget. Requests and delays already consumed 4.5 seconds. The next computed backoff is two seconds but only 0.5 seconds remain.

Check the remaining time before sleeping. A retry cap and a deadline are separate controls; a small retry cap cannot guarantee that individual calls are fast.

<a name="practice"></a>
## 6. Practice with worked answers

Implement [exercise.py](exercise.py), then run:

```bash
python scripts/check.py 02-http-pagination --exercise
python scripts/check.py 02-http-pagination
```

### Exercise 1 · Empty pages

What does the pages fixture from Section 4.2 return? What if you stop at the empty second page?

<details>
<summary>Reveal answer</summary>

The correct output is [1,2]. Stopping on empty items produces [1]. The terminal signal is next_cursor is None, not an empty batch.

</details>

### Exercise 2 · A repeated cursor

```python
pages = {
    None: ([1], "a"),
    "a": ([2], "b"),
    "b": ([3], "a"),
}
```

<details>
<summary>Reveal answer and trace</summary>

The first three requests visit None, a, b. The next cursor is a again. At the fourth iteration the seen set contains a, and RuntimeError("cursor cycle") is raised before another request. Without the set, only max_pages prevents endless duplicate collection.

</details>

### Exercise 3 · Stable ID deduplication

Records are dictionaries with an id. Preserve the order of their first appearance.

<details>
<summary>Reveal implementation</summary>

```python
def unique_by_id(items):
    seen, out = set(), []
    for item in items:
        key = item["id"]
        if key not in seen:
            seen.add(key)
            out.append(item)
    return out

assert unique_by_id([
    {"id": 1}, {"id": 2}, {"id": 1}
]) == [{"id": 1}, {"id": 2}]
```

Amortized O(N) time and O(U) space for U distinct IDs. If duplicate IDs carry different revisions, choose first or newest according to the contract. Deduplication does not recover unseen records.

</details>

### Exercise 4 · Page budget

max_pages=1, and the first page returns [1] and cursor a. Return [1] or raise?

<details>
<summary>Reveal answer</summary>

Raise RuntimeError("page limit"). The contract requires complete collection. If partial results are acceptable, change the interface to include an explicit incomplete flag and checkpoint rather than silently returning a list.

</details>

### Exercise 5 · Bounded backoff

Write a pure function accepting retry index, remaining time and a server-suggested delay. Return None when there is insufficient time for the full delay.

<details>
<summary>Reveal reference implementation</summary>

```python
def retry_delay(i, remaining, retry_after=None,
                base=0.5, cap=4.0):
    if i < 0 or remaining <= 0:
        return None
    delay = min(cap, base * (2 ** min(i, 30)))
    if retry_after is not None:
        if retry_after < 0:
            raise ValueError("negative retry-after")
        delay = max(delay, retry_after)
    return delay if delay < remaining else None

assert retry_delay(2, 5) == 2.0
assert retry_delay(2, 1) is None
assert retry_delay(0, 1, retry_after=2) is None
```

This assumes finite validated numeric inputs, does not parse HTTP dates or add jitter, and makes no network requests. Real calls also need a timeout bounded by remaining time. This extension has not yet been added to the automated tests.

</details>

## 7. Research: verify consistency rather than just speed

Run the reproducible [research.py](research.py) fixture:

```bash
python lessons/02-http-pagination/research.py
```

Compare a static list, concurrent insertion and concurrent deletion. Record duplicates, omissions relative to the initial and final collections, network calls and termination reason. Interpret against a defined consistency objective instead of one record count.

<details>
<summary>Research design reference</summary>

Build an initial list of unique IDs and fix page size. Insert or delete specified IDs after the first page. Run offset, keyset and snapshot strategies on identical initial data and mutations. Measure omissions as set differences and duplicates as total length minus unique IDs. Sweep page size and mutation position. Snapshot correctness refers to the initial collection, not the late additions.

</details>

### Chapter checklist

- [ ] Explain HTTP request fields and common response codes.
- [ ] Derive the concurrent insertion counterexample.
- [ ] Distinguish empty pages, cursor cycles and exhausted budgets.
- [ ] Distinguish read timeouts from ambiguous write effects.
- [ ] Complete the lab and add a boundary test.

**Further reading:** [Deep dive](DEEP_DIVE.md) · [MDN HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview) · [GitHub API pagination](https://docs.github.com/en/rest/using-the-rest-api/using-pagination-in-the-rest-api) · [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110)

[Next → Async I/O and bounded concurrency](../03-async-resilience/README.md)
