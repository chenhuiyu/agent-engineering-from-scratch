# Pagination: why the next page is not always page 2

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Foundation · **Suggested time:** 2–4 hours with the exercises · **Prerequisites:** Lesson 01, especially lists, dictionaries, and sets

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working collector and a concrete sense of what can go wrong with a paginated API. Second pass: Sections 5–8, then run the research experiment in [research.py](research.py) and change one variable at a time. The arithmetic in Section 7 is the reason the engineering in Sections 4 and 5 exists. Read them in that order and the formulas will feel earned rather than imposed.

<!-- book-navigation:start -->

## Chapter map

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A list that does not sit still](#chapter-section-1)
- [2. Six words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the collector](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The experiment: three strategies, one fixture](#chapter-section-6)
- [7. The arithmetic of shifting indices](#chapter-section-7)
- [8. Cost, order, and what a snapshot charges](#chapter-section-8)
- [9. Five misunderstandings](#chapter-section-9)

**Practice and mastery**

- [10. Worked exercises with full solutions](#chapter-section-10)
- [11. Summary and next step](#chapter-section-11)

<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A list that does not sit still

Imagine you run a small online shop. A customer asks for a list of all their orders. There are four of them, numbered 10, 20, 30, and 40. A program fetches them two at a time, because the API returns at most two records per response. The first page is `[10, 20]`. The second page should be `[30, 40]`. Simple enough.

Now imagine that while your program is reading, a new order arrives — order 5 — and it is inserted at the front of the list. Your program asks for the second page. It asks for it the way a beginner would: "give me the records starting at position 2."

The list is now `[5, 10, 20, 30, 40]`, so position 2 is 20. The second page comes back as `[20, 30]`. You already have 20 from the first page, so you have read it twice. And 40, the last record, is now sitting at position 4 — past the end of the page you just fetched. If you stop after two pages, you will never see it at all.

This is the whole chapter in miniature. **A page is not a fixed slice of a fixed list.** The list can change while you are reading it, and the way you ask for the next page decides whether you see duplicates, gaps, or both. The question is not how to fetch a page. The question is how to ask for the *next* page in a way that stays correct while the world moves underneath you.

That question matters far beyond shop orders. An agent that reads a ticket queue, a mailbox, a search index, or a database table is almost always reading through a paginated API. If its pagination is wrong, it will process the same ticket twice, or skip a message entirely, and it will do so silently. No error is raised. The results simply look complete when they are not. This chapter is about making that silent failure loud — or, better, impossible.

<a name="chapter-section-2"></a>

## 2. Six words that do all the work

Before any code, there are six words. Learn them properly and the rest of the chapter is variations on a theme. Rush past them and every later section will feel mysterious.

### page

A page is one bounded response from an API: a small list of records plus, usually, a signal about whether more records exist. The bound is the page size. A page is a response, not a chapter of a book. Nothing guarantees that the next page continues exactly where this one stopped.

### offset

An offset is a position: "start at record number N." Offset pagination asks for a position in an ordered list. It is easy to understand and easy to jump to an arbitrary page, because any position can be named directly.

### cursor

A cursor is an opaque continuation token issued by the server. It says "continue from here," where "here" is defined by the server, not by you. You must not parse it, construct it, or assume what it contains. Treat it as a sealed envelope: hand it back and let the server open it.

### keyset

A keyset is a cursor built from the data itself: "give me records after key K," where K is the last key you saw, such as a timestamp or an ID. It is a cursor you can read, but it still points forward only. It cannot see records that arrive behind its boundary.

### snapshot

A snapshot is a frozen view of the data as it stood at one moment in time. Reading from a snapshot means later insertions and deletions cannot move anything you are about to read. A snapshot trades freshness for consistency: you see the world as it was, not as it is.

### idempotency

An operation is idempotent when repeating it has the same effect as doing it once. Reading is naturally idempotent. Writing is not, unless the API gives you a stable operation ID that lets the server recognize a repeat. Pagination is a read, so this chapter can rely on idempotency — but the moment your agent acts on what it read, the distinction returns, and Lesson 13 takes it up.

Notice what is missing from these definitions. There is no mention of a particular API, a particular framework, or a particular database. That is deliberate. Pagination is a contract idea, not a product idea. You can understand all of it with a four-element list standing in for a server, no network, no account, no API key. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: **a page number is not a cursor.** Page 2 is a position in a list that may have shifted. A cursor is a bookmark the server issued for the exact place you stopped. Confusing the two is the single most common pagination mistake, and Section 7 shows the arithmetic of why it fails.

![Duplicate records](../../docs/diagrams/textbook/02-concept.svg)

**Figure 2.1.** A cursor is an opaque continuation contract, not a page number.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a single collection go through three different strategies. The list starts as `[10, 20, 30, 40]`. The page size is 2. After the first page is fetched, a new record, 5, is inserted at the front. The list is now `[5, 10, 20, 30, 40]`. Here is what each strategy collects.

![Duplicate records](../../docs/diagrams/textbook/02-worked.svg)

**Figure 2.2.** Insert 5 after fetching [10,20]; offset shifts, keyset cannot see behind its boundary.

Walk through the offset strategy slowly, because every later section refers back to this trace.

The first request asks for offset 0, page size 2. The list is `[10, 20, 30, 40]`, so the first page is `[10, 20]`. The collector advances its offset by the number of records received: offset becomes 2.

Then 5 is inserted at the front. The list is now `[5, 10, 20, 30, 40]`.

The second request asks for offset 2. But position 2 in the new list is 20, not 30. The page comes back as `[20, 30]`. The collector has now seen 20 twice, and it advances its offset to 4.

The third request asks for offset 4. Position 4 in the new list is 40. The page is `[40]`. The collector advances its offset to 5.

The fourth request asks for offset 5. Nothing is left. The page is empty, and the collector stops.

| Request | Offset asked | List at the time | Page returned | Collected so far |
|---:|---:|---|---:|---|
| 1 | 0 | [10, 20, 30, 40] | [10, 20] | [10, 20] |
| 2 | 2 | [5, 10, 20, 30, 40] | [20, 30] | [10, 20, 20, 30] |
| 3 | 4 | [5, 10, 20, 30, 40] | [40] | [10, 20, 20, 30, 40] |
| 4 | 5 | [5, 10, 20, 30, 40] | [ ] | [10, 20, 20, 30, 40] |

Three things in this table deserve attention.

First, **the duplicate is not a bug in the API.** The API answered each request correctly. Offset 2 in the new list genuinely is 20. The fault is in the assumption that a position means the same thing across two requests. It does not, once anything is inserted before it.

Second, **the collector needed four requests, not two.** The duplicate consumed a slot on the second page, so the walk took an extra round trip to reach the end. On a large list with frequent insertions, offset pagination can take many more requests than the page count suggests — and each request is latency and, on a metered API, money.

Third, **record 5 is missing from the final collection.** It arrived after the collector had already passed position 0, and no later offset ever points back to it. The offset walk is blind to anything inserted behind its current position. The final list `[10, 20, 20, 30, 40]` contains one duplicate and one omission, and nothing in the responses says so. If the collector had not been counting, it would have reported success.

Now the keyset strategy on the same fixture. The first request asks for records after no key — the beginning — and receives `[10, 20]`. The cursor becomes the last key seen: 20. Then 5 is inserted at the front. The second request asks for records after 20 and receives `[30, 40]`.

The cursor becomes 40. The third request asks for records after 40 and receives nothing. The walk stops after three requests with `[10, 20, 30, 40]`: no duplicates, but 5 is still missing. The keyset cannot see behind its boundary either — it just fails cleanly instead of duplicating.

The snapshot strategy reads the original four records as they stood before the insertion: `[10, 20, 30, 40]`, in three requests, no duplicates. It also misses 5, but it misses 5 honestly: the snapshot was taken before 5 existed, so 5 was never part of the collection it promised. **A snapshot does not promise the latest data. It promises a consistent view of one moment.** That is a different promise, and for many tasks it is the right one.

<a name="chapter-section-4"></a>

## 4. Building the collector

Here is the complete collector. It is eleven lines long, and you should read every one of them, because there is nothing else hiding behind it — no framework, no hidden state, no magic.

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

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`cursor, seen, out = None, set(), []` creates the state. Three parts. The cursor is where the walk stands: `None` means "the beginning." The `seen` set records every cursor already visited, so a faulty server cannot send the walk in circles. The `out` list accumulates the records. Everything the collector knows lives here, and nothing else does.

`for _ in range(max_pages)` bounds the number of pages. The walk runs at most `max_pages` times, even if the server keeps issuing new cursors forever. This is the budget, expressed as code. Without this line, a server that issues a fresh cursor on every response would keep the collector walking forever. Budgets are not an optimization. They are the only thing standing between a collector and an infinite bill.

`if cursor in seen: raise RuntimeError("cursor cycle")` is the cycle guard. Before fetching, the collector checks whether it has already visited this cursor. A server that returns the same cursor twice — because of a bug, or because two different requests mapped to the same continuation — would otherwise loop forever, fetching the same page again and again. The guard turns that silent loop into a loud error. Note the order: the check happens *before* the fetch, so a repeated cursor costs no request at all.

`seen.add(cursor)` records the current cursor before fetching. The first cursor is `None`, and it is recorded like any other. That matters: a server that returns `None` as a next cursor on the second page would otherwise look like a fresh start rather than a cycle.

`items, cursor = fetch(cursor)` is the only line that touches the outside world. It hands the cursor to the server and receives two things back: a list of records, and the next cursor. The unpacking is the contract: `fetch` must return exactly that pair. If it returns something else, the unpacking fails loudly, which is the correct behavior for a violated contract.

`out.extend(items)` appends the records. It appends them unconditionally — even if the page is empty, in which case it appends nothing, and even if the records duplicate ones already seen. **This collector does not deduplicate.** Deduplication is a separate concern, and Section 5 explains why the collector refuses to hide duplicates: a duplicate is evidence that the ordering shifted, and silently dropping it would destroy the evidence.

`if cursor is None: return out` is the only normal exit. The walk ends when the server says there is no next page — by returning `None` as the next cursor. Notice what does *not* end the walk: an empty page. An empty `items` list with a non-`None` cursor means "no records on this page, but there are more pages."

The collector keeps going. That is the single most commonly violated rule in pagination code, and the lab tests it directly: the test fixture has pages `{None: ([1], "a"), "a": ([], "b"), "b": ([2], None)}`, and the correct result is `[1, 2]`, not `[1]`.

If the loop runs out of iterations without a `None` cursor, the last line raises `RuntimeError("page limit")`. Read that line as an ethical statement, not just an error. The collector refuses to pretend. It does not return a partial list labeled complete. It reports that the page budget is gone and the collection is unfinished. A system that fails honestly is worth more than a system that succeeds by lying.

### Trying it with a toy server

A server does not have to be a network service. During learning, a dictionary is better than a server, because you can see exactly what it will do. Here is the smallest possible one — the same fixture the lab tests use:

```python
pages = {None: ([1], "a"), "a": ([], "b"), "b": ([2], None)}
assert collect(pages.__getitem__) == [1, 2]
```

Trace it by hand before you run it. The first call fetches cursor `None` and gets `([1], "a")`. The cursor becomes `"a"`. The second call fetches `"a"` and gets `([], "b")`: an empty page, but the cursor is `"b"`, not `None`, so the walk continues. The third call fetches `"b"` and gets `([2], None)`. The cursor is `None`, so the walk returns `[1, 2]`. Three fetches, two records, one empty page in the middle — and the empty page did not end the walk.

The cycle guard is testable the same way. A server that always returns the same cursor must raise:

```python
with self.assertRaises(RuntimeError):
    collect(lambda c: ([], "a"))
```

The first fetch uses cursor `None` and receives cursor `"a"`. The second fetch uses `"a"` and receives `"a"` again — but before fetching, the guard sees `"a"` in `seen` and raises. One wasted fetch, zero infinite loops.

And the page limit: the same three-page fixture with `max_pages=1` must raise, because one fetch is not enough to reach the `None` cursor:

```python
with self.assertRaises(RuntimeError):
    collect(pages.__getitem__, 1)
```

The assertions are not decoration. They are the contract, written as checks. When you write your own implementation in [exercise.py](exercise.py), these are the kinds of checks that will tell you whether it works. Run them with `python scripts/check.py 02-http-pagination --exercise`.

### What this code is not

This is not a production HTTP client. There is no timeout, no authentication, no retry, no handling of status codes. This is not a database query — there is no SQL, no index, no transaction. And this is not a framework — there is no configuration file, no plugin system, no hidden behavior.

That spareness is the point. When you later use a real paginated API, it will do many things at once: authenticate, retry failures, honor rate limits, parse headers. Each of those features will be easier to understand because you have already seen the eleven lines underneath. Clients add convenience. They do not change the walk.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A collector that only works when the server behaves is a demo. The interesting part of the design is the failure exits, because a runtime meets far more broken servers in production than clean ones. There are five failure families, and each has a different correct response.

**Cursor cycles.** A faulty server can return a cursor the collector has already visited. Without the `seen` set, the walk would fetch the same page forever. With it, the walk raises loudly on the second visit. Note what the guard does *not* do: it does not skip the repeated page and continue. A repeated cursor means the server's continuation contract is broken, and continuing on a broken contract is how silent duplicates are born. Stop, report, and let a human or a reconciliation step decide.

**Empty pages.** An empty page with a live cursor is not the end. It is a page that happens to contain no records — a filtered view, a deleted batch, a shard that is momentarily empty. The collector keeps walking. The opposite mistake is just as common: treating a non-empty page as proof that more pages exist. Only the cursor decides. **The cursor is the end signal. The page contents are not.**

**Page limits.** A server that issues a fresh cursor on every response will never return `None`. The `max_pages` budget is the only thing that stops the walk, and it stops it with an error rather than a partial result. The default of 100 is a teaching value. In production, set it from the size of the collection you expect: if you expect at most 20 pages, a limit of 25 catches a runaway walk early while leaving room for a few empty pages.

**HTTP failures.** The toy `fetch` in this chapter never fails. A real one does, and the status code decides the response:

- **401** means authentication is required. Add credentials and retry the same cursor. Do not walk on without them.
- **403** means forbidden. Do not retry. The caller is not allowed to read this collection, and retrying will not change that.
- **429** means rate-limited. Honor the `Retry-After` header when the server sends one, back off, and retry the *same* cursor — never advance past a page you have not received.
- **5xx** means a server-side failure. Retry within a bounded budget, with backoff, on the same cursor.

The common thread: **a retry replays the same cursor.** Advancing the cursor after a failed fetch is how records get skipped. A failed page is a page you have not seen, and the walk must not pretend otherwise.

![On 429, retry the same cursor](../../docs/diagrams/textbook/02-retry-same-cursor.svg)

**Figure 2.3.** On a 429 the server holds up a stop hand; wait out Retry-After, then retry with the same cursor. Marching on to the next bookmark after a failure skips records.

**Concurrent writes.** This is the failure Section 3 demonstrated, and it is the only one that produces no error at all. Insertions before the current offset cause duplicates; deletions before the current offset cause gaps. The collector cannot detect either from the responses alone. That is why Section 6 measures them explicitly, and why Section 7 derives the arithmetic: if you cannot see the failure, you must at least be able to predict it.

> **Common mistake.** Deduplicating the collected records and calling the result complete. Deduplication removes the duplicate, but it cannot recover the record that was skipped. In the Section 3 trace, deduplicating `[10, 20, 20, 30, 40]` gives `[10, 20, 30, 40]` — which looks perfect and is still missing 5. A duplicate is a symptom. Treating the symptom hides the disease. Record duplicates and omissions as separate measurements, reconcile against a stable source, and never let a clean-looking list stand in for a verified one.

<a name="chapter-section-6"></a>

## 6. The experiment: three strategies, one fixture

The research code in [research.py](research.py) runs all three strategies against the same fixture: the list `[10, 20, 30, 40]`, page size 2, record 5 inserted at the front after the first page. Each cell is a real run of the code, not a prediction.

| Strategy | Items collected | Duplicates | Missing vs. original | Missing vs. final | Requests |
|---|---:|---:|---:|---:|---:|
| Offset | [10, 20, 20, 30, 40] | 1 | none | [5] | 4 |
| Keyset | [10, 20, 30, 40] | 0 | none | [5] | 3 |
| Snapshot | [10, 20, 30, 40] | 0 | none | [5] | 3 |

Read the table column by column, because each column measures a different promise.

The **duplicates** column measures whether the strategy re-reads a record. Offset reads 20 twice. Keyset and snapshot read each record once. The duplicate is not a cosmetic flaw: on a metered API it is a wasted record, and in an agent that acts on what it reads — sending an email, charging a card — it can be a repeated side effect.

The **missing vs. original** column asks whether the strategy lost any record that existed when the walk started. All three strategies score zero here. Nothing that was present at the start is lost by any of them.

The **missing vs. final** column asks a harder question: whether the strategy collected every record that exists when the walk ends. All three miss 5. That is the honest limit of the fixture: 5 arrived after the walk had already passed the front of the list. No forward-only walk can see behind itself.

The difference is what each strategy *promises*. The snapshot promises the original four, and it delivers exactly those four. The offset and keyset walks promise the current list, and they deliver something short of it without saying so.

The **requests** column measures cost. Offset needs 4 requests because the duplicate consumed a page slot. Keyset and snapshot need 3. On this tiny fixture the difference is one request. On a million-record list with steady insertions, the offset walk can need substantially more requests than the page count suggests, because every duplicate displaces a fresh record by one page.

![Duplicate records](../../docs/diagrams/textbook/02-quantitative.svg)

**Figure 2.4.** Exact duplicate counts from the deterministic list fixture; no database timings.

Two cautions before you generalize from this table. First, the fixture inserts exactly one record, once, at the front. Real systems insert and delete continuously, at arbitrary positions, while the walk runs. The numbers here establish the mechanism — offset duplicates, keyset misses behind its boundary — not the magnitude you will see in production. Second, the snapshot in [research.py](research.py) is a frozen Python list, not a database snapshot. A real snapshot costs the server work: holding a consistent view while writes continue. Section 8 prices that cost.

<a name="chapter-section-7"></a>

## 7. The arithmetic of shifting indices

The experiment shows *that* offset pagination duplicates. This section shows *how much*, and why the amount is exactly predictable.

Suppose the walk has fetched up to offset $o$, where $o$ is the position the next request will ask for. Between two requests, $k$ records are inserted before position $o$, where $k$ is the number of records inserted ahead of the walk. Every record at or after the old position $o$ shifts right by $k$ places, so the record that used to sit at position $o$ now sits at position $o + k$.

But the next request still asks for position $o$, which now holds the record that used to sit at position $o - k$. The walk re-reads records it has already seen.

Work it out for the fixture: $o = 2$ after the first page, and $k = 1$ record inserted at the front. The next request asks for position 2, which now holds 20 — the last record of the page just fetched. One duplicate. Now insert $k = 2$ records instead, and the next page repeats the last two records of the previous page: `[10, 20]` comes back again.

The general rule, verified by running the walk: **when $k$ records are inserted before the current offset, the next page repeats the last $k$ records of the previous page**, as long as $k$ does not exceed the page size. Each inserted record buys exactly one duplicate.

Deletions shift the other way, and they are worse, because they are invisible. Delete one record before the current offset, and every later record shifts left by one place. The next request asks for position $o$, which now holds the record that used to sit at position $o + 1$.

The record that used to sit at position $o$ is skipped forever. Verified on the fixture: fetch `[10, 20]`, delete 10, and the walk collects `[10, 20, 40]` — record 30 is never seen, and no response says so. **An insertion announces itself with a duplicate. A deletion leaves no trace at all.**

The keyset strategy has different arithmetic. A keyset query asks for records with a key greater than the last key seen. Call that boundary key $K$, where $K$ is the largest key returned so far. Any record whose key is less than or equal to $K$ is invisible to every future request, no matter when it arrives.

Record 5 has key 5, the boundary is $K = 20$, and $5 \leq 20$, so 5 can never be returned. The keyset walk is stable *forward* of its boundary and blind *behind* it. That is a precise, checkable property — and it tells you exactly when keyset pagination is safe: when records only ever arrive with keys greater than the keys already seen, for example an append-only log ordered by time.

Tied keys break the simple version. If two records share the same timestamp, "after timestamp $T$" is ambiguous: the second record with timestamp $T$ may or may not be returned, depending on the server. The standard fix is a compound key — order by $(timestamp, id)$, where $timestamp$ is the event time and $id$ is a unique record identifier that breaks ties deterministically.

A compound key also explains the cost: seeking to a keyset position is a lookup in an ordered index, which costs $O(\log N)$, where $N$ is the total number of records in the ordered set and $O(\log N)$ means the cost grows with the logarithm of $N$ rather than with $N$ itself.

Offset pagination, by contrast, must skip $o$ records to reach position $o$, which costs $O(o)$ — linear in the position, not logarithmic. On a million-record list, jumping to page 50,000 by offset is slow in a way that jumping by keyset is not. That is the one genuine advantage of offsets: they can jump to an arbitrary page, and keysets cannot.

![Snapshot versus live list](../../docs/diagrams/textbook/02-snapshot-photo.svg)

**Figure 2.5.** A snapshot freezes the list at one moment — 10, 20, 30 — while hands keep adding 5 and crossing out 20 and 30 on the live list beside it.

<a name="chapter-section-8"></a>

## 8. Cost, order, and what a snapshot charges

A cursor walk is sequential, and that is a structural fact, not an implementation detail. The next cursor depends on the last response, so page 3 cannot be fetched until page 2 has returned. There is no way to parallelize a cursor walk across pages. The total work is $O(p + n)$, where $p$ is the number of pages fetched and $n$ is the number of records collected: each page costs one request, and each record costs one append.

The memory is also $O(p + n)$ in the reference implementation, because it keeps the `seen` set of $p$ cursors and the `out` list of $n$ records. For a full collection, $n$ dominates; for a walk over many empty pages, $p$ dominates.

An offset walk can jump to an arbitrary page, because any position can be named directly. That is its only structural advantage, and it is a real one: a user interface with "go to page 50" needs offsets, or a server-side count it can trust. But the jump is only cheap when the server can seek to position $o$ efficiently, and the walk is only correct when nothing moves underneath it.

In practice, "go to page 50" interfaces accept small inconsistencies — a record appearing twice across two page loads — that an agent processing every record exactly once cannot accept.

A snapshot costs the server work that the other strategies do not. Holding a consistent view while writes continue means the server must retain old versions of changed records, or block writers, or copy the data. The price is paid in storage, in write latency, or in staleness: the snapshot is correct as of the moment it was taken, and it gets older with every second the walk runs. **Choose the strategy by the promise you need.** If the task needs every record exactly once and the data changes while you read, a snapshot is the only strategy whose promise matches.

If the task needs the latest data and can tolerate missing a record that arrives late, a keyset walk is cheaper. If the task needs random access to arbitrary pages and can tolerate duplicates, offsets are fine. There is no strategy that is best in general — only a strategy whose guarantee matches the task's requirement.

<a name="chapter-section-9"></a>

## 9. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real correctness.

> **Misunderstanding 1 — "Page 2 is the next page."** No. Page 2 is a position, and positions shift when records are inserted or deleted before them. The next page is whatever the server's continuation token points to. A page number names a place in a list that may have moved; a cursor names the place you actually stopped.

> **Misunderstanding 2 — "An empty page means the end."** No. An empty page with a live cursor means this page has no records and there are more pages. Only a `None` cursor ends the walk. Stopping on an empty page silently drops everything after it.

> **Misunderstanding 3 — "Deduplication fixes offset pagination."** No. Deduplication removes the duplicate, but it cannot recover the record that was skipped. In the Section 3 trace, deduplicating `[10, 20, 20, 30, 40]` gives a clean-looking `[10, 20, 30, 40]` that is still missing 5. A duplicate is a symptom; the disease is a shifted position.

> **Misunderstanding 4 — "A cursor is just an encoded offset."** No. A cursor is an opaque token whose meaning belongs to the server. Some servers do encode an offset inside it, and those cursors inherit every weakness of offsets. Others encode a key, a snapshot identifier, or a shard position. You cannot tell by looking, and you must not try. Treat it as opaque or lose the guarantee.

> **Misunderstanding 5 — "Retrying a failed page is safe as long as you retry quickly."** No. Retrying is safe only if you retry the *same* cursor. A retry that advances the cursor skips the page that failed. Speed is irrelevant; the cursor is what makes the retry correct. A fast wrong retry is still wrong.

<a name="chapter-section-10"></a>

## 10. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a walk by hand before trusting it.

### Q1 · Beginner: the empty page

**Question.** A server returns pages `{None: ([1], "a"), "a": ([], "b"), "b": ([2], None)}`. What does `collect` return, and why does the empty middle page not end the walk?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The first fetch uses cursor `None` and returns `([1], "a")`. The cursor becomes `"a"`. The second fetch returns `([], "b")`: no records, but the cursor is `"b"`, not `None`. The walk continues because only a `None` cursor ends it. The third fetch returns `([2], None)`, the cursor is `None`, and the walk returns `[1, 2]`.

**Answer.** `[1, 2]`. An empty page is not a termination signal; only a `None` cursor is.

**What this teaches.** The termination condition is a property of the cursor, not of the page contents. Any code that stops on an empty page will silently drop every record after the first empty page it meets.

</details>

### Q2 · Calculation: duplicates from an insertion

**Question.** A walk fetches pages of size 2 from `[10, 20, 30, 40]`. After the first page, two records are inserted at the front. How many duplicates does the offset walk produce, and which records are they?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** After the first page the offset is $o = 2$, and $k = 2$ records are inserted before it. The next request asks for position 2, which now holds the record that used to sit at position $o - k = 0$, namely 10. The page returns `[10, 20]` — both records of the previous page, repeated. That is $k = 2$ duplicates, and the walk then continues from offset 4.

**Answer.** Two duplicates: 10 and 20, the last $k = 2$ records of the previous page.

**What this teaches.** The duplicate count equals the insertion count, as long as the insertions happen before the current offset and $k$ does not exceed the page size. It is predictable arithmetic, not random corruption — which is why it can be measured and tested.

</details>

### Q3 · Coding: implement and test the guards

**Question.** Write tests for the cycle guard, the page limit, and the empty-page rule.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing "this must not happen" is a server double that behaves badly on purpose. A server that always returns the same cursor must raise, and a server with three pages must raise when the budget is one. The empty-page fixture from Q1 must return both records.

```python
pages = {None: ([1], "a"), "a": ([], "b"), "b": ([2], None)}
assert collect(pages.__getitem__) == [1, 2]
with self.assertRaises(RuntimeError):
    collect(lambda c: ([], "a"))
with self.assertRaises(RuntimeError):
    collect(pages.__getitem__, 1)
```

Trace the second assertion: the first fetch uses cursor `None` and receives cursor `"a"`. The second fetch would use `"a"`, but the guard sees `"a"` in `seen` first and raises `RuntimeError("cursor cycle")` before any second fetch happens. The third assertion: one fetch returns `([1], "a")`, the cursor is not `None`, the loop ends, and the last line raises `RuntimeError("page limit")`.

**Answer.** The three assertions above, matching the lab tests in [test_lab.py](test_lab.py).

**What this teaches.** Negative tests are as important as positive ones. The cycle test proves the guard fires before a wasted fetch; the page-limit test proves the budget works even when the server is behaving perfectly. A collector that only stops on errors is not bounded; it is lucky.

</details>

### Q4 · Intermediate: retry policy

**Question.** A paginated read hits a 429 on the second page, then succeeds. Design the retry: which cursor do you replay, what do you honor, and what do you never do?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Retry the *same* cursor that failed — the cursor that produced the second page — never the next one. Parse the `Retry-After` header when present and wait that long; otherwise back off exponentially within a bounded total budget. Count the retry against the page budget, so a server that returns 429 forever still terminates.

Never advance the cursor after a failure, never treat a 429 as the end of the collection, and never retry a 403: forbidden means forbidden, and retrying it is wasted work that can look like an attack. Log the attempt, the cursor, and the status code, so a later reconciliation can tell which pages were actually received.

**What this teaches.** A retry is a replay, not a step forward. The cursor is what makes the replay correct, and the budget is what makes it terminate. Status codes are not decorations; each one names a different correct response.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that a keyset walk is better than an offset walk for a changing collection?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a task suite that covers a static list, a list with front insertions, a list with front deletions, a list with tied timestamps, a cursor cycle, and a 429 followed by success. For each case, record the expected record set, the allowed requests, and the page budget.

Run the offset walk, the keyset walk, and the snapshot walk against the same fixtures and the same budgets. Report duplicates, omissions against both the original and the final collection, and request counts separately — never a single aggregate score, because a duplicate and an omission are different failures with different consequences.

For the tied-timestamp case, use a compound key $(timestamp, id)$ and show that the walk collects each record exactly once, where $timestamp$ is the event time and $id$ is the unique record identifier. For the snapshot case, report the server-side cost of holding the view, not just the client-side request count.

**Limits.** A frozen list fixture establishes mechanism behavior, not production performance. A real server has variable latency, concurrent writers at arbitrary positions, and cursors that expire. Production requires reconciliation against a stable source — record IDs and overlap, not an assumed page count — and online measurement of duplicates and omissions per walk. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-11"></a>

## 11. Summary and next step

The chapter in six sentences.

A page is a bounded response, not a fixed slice of a fixed list, and the list can change while you are reading it. An offset names a position that shifts; a cursor names the place you stopped; a keyset points forward from the last key you saw; a snapshot freezes one moment and promises only that moment.

The collector ends on a `None` cursor, never on an empty page, and it guards against cycles with a `seen` set and against runaway servers with a page budget. Insertions before the current offset duplicate records — one duplicate per inserted record — and deletions before it skip records silently, which is why deduplication can never recover a complete collection.

A keyset walk is stable forward of its boundary and blind behind it, and a compound key $(timestamp, id)$ fixes tied timestamps, where $timestamp$ is the event time and $id$ is the unique record identifier. And the strategy you choose is the promise you need: exact-once collection demands a snapshot, latest data with tolerance for late arrivals takes a keyset, and random access to arbitrary pages takes offsets with their duplicates accepted.

**Self-check.** Can you explain why page 2 is not always the next page, without naming a framework? Can you trace the Section 3 fixture by hand and say exactly which record is duplicated and which is missing? Can you write a test that fails if the collector stops on an empty page?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 02-http-pagination --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into stable compound keys, snapshot isolation, and a layered research experiment. Lesson 03 turns to the other half of reading from a network: what happens when a request fails partway, and how a bounded retry keeps the walk honest.
