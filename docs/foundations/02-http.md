# HTTP, APIs, databases and async I/O

[中文讲义](02-http.zh-CN.md)

## In this reading

- [Part 1: What this is and why it matters; Request and response; Offset versus cursor pagination](02-http.md)
- [Part 2: Retries and deadlines; Async and concurrency](02-http-part-2.md)
- [Part 3: Database basics; Common failure modes; Practice](02-http-part-3.md)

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
![status class decides the retry policy: never retry 400/403, retry 429 only after Retry-After, retry 5xx with backoff.](../diagrams/mermaid/foundations-02-http-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Request: method + URL<br/>+ headers + body"] --> B["Response: status<br/>+ headers + body"]
    B --> C{"Status class?"}
    C -- "2xx success" --> D["200 OK, 201 Created<br/>204 No Content"]
    C -- "4xx client error" --> E["400 / 403: never retry<br/>the request itself is wrong"]
    C -- "429 rate-limited" --> F["Retry only after<br/>the Retry-After delay"]
    C -- "5xx server error" --> G["Retry with<br/>exponential backoff"]
    E --> H["401 = identity unknown<br/>403 = known, answer is no<br/>retrying 403 can lock the account"]
```
</details>

*Figure 1: status class decides the retry policy: never retry 400/403, retry 429 only after Retry-After, retry 5xx with backoff.*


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
![offset drift on 100 orders: inserts duplicate items 18-20, deletes silently skip items 21-23, and the client sees 97 of 100 with no error.](../diagrams/mermaid/foundations-02-http-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["100 orders, 10 per page<br/>pages 1-2 read: items 1-20"] --> B["3 new orders inserted<br/>at the top"]
    B --> C["offset=20 now returns<br/>old positions 18-27"]
    C --> D["Items 18, 19, 20 read twice<br/>order totals double-counted"]
    A --> E["3 orders deleted<br/>from the top"]
    E --> F["offset=20 now returns<br/>old positions 24-33"]
    F --> G["Items 21, 22, 23 never returned<br/>client believes it has 97 of 100<br/>no error anywhere"]
    D --> H["Inserts cause duplicates<br/>Deletes cause silent omissions<br/>only deletes lose data"]
    G --> H
```
</details>

*Figure 2: offset drift on 100 orders: inserts duplicate items 18-20, deletes silently skip items 21-23, and the client sees 97 of 100 with no error.*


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
![the collector's four defenses: a seen set of IDs, a visited set of cursors, a page budget of 50, and a time cap.](../diagrams/mermaid/foundations-02-http-3.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["collect_pages(fetch, max_pages=50)"] --> B{"Cursor in visited set?"}
    B -- Yes --> C["Fail loudly<br/>ValueError: cursor repeated"]
    B -- No --> D["Add cursor to visited"]
    D --> E["For each item:<br/>id in seen set?"]
    E -- Yes --> F["Skip the duplicate"]
    E -- No --> G["Add id to seen, append item"]
    F --> H{"next_cursor is None?"}
    G --> H
    H -- Yes --> I["Return all items"]
    H -- No --> J{"Pages used up?"}
    J -- Yes --> K["TimeoutError:<br/>pagination exceeded 50 pages"]
    J -- No --> B
```
</details>

*Figure 3: the collector's four defenses: a seen set of IDs, a visited set of cursors, a page budget of 50, and a time cap.*


---

[Foundations index](README.md) · [Next: Part 2](02-http-part-2.md) →
