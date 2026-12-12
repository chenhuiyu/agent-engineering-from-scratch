# HTTP, APIs and cursor pagination

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/02-http-pagination/notebook.ipynb)

[中文讲义](README.zh-CN.md) · [Previous lesson](../01-python-data/) · [Course home](../../README.md) · [Next lesson](../03-async-resilience/)

**Level:** Foundation · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/02-http.md)

## 1. Learn the foundations

HTTP separates a method, URL, headers, body and response status. GET generally retrieves data; a write may have side effects. 401 means authentication is required, 403 means forbidden, 429 means rate-limited, and 5xx means a server-side failure. APIs often paginate: offset pagination asks for a position; cursor pagination follows an opaque continuation token issued by the server. Treat a cursor as opaque. An empty page need not mean the end if a next cursor exists. Retries need a bounded budget and writes need explicit idempotency.

Figure: follow the cursor page by page — an empty page is not the end, and a repeated cursor stops the walk.

![HTTP, APIs and cursor pagination — diagram](../../docs/diagrams/localized/02-http-pagination.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Fetch page"] --> B["Cursor present?"]
    B -->|"no"| C["Done"]
    B -->|"yes"| D["Cursor seen before?"]
    D -->|"yes"| E["Stop, repeated cursor"]
    D -->|"no"| F["Dedupe records"]
    F --> G["Fetch next page"]
    G --> B
```
</details>

## 2. Walk through a concrete example

Imagine a ticket-search tool with three pages. Starting with cursor None, fetch a page, append its items, and stop only when next_cursor is None. Record visited cursors so a faulty API cannot loop forever. A page cap prevents unbounded work even if the API keeps issuing unique cursors. In real HTTP, a client also needs timeout, authentication, error mapping and a policy for Retry-After.

Figure: 401 means authenticate, 403 means do not retry, 429 means honor Retry-After, and 5xx means retry within a bounded budget.

![HTTP status codes: what each one means — diagram](../../docs/diagrams/localized/02-http-pagination-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["HTTP response"] --> B["Status code"]
    B -->|"401"| C["Auth required: add credentials"]
    B -->|"403"| D["Forbidden: do not retry"]
    B -->|"429"| E["Rate limited: honor Retry-After"]
    B -->|"5xx"| F["Server failure: bounded retry"]
    B -->|"2xx"| G["Success: read body"]
    E --> H["Backoff with a bounded budget"]
    F --> H
```
</details>

## 3. Read and run the example

The reference implementation is in [solution.py](solution.py). Read it line by line and predict the output for the examples in [test_lab.py](test_lab.py) before running them.

```bash
# From the repository root
python -m unittest discover -s lessons/02-http-pagination -p 'test_lab.py' -v
```

## 4. Hands-on lab

Implement collect(fetch, max_pages=100). fetch(cursor) returns (items, next_cursor). Follow empty pages, reject cycles and fail when the page limit is exhausted.

1. Open [exercise.py](exercise.py). Implement the contract without copying the reference solution.
2. Run the same acceptance tests against your work:

```bash
python scripts/check.py 02-http-pagination --exercise
```

3. Add at least two negative or boundary cases to the tests. Compare your approach with the reference only after attempting the lab.

## 5. Stretch assignment

Build a mock transport that returns 429 twice, then succeeds; inject a sleep function so retry tests do not wait. Explain stable ordering and duplicate records under concurrent writes.

Figure: offset pagination can jump to any page but is unstable under concurrent writes; cursor pagination is stable and opaque but strictly sequential.

![Offset vs cursor pagination — diagram](../../docs/diagrams/localized/02-http-pagination-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Offset pagination"] --> B["Jump to any page"]
    A --> C["Unstable under concurrent writes"]
    A --> D["Duplicates or gaps possible"]
    E["Cursor pagination"] --> F["Opaque server token"]
    E --> G["Stable order"]
    E --> H["Sequential only"]
    I["Lesson rule"] --> J["Treat cursor as opaque"]
    I --> K["Empty page is not the end"]
```
</details>

## 6. Check your understanding

- Explain the core mechanism without using a framework name. Draw the input, state, output and failure path.
- Which assumption does this toy implementation make that would break at production scale?
- How would you measure correctness, latency and failure recovery? Give one concrete test case for each.

## 7. Further study (primary references where possible)

- [MDN HTTP overview](https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview)
- [GitHub API pagination](https://docs.github.com/en/rest/using-the-rest-api/using-pagination-in-the-rest-api)
- [HTTP semantics RFC 9110](https://www.rfc-editor.org/rfc/rfc9110)

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Advanced engineering analysis

Cursor traversal is sequential because the next cursor depends on the last response. O(p+n) time and O(p+n) memory for p pages and n results. Offset pagination is easier to jump to arbitrary pages; stable cursor ordering requires server-side semantics, not merely encoding an offset.

## Run it

Two ways to run this lesson: locally with `python scripts/check.py 02-http-pagination` from the repository root, or click the **Open in Colab** badge at the top to run the interactive notebook in your browser — no setup needed. The notebook charts pages fetched vs records collected over time and the exponential-backoff retry schedule.

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

An HTTP API is a contract between programs, not a database cursor implementation. A page is a bounded response; a continuation token may be opaque and may exist even when no records are returned. Position-based offsets change when earlier records are inserted or removed. Keyset continuation can be stable relative to an order but does not freeze concurrent mutations. Distinguish retrying a read from retrying an effectful write.

### Predict before revealing the answer

**Question:** First page [10,20], then insert 5 at the front of [10,20,30,40]. What does offset=2 return, and what does keyset >20 return?

<details><summary>Worked answer</summary>

Offset returns [20,30], duplicating 20. Keyset returns [30,40], missing the late 5 relative to the final collection. Snapshot isolation would read the original four IDs. Cursor cycles require a set of seen tokens and a hard page limit; an empty page with a new token is not terminal.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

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

</details>

```bash
python scripts/check.py 02-http-pagination
python scripts/check.py 02-http-pagination --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Use virtual time for two 429 responses followed by success. Parse valid Retry-After, wait at most the remaining global deadline, then retry the same cursor. 401/403 require separate credential/permission handling; do not loop blindly. Record attempts, page IDs, duplicate IDs and missing original/final IDs separately. Reconcile incremental updates using stable IDs and overlap, not an assumed page count.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
