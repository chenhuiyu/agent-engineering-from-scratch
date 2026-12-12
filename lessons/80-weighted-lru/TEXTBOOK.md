# Weighted LRU: when entries are not all the same size

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** L4 · **Suggested time:** 90–180 min with the exercises · **Prerequisites:** Lesson 56 (prefix cache), especially caching basics

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working byte-budgeted cache and a concrete sense of what "full" really means. Second pass: Sections 5–9, then replay the experiment in Section 6 yourself and change one variable at a time.

The mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the byte accounting will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a byte budget](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the cache](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: does byte accounting actually help?](#chapter-section-6)
- [7. From code to an invariant](#chapter-section-7)
- [8. The mathematics of hit rates and eviction cost](#chapter-section-8)
- [9. The cost of remembering everything](#chapter-section-9)
- [10. Count LRU, byte LRU, and admission](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a byte budget

A cache has two bytes free and gets a five-byte value. Can counting entries tell you what to evict?

![Three-panel example: A 10-byte cache — A: 2, B: 2, C: 4 — A is oldest; C is most recent. / Insert D: 5 bytes — Evict A, then B — Evicting A alone leaves one byte short. / A value exceeds capacity — E: 11 bytes — Reject E; keep C and D.](../../docs/diagrams/textbook/80-mobile-example.svg)
**Figure 80.1.** Reject E; keep C and D.

Imagine you run an agent that keeps tool results in memory so it does not have to call the same tool twice. The cache holds at most 100 entries. That sounds like a sensible limit. Then one afternoon the agent caches a 5-megabyte web page, then a 3-megabyte image, then a dozen more large results, and the process runs out of memory and dies. The cache held fewer than 100 entries the whole time. The limit was obeyed. The process still died.

What went wrong is not mysterious once you see the arithmetic. A count limit bounds the number of entries. It says nothing about their size. One entry can be 2 bytes and the next can be 8 megabytes, and a count of 100 treats them as equals. The memory the cache actually holds is the sum of the entry sizes, and that sum is free to grow far past anything the count limit suggests.

This is the problem weighted LRU was built for. It replaces the count limit with a byte limit: the cache may hold whatever it likes, as long as the total number of bytes stays under the budget. When a new entry does not fit, the cache evicts the least recently used entries until it does. The mechanism is the same LRU idea you already know. The accounting is different, and the accounting is the whole chapter.

> **Key idea.** Count the bytes, not the entries. A cache bounded by entry count can hold far more memory than you planned; a cache bounded by bytes cannot. If you remember one sentence from this chapter, remember that one.

The rest of this chapter is the engineering that makes byte accounting safe: how the cache tracks its size, how it evicts, how it refuses entries that cannot fit, and how you tell a cache that is working from a cache that is quietly evicting everything useful.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later section will feel mysterious.

### capacity

Capacity, written $C$, is the byte budget: the largest total number of bytes the cache may hold. Here $C$ is a positive integer, and it is measured in bytes, not entries. A capacity of $C = 5$ means five bytes in total, however they are divided among entries.

### weight

The weight of an entry is the size of its value in bytes. In this chapter every value is a `bytes` object, so the weight of the entry for key $k$ is $|v_k|$, where $v_k$ is the value stored under $k$ and $|v_k|$ is its length in bytes. Here $| \cdot |$ means "length in bytes". A two-byte value has weight 2; an eight-byte value has weight 8.

### size

Size, written $S$, is the sum of the weights of the entries currently in the cache. In symbols, $S = \sum_{k} |v_k|$, where the sum runs over all keys $k$ currently stored, $v_k$ is the value stored under $k$, and $|v_k|$ is its length in bytes. The cache is legal exactly when $S \leq C$, where $C$ is the capacity. The implementation keeps $S$ as a running counter instead of recomputing the sum on every operation.

### recency

Recency is the order in which entries were last used, most recent first. A `get` makes its key the most recent. A `put` makes its key the most recent. Recency decides the eviction order: the least recently used entry is evicted first. Recency is about use, not about insertion — an old entry that was just read is safer than a new entry nobody has touched since it arrived.

### admission

Admission is the decision to accept or refuse a new entry. An entry whose weight alone exceeds the capacity, $|v| > C$, where $v$ is the value and $C$ is the capacity, can never fit — not even in an empty cache — so it is refused. Admission is a separate decision from eviction: eviction makes room for entries that fit, and admission refuses entries that cannot fit at all.

Notice what is missing from these definitions. There is no mention of a particular workload, a particular eviction policy beyond recency, or a particular value of the capacity. That is deliberate. Weighted LRU is a mechanism, not a tuning: it enforces a byte budget with recency as the eviction heuristic, and it leaves the question of which entries deserve space to the admission policy. Section 10 returns to that question, because it is where the interesting design lives.

One more distinction, because it prevents a common confusion later: **eviction removes entries that are already stored; admission refuses entries that have not been stored yet.** A cache that evicts correctly but admits blindly can still be destroyed by one large, useless entry. A cache that admits carefully but evicts wrongly can still throw away its hottest data. You need both halves, and this chapter's code has both.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a small cache go through its paces. The capacity is $C = 5$ bytes. Here $C = 5$ is the byte budget from Section 2. Work through it slowly, because every later section refers back to this trace.

Start empty. Put `a` with the two-byte value `b"aa"`. The size is now $S = 2$, and $2 \leq 5$, so the cache is legal. Put `b` with the three-byte value `b"bbb"`. The size is now $S = 2 + 3 = 5$, exactly at the budget. Still legal, with no room to spare.

Now read `a`. The `get` returns `b"aa"` and makes `a` the most recent entry. Nothing about the size changes — a read moves an entry in the recency order but adds no bytes. The order is now `b` (least recent), then `a` (most recent).

Now put `c` with the three-byte value `b"ccc"`. The new size would be $5 + 3 = 8$, which exceeds the capacity $C = 5$. The cache must evict. It removes the least recently used entry, `b`, which frees 3 bytes: $S = 5 - 3 = 2$. Now $2 + 3 = 5 \leq 5$, so `c` is stored. The final state is `a` (2 bytes) and `c` (3 bytes), size $S = 5$.

![A jar marked capacity 5 holding boxes a (2 bytes) and b (3 bytes); a hand pulls b out so a bigger box c (3 bytes) can drop in, and the jar ends exactly full](../../docs/diagrams/textbook/80-eviction-jar.svg)
**Figure 80.2.** Evicting b (3 bytes) frees exactly the room c (3 bytes) needs, so the cache ends at 2 + 3 = 5 bytes: full, not overflowing.

| Step | Operation | Cache after (least recent first) | Size $S$ | Evicted |
|---|---|---|---:|---|
| 1 | `put("a", b"aa")` | a (2) | 2 | — |
| 2 | `put("b", b"bbb")` | a (2), b (3) | 5 | — |
| 3 | `get("a")` | b (3), a (2) | 5 | — |
| 4 | `put("c", b"ccc")` | a (2), c (3) | 5 | b |

Three things in this table deserve attention.

First, **the read in step 3 is what saved `a`**. If the `get` had not happened, the order would still have been `a`, then `b`, and inserting `c` would have evicted `a` instead. Recency is earned by use, and this trace is the smallest possible demonstration of it. The test in [test_lab.py](test_lab.py) checks exactly this: after the same four steps, `get("b")` must return `None` and the size must be 5.

Second, **eviction removed exactly one entry, and it freed exactly enough bytes**. The cache evicted `b` (3 bytes) because $5 - 3 + 3 = 5$. If `c` had been 4 bytes instead, one eviction would not have been enough: $5 - 3 + 4 = 6 > 5$, and the cache would have had to evict `a` as well. Eviction is a loop, not a single step, and the code in Section 4 shows why.

Third, **the size never exceeded the capacity, not even for a moment**. The cache checked the budget before storing, not after. That ordering is the difference between a budget and a suggestion, and Section 5 shows what breaks when it is reversed.

Now the unhappy version of the same run. Try to put a six-byte value into this capacity-5 cache. Six bytes alone exceed the capacity, so no amount of eviction can make room — evicting everything leaves 5 bytes free, and 6 is still too many. The cache refuses: `put` returns `False`, and nothing changes.

The size is still 5, and `a` is still `b"aa"`. The test checks this too: the oversized put must not mutate the cache. A refusal that evicts your data on its way out is worse than no admission policy at all.

<a name="chapter-section-4"></a>

## 4. Building the cache

Here is the complete implementation. It is short, and you should read every line of it, because there is nothing else hiding behind it — no background thread, no hidden state, no magic.

```python
class Cache:
    def __init__(self,capacity):
        from collections import OrderedDict
        if type(capacity) is not int or capacity<1:raise ValueError("invalid capacity")
        self.capacity=capacity;self.size=0;self.data=OrderedDict()
    def get(self,key):
        if key not in self.data:return None
        self.data.move_to_end(key);return self.data[key]
    def put(self,key,value):
        if type(value) is not bytes:raise ValueError("bytes required")
        if len(value)>self.capacity:return False
        if key in self.data:self.size-=len(self.data.pop(key))
        while self.size+len(value)>self.capacity:
            _,old=self.data.popitem(last=False);self.size-=len(old)
        self.data[key]=value;self.size+=len(value);return True
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`__init__` takes the capacity and builds the state: `self.capacity` is the budget $C$, `self.size` is the running byte count $S$ (starting at 0), and `self.data` is an `OrderedDict` that holds the entries in recency order, least recent first. The guard clause rejects any capacity that is not a positive integer: `capacity < 1` rules out 0 and negative budgets, and `type(capacity) is not int` rules out floats like 2.5 and strings like `"5"`.

All of them raise `ValueError("invalid capacity")` before any state exists. A capacity of 0 would be a cache that can never store anything; a float capacity would make the byte arithmetic ambiguous. Both fail loudly here instead of quietly later.

`get` is two lines. If the key is absent, it returns `None` — a miss, with no side effect. If the key is present, `move_to_end(key)` makes it the most recent entry, and the value is returned. That one call is the entire recency mechanism: every hit refreshes the entry's position, which is exactly what saved `a` in Section 3. Note that a miss does not touch the order at all. Looking for something that is not there must not disturb what is there.

`put` is where the byte accounting lives, and the order of its lines is the design. First, the type check: `if type(value) is not bytes: raise ValueError("bytes required")`. The weight of an entry is `len(value)`, and that only means "bytes" when the value really is bytes. A string value would also have a length, but its length in characters is not its length in bytes, and the accounting would silently lie. The check exists so that the invariant $S = \sum |v_k|$ stays true by construction.

Second, the admission check: `if len(value) > self.capacity: return False`. This is the refusal from Section 3. It comes before any eviction, before any mutation, and it returns `False` rather than raising — because an oversized value is a normal, expected event (a caller tried to cache something too big), not a programming error. The test verifies the important half of this line: after the refusal, the cache is unchanged.

Third, the replacement handling: `if key in self.data: self.size -= len(self.data.pop(key))`. If the key is already stored, its old value is removed and its old weight is subtracted from the running size. This line is the easiest one in the file to get wrong, and Section 5 shows the failure it prevents. Without it, replacing a 3-byte value with a 1-byte value would leave the size overstated by 2 bytes forever, and the cache would start evicting entries it does not need to evict.

Fourth, the eviction loop: `while self.size + len(value) > self.capacity` removes the least recently used entry with `popitem(last=False)` and subtracts its weight, repeating until the new value fits. Two details matter. The loop condition is checked before each eviction, so it evicts exactly as many entries as needed — one in Section 3, two when the new value is larger.

And `last=False` is what makes it the *least* recently used end: `popitem` without that argument would remove the most recent entry, which is the opposite of LRU. The loop always terminates, because each iteration removes one entry and the cache holds finitely many, and because the admission check already guaranteed the value fits in an empty cache.

Finally, the store: `self.data[key] = value; self.size += len(value); return True`. The entry goes in at the most-recent end (a fresh `OrderedDict` assignment lands at the end), the size grows by exactly the new weight, and `True` reports success. After this line the invariant holds again: $S \leq C$, and $S$ equals the sum of the stored weights.

### Trying it with the Section 3 trace

Run the trace from Section 3 through the code and check that the answers match your hand computation:

```python
c = Cache(5)
c.put("a", b"aa"); c.put("b", b"bbb"); c.get("a"); c.put("c", b"ccc")
assert c.get("b") is None
assert c.size == 5
assert c.put("a", b"123456") is False
assert c.get("a") == b"aa"
```

Trace it by hand before you run it. After the first two puts the size is 5. The `get("a")` moves `a` to the most-recent end. The `put("c", b"ccc")` evicts `b`, the least recent, and stores `c`. The size is 5 again, `b` is gone, and the oversized six-byte put is refused with the cache untouched. These assertions are the contract, written as checks — they are the first test in [test_lab.py](test_lab.py). Run them with `python scripts/check.py 80-weighted-lru --exercise`.

### What this code is not

This is not a distributed cache. Nothing here handles two processes, a network, or a shared disk. This is not a concurrent cache either: two threads calling `put` at the same time can interleave between the size check and the store, and the invariant can break. And this is not a cache with a value policy — it evicts by recency alone, and it has no opinion about which entries are worth keeping. Section 10 is about that gap, and Section 9 is about what the code does not count.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A cache that only works when everything goes right is a demo. The interesting part of the design is the failure modes, because a cache meets far more awkward inputs in production than clean ones. There are five failure modes in this chapter, and one silent danger outside the code.

**Invalid capacity.** A capacity of 0, a negative capacity, a float like 2.5, or a string like `"5"` all raise `ValueError("invalid capacity")` in `__init__`. The check uses `type(capacity) is not int` rather than `isinstance`, so even `True` is rejected: `type(True)` is `bool`, not `int`, even though `bool` subclasses `int` in Python. That strictness is deliberate. A capacity must be a whole number of bytes, and anything else means the caller is confused about units. Verify it yourself: `Cache(0)`, `Cache(-1)`, `Cache(2.5)`, and `Cache("5")` each raise `ValueError`.

**Non-bytes value.** A string, a list, or an integer passed as the value raises `ValueError("bytes required")`. The danger it prevents is silent misaccounting: `len("hello")` is 5 characters, but the same text encoded as UTF-8 could be more bytes, and a value whose length is not its byte size would corrupt the invariant $S = \sum |v_k|$ from the first store onward. The cache refuses to guess what a value weighs.

**Oversized value.** A value larger than the capacity returns `False` and changes nothing. The test checks the second half: after `put("a", b"123456")` fails on a capacity-5 cache, `get("a")` still returns `b"aa"`. The failure mode this guards against is an admission check placed after eviction: a careless implementation would evict entries to make room, discover the value still does not fit, and return having destroyed useful data for nothing. Order matters. Refuse first, evict second.

**Replacement without subtracting.** Suppose `put` stored the new value for an existing key but forgot to subtract the old weight. Put `a` with 3 bytes, then replace it with 1 byte: the true size is 1, but the counter would read $3 + 1 = 4$. From then on the cache believes it is fuller than it is, evicts entries it could have kept, and can even refuse values that would fit.

The test in [test_lab.py](test_lab.py) checks exactly this: `Cache(3)`, `put("a", b"123")`, `put("a", b"1")`, and the size must be 1, not 4. One line of code — `self.size -= len(self.data.pop(key))` — is the whole defense, and it is the line most often forgotten in a fresh implementation.

**Evicting the wrong end.** `popitem(last=False)` removes the least recently used entry. `popitem()` with no argument removes the most recently used one. Swap them and the cache evicts exactly the entries it should keep: every new entry would push out the hottest data first. The symptom is a hit rate that falls as the cache gets warmer, which looks like a workload problem until you read the one argument. If your implementation's hit rate is worse than an empty cache's, check this line first.

> **Common mistake.** Counting entries instead of bytes in the eviction condition. A loop that checks `while len(self.data) >= capacity` enforces a count limit wearing a byte limit's name. It will pass every test that uses equal-sized entries — including the Section 3 trace, where every value happens to be small — and fail the moment sizes differ. Test with unequal sizes or do not trust the test.

**The silent danger: the counter is not the memory.** `self.size` counts payload bytes only. It does not count the `OrderedDict` node for each entry, the key string, or the per-entry overhead of the Python objects themselves. A cache that reports size 10 can easily occupy a hundred times that in real memory when entries are tiny. Section 9 measures the gap. The invariant $S \leq C$ is a promise about payload, not about process memory, and anyone who reads it as a memory guarantee is misreading the contract.

<a name="chapter-section-6"></a>

## 6. The hard question: does byte accounting actually help?

So far the argument for weighted LRU has been a story about one large entry. Stories are cheap. The honest question is whether byte accounting beats count accounting on a realistic mixed workload — and "realistic" here means entries of different sizes, some hot, some cold, and a scan that touches everything once.

The experiment replays one fixed 99-request trace against three caches. The trace is: hot small items `a`, `b`, `c` (2 bytes each) requested 30 times, then a large item `g` (8 bytes) requested 5 times, then the hot three 30 more times, then a one-pass scan of four cold items `s1`–`s4` (2 bytes each), then the hot three 30 final times.

The three caches are: byte LRU with capacity 10 bytes, count LRU with 5 entries, and count LRU with 3 entries. Each number below is a real run of the code, not a prediction.

![Three jars: a byte jar labeled 10 bytes holding an 8-byte block plus a small block, a count jar labeled 5 entries bursting over the rim, and a count jar labeled 3 entries holding three small blocks](../../docs/diagrams/textbook/80-three-jars.svg)
**Figure 80.3.** On the same 99-request trace the byte cache peaks at 10 bytes while the 5-entry count cache peaks at 16; only the byte rim is an honest limit.

| Cache | Hits / 99 | Hit rate | Byte-hits / 228 | Evictions | Peak bytes held |
|---|---|---:|---:|---:|---:|
| Byte LRU, cap 10 | 85 | 85.9% | 194 | 9 | 10 |
| Count LRU, 5 entries | 88 | 88.9% | 200 | 6 | 16 |
| Count LRU, 3 entries | 85 | 85.9% | 194 | 11 | 12 |

Read the table slowly, because it refuses to give a simple winner.

First, **count LRU with 5 entries wins on hit rate: 88 hits against 85.** It wins by holding more: at its peak it held 16 bytes against a 10-byte budget — 1.6 times the memory the byte cache was allowed. That is not a fair comparison of mechanisms; it is a comparison of budgets.

The count cache bought three extra hits with six extra bytes of memory it was never granted. If memory is genuinely free, take the hits. If memory is the constraint — and it is, or there would be no cache limit at all — the count cache cheated.

Second, **count LRU with 3 entries ties the byte cache on hits (85) and byte-hits (194), but still peaks at 12 bytes.** It held `g` (8 bytes) plus two small items, which is 12 bytes against a 10-byte budget. Even the "small" count cache exceeds the byte budget. No entry count can express a byte budget when entries differ in size: 3 entries can be 6 bytes or 24 bytes, and the count does not know which.

Third, **look at the phases, not just the totals.** The byte cache's warm-up phase hit 27 of 30 (the 3 misses are cold starts). The big-item phase hit 4 of 5: the first `g` was a miss, and the next four were hits. The second hot phase hit 27 of 30 — and the 3 misses are the story of this chapter, told in Section 7.

The scan phase hit 0 of 4, as a one-pass scan should. The final hot phase hit 27 of 30. The byte cache never held more than 10 bytes in any phase, and it paid for that honesty with 9 evictions against the count cache's 6.

> **Key idea.** Byte LRU does not maximize the hit rate. It maximizes the hit rate *subject to a byte budget*. A count cache that holds more bytes will usually win on hits, and that win proves nothing except that more memory helps. Compare caches at equal bytes held, or do not compare them at all.

There is one more number in this experiment that deserves a second look: the byte-hit rate. The byte cache served 194 of the 228 requested bytes from cache (85.1%), while the 5-entry count cache served 200 (87.7%). Byte-hit rate matters because a hit on an 8-byte item saves more work than a hit on a 2-byte item — if the cost of fetching is proportional to size, which it often is for tool results and web pages.

Report both rates. An object hit rate that ignores size will praise a cache for keeping small, cheap items while it evicts the large, expensive ones.

<a name="chapter-section-7"></a>

## 7. From code to an invariant

Up to now we have talked about the cache as code. It is useful to step back and describe it as an invariant, because the invariant makes the design's promises explicit — and explicit promises can be tested.

The cache's state is $(C, S, D)$, where $C$ is the capacity, $S$ is the running byte count, and $D$ is the ordered dictionary of entries, least recent first. Two promises hold after every public operation:

- **Budget:** $S = \sum_{k \in D} |v_k| \leq C$. Here $S$ is the running counter, the sum runs over all keys $k$ currently stored, $v_k$ is the value stored under $k$, $|v_k|$ is its length in bytes, and $C$ is the capacity. The counter equals the true sum, and the true sum never exceeds the budget.
- **Order:** $D$ is ordered by last use, least recent first. A `get` moves its key to the end. A `put` stores its key at the end. Eviction always removes from the front.

Every operation in Section 4 maps to a preservation step for these promises. `get` changes the order and leaves $S$ untouched. `put` checks admission before touching anything, subtracts the old weight on replacement, evicts from the front until the new value fits, and only then stores and adds. If you ever modify this cache, check each change against the two promises. A change that keeps both is safe. A change that breaks either is a bug, however reasonable it looks.

Now the subtle trace from Section 6, explained by the invariant. After the warm-up, the cache holds `a`, `b`, `c` (6 bytes) in the order `a`, `b`, `c`. Inserting `g` (8 bytes) needs $6 + 8 = 14 \leq 10$ to become true, so it evicts from the front: `a` goes (size 4, still $4 + 8 = 12 > 10$), then `b` goes (size 2, now $2 + 8 = 10 \leq 10$). `c` survives, because eviction stops the moment the budget is satisfied — it never evicts one entry more than necessary. The cache is now `c`, `g`, size 10.

Then the hot phase returns, and the misses are not the ones you might expect. The first `a` is a miss, and storing it evicts `c` — not `g`. Why `c`? Because `c` is now the least recently used entry: it has not been touched since the warm-up, while `g` was touched five times in the big-item phase.

Recency is earned by use, and `g`'s five hits bought its survival. Then the first `b` is a miss, and storing it evicts `g`. Then the first `c` is a miss, and storing it evicts nothing — the size is 6, and $6 \leq 10$. Each of `a`, `b`, `c` missed exactly once in that phase, and the evictions fell in recency order: `c`, then `g`, then none.

If you traced this by hand and predicted that `g` would be evicted first, you were reasoning about size. The cache reasons about recency. That is the whole mechanism, and it is why a large, frequently used entry can be the safest thing in the cache.

> **Common mistake.** Assuming the biggest entry is evicted first. Weighted LRU evicts the least recently used entry, whatever its size. A large entry that is touched often survives; a small entry that is never touched dies first. Size decides how much room an eviction frees, not which entry is chosen.

<a name="chapter-section-8"></a>

## 8. The mathematics of hit rates and eviction cost

Everything so far has been about one cache and one trace. Now step back and derive the two pieces of arithmetic that decide whether a cache design is worth its complexity.

First, the hit rates. The object hit rate is $H = \frac{\text{hits}}{\text{requests}}$, where $\text{hits}$ is the number of requests served from the cache and $\text{requests}$ is the total number of requests. The byte-hit rate is $H_b = \frac{B_{\text{hit}}}{B_{\text{total}}}$, where $B_{\text{hit}}$ is the number of requested bytes served from the cache and $B_{\text{total}}$ is the total number of requested bytes.

Here a "requested byte" is one byte of a requested value, so an 8-byte hit contributes four times as much to $B_{\text{hit}}$ as a 2-byte hit. On the Section 6 trace the byte cache scored $H = \frac{85}{99} \approx 0.859$ and $H_b = \frac{194}{228} \approx 0.851$. The two numbers are close here because the trace is dominated by small items; on a workload where large items are hot, they diverge, and the byte-hit rate is the honest one — it measures saved work, not saved lookups.

Second, the cost of eviction. Each `get` costs $O(1)$: a dictionary lookup and a move to the end of the ordered list, both constant-time operations in the `OrderedDict` implementation. Each eviction also costs $O(1)$. But a single `put` can evict many entries: inserting an 8-byte value into a cache full of 2-byte entries can evict up to four of them, so the worst case for one `put` is $O(k)$, where $k$ is the number of entries evicted.

That sounds expensive until you count across the whole run. Every entry is inserted once and evicted at most once, so over $n$ puts the total number of evictions is at most $n$, and the total eviction work is $O(n)$. The amortized cost of a `put` is therefore $O(1)$: here "amortized" means averaged over a long sequence of operations, with the occasional expensive put paid for by the many cheap ones.

The same argument covers replacement: popping the old value is $O(1)$, and the size subtraction is $O(1)$.

There is one more piece of arithmetic, and it is the reason the deep dive worries about admission. Inserting a value of size $s$ into a full cache evicts entries whose total weight is at least $s$ minus the free space — and those evicted entries may be hot. In Section 6, inserting `g` (8 bytes) evicted `a` and `b` (4 bytes of hot data) to make room.

The evicted entries then had to be re-fetched, and each re-fetch cost a miss. Call that loss the **eviction regret**: the future hits destroyed by admitting one entry. For `g` the regret was 3 misses in the next hot phase (one each for `a`, `b`, and — indirectly, through the eviction chain — `c`), against 4 hits that `g` itself earned in its own phase.

The trade was barely positive on this trace, and it would have been negative if `g` had been requested once instead of five times. A cache that admits every entry that fits is a cache that lets one cold, large entry destroy many hot, small ones. That is the case for an admission policy, and Section 10 compares the options.

![A balance scale: one big block g, 8 bytes, 4 hits against three small blocks a, b, c, 3 misses to re-fetch; the scale tips only slightly toward g under a big question mark](../../docs/diagrams/textbook/80-eviction-regret.svg)
**Figure 80.4.** Admitting g earned 4 hits but cost 3 misses to re-fetch a, b, and c — a barely positive trade that recency alone cannot see.

The honest summary of the mathematics is one paragraph: the byte budget is the invariant $S \leq C$, the hit rates $H$ and $H_b$ measure different things and both must be reported, eviction is $O(1)$ amortized because each entry is evicted at most once, and admission has a regret — the hits destroyed by the entries it evicts — that recency alone cannot see. Everything else is engineering around this core, and Section 9 lists the largest gap.

<a name="chapter-section-9"></a>

## 9. The cost of remembering everything

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the cache remembers besides the payload — and what remembering costs.

Look again at the code. `self.size` counts payload bytes only. But each entry also costs a dictionary node, a key string, and the `bytes` object header. None of that is in `size`. How large is the gap? Measure it: create a cache with capacity $10^9$, store 1,000 entries of 2 bytes each, and count the tracked memory.

The payload is $S = 2{,}000$ bytes. The tracked memory is 122,856 bytes — about 121 bytes of overhead per entry in this CPython run, measured with `tracemalloc`. The `OrderedDict` alone accounts for about 74 bytes per entry; the rest is the key strings and object headers.

Now scale that up. A cache holding 100,000 tiny entries under a 10-megabyte payload budget can easily occupy more than 12 megabytes of real memory — over the budget it claims to enforce. The gap grows with the number of entries, not with the payload, so it is worst exactly when entries are small and numerous: the case where a count limit would have looked most harmless. Two consequences follow.

First, **a byte budget on payload is not a memory limit**. If the process has a hard memory ceiling, the cache needs a second accounting — an estimate of per-entry overhead added to the payload — or a separate entry-count cap alongside the byte cap. Production caches do both: a byte budget for the payload and an entry cap for the overhead. This chapter's code has only the first, and that is a documented gap, not an oversight you should discover in production.

Second, **the scan in Section 6 has a price beyond its own misses**. The four cold scan items evicted `a` and `b` while passing through, and the next hot round then missed `a`, `b`, and `c` once each — 3 misses that would not have happened without the scan, on top of the scan's own 4 misses.

A one-pass scan is the worst workload for any recency-based cache: it touches everything once, earns no hits, and evicts the working set on its way out. The defense is not in this chapter's code — it is scan resistance, and Section 10 names the options.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-entry cost, repeated across many entries, becomes a structural problem. The response is also the same in both cases: do not just try harder. Change the structure — count the overhead, resist the scan, admit selectively. That is what cache engineering is.

<a name="chapter-section-10"></a>

## 10. Count LRU, byte LRU, and admission

Three mechanisms sit on the same spectrum, and choosing between them is easier once you have seen the byte accounting working. They differ in one thing: what "full" means.

A **count LRU** limits the number of entries. It is simple, it is the mechanism most tutorials teach first, and it is correct exactly when all entries are the same size. Its weakness is the one from Section 1: when sizes differ, the memory it holds is unbounded by its own limit. Section 6 measured it: a 5-entry count cache peaked at 16 bytes against a 10-byte budget. Use it when entries are uniform — fixed-size blocks, fixed-size embeddings — and nowhere else.

A **byte LRU** limits the total payload bytes, which is this chapter's mechanism. It enforces a real memory budget, and its eviction is still $O(1)$ amortized. Its weakness is the one from Section 8: one large entry can evict many small, hot ones, and the mechanism cannot tell whether the trade was worth it.

The `g` insertion in Section 6 evicted two hot entries for four hits of its own — barely positive, and negative if `g` had been requested once. Use it when sizes vary and memory is the constraint, which is most agent caches: tool results, retrieved passages, and model outputs all vary wildly in size.

A **size-aware admission policy** adds a gate in front of either cache: admit an entry only if its expected value justifies its weight. The deep dive's example is the rule: capacity 10, three 3-byte entries resident, and a 9-byte arrival — admitting it evicts all three, so admit it only if it is worth three future misses.

Admission can be a size cap ("never admit anything over half the capacity"), a value estimate ("admit only if the entry was requested twice"), or a combination. Its weakness is complexity: the policy needs a value signal, and a wrong signal is worse than none. Use it when large, cold entries are measurably destroying hot data — which you can only know by measuring eviction regret, not by guessing.

These three compose: a byte LRU with an admission gate is the production default, and a count cap on top bounds the per-entry overhead from Section 9. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with byte LRU whenever entry sizes vary. Add admission only when you have measured eviction regret — a large entry destroying hot hits — and can name the threshold that would have stopped it. Add a count cap only when the per-entry overhead from Section 9 threatens the process memory.

The common failure is the reverse: running a count LRU on variable-size values because the tutorial used one, and discovering the memory problem from an out-of-memory crash rather than from a measurement.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real memory.

> **Misunderstanding 1 — "The cache holds at most 100 entries, so it uses little memory."** No. A count limit bounds entries, not bytes. One hundred entries can be 200 bytes or 800 megabytes. The memory a cache holds is the sum of its entry sizes, and only a byte budget bounds that sum.

> **Misunderstanding 2 — "The biggest entry is evicted first."** No. Weighted LRU evicts the least recently used entry, whatever its size. A large entry touched five times survives; a small entry untouched since arrival dies first. Size decides how much room an eviction frees, not which entry is chosen.

> **Misunderstanding 3 — "A refusal means the cache is broken."** No. Refusing an oversized entry is the cache working correctly. The entry cannot fit even in an empty cache, so admitting it is impossible and evicting for it is destruction. A `False` return with an unchanged cache is the right answer.

> **Misunderstanding 4 — "The size counter is the memory usage."** No. The counter tracks payload bytes only. In this chapter's CPython run, each entry carried about 121 bytes of overhead beyond its payload. A cache reporting size 10 can occupy far more in real memory, and the gap grows with the entry count.

> **Misunderstanding 5 — "A higher hit rate means a better cache."** No. A count cache that holds 16 bytes will usually beat a byte cache allowed 10 — it bought the hits with memory it was never granted. Compare hit rates at equal bytes held, or the comparison proves nothing except that more memory helps.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a cache by hand before trusting it.

### Q1 · Beginner: trace the capacity-5 cache

**Question.** Capacity is $C = 5$. Put `a` (2 bytes), put `b` (3 bytes), get `a`, put `c` (3 bytes). What is evicted, what is the final size, and what does `get("b")` return? Here $C = 5$ is the byte budget and the sizes are payload lengths.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** After the first two puts the size is $S = 2 + 3 = 5$, exactly at budget. The `get("a")` makes `a` most recent, so the order is `b`, then `a`. Putting `c` (3 bytes) needs $5 + 3 = 8 > 5$, so evict from the front: `b` goes, freeing 3 bytes, $S = 2$, then $2 + 3 = 5 \leq 5$ and `c` is stored. The cache holds `a` and `c`.

**Answer.** `b` is evicted, the final size is 5, and `get("b")` returns `None`.

**What this teaches.** A read changes the eviction order without changing the size, and that read is what saved `a`. If you traced this and evicted `a`, you treated recency as insertion order. They are different, and the difference is the whole mechanism.

</details>

### Q2 · Calculation: hit rates and the byte budget

**Question.** On the Section 6 trace (99 requests, 228 requested bytes), the byte cache (cap 10) scored 85 hits and 194 byte-hits, the 5-entry count cache scored 88 hits and 200 byte-hits with a peak of 16 bytes, and the 3-entry count cache scored 85 hits and 194 byte-hits with a peak of 12 bytes. Compute both hit rates for each cache, and say which comparison is fair.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Object hit rate is $H = \frac{\text{hits}}{99}$ and byte-hit rate is $H_b = \frac{\text{byte-hits}}{228}$. Byte cache: $H = \frac{85}{99} \approx 0.859$, $H_b = \frac{194}{228} \approx 0.851$. Count cache (5 entries): $H = \frac{88}{99} \approx 0.889$, $H_b = \frac{200}{228} \approx 0.877$. Count cache (3 entries): $H = \frac{85}{99} \approx 0.859$, $H_b = \frac{194}{228} \approx 0.851$.

The fair comparison is byte cache against 3-entry count cache: they tie on both rates, and the count cache still peaked at 12 bytes — over the 10-byte budget. The 5-entry cache's win cost 6 extra bytes of memory.

**Answer.** Byte cache: 85.9% hits, 85.1% byte-hits. Count-5: 88.9%, 87.7%. Count-3: 85.9%, 85.1%. Only the tie with count-3 is a fair comparison, and the count cache still exceeded the byte budget.

**What this teaches.** A hit-rate comparison without a memory column is a rigged comparison. Always report peak bytes held alongside hits, and distrust any cache comparison that does not.

</details>

### Q3 · Coding: implement and test the refusal and the replacement

**Question.** Implement `Cache` in [exercise.py](exercise.py) and add tests for an oversized put that must not mutate the cache, and a replacement that must shrink the size.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): validate the capacity, require bytes values, refuse oversized values before evicting, subtract the old weight on replacement, evict from the least-recent end until the new value fits. The tests in [test_lab.py](test_lab.py) check the oversized refusal and the replacement size. Add a second test of your own: a zero-size value must be accepted and change nothing about the size.

```python
def test_zero_size(self):
    c = Cache(5)
    self.assertTrue(c.put("z", b""))
    self.assertEqual(c.size, 0)
    self.assertEqual(c.get("z"), b"")
```

Trace it: `b""` has length 0, so $0 \leq 5$ passes admission, the eviction loop never runs because $0 + 0 \leq 5$, and the entry is stored with weight 0. The size stays 0. A zero-size entry is legal — it costs a slot and its overhead, but no payload — and a cache that rejects it has confused "empty" with "invalid".

**What this teaches.** Negative tests — tests that something must fail, or must leave state untouched — are how you prove the guard works. The oversized test proves the refusal is non-destructive; the replacement test proves the counter is honest. An implementation that passes only the happy path has not been tested at all.

</details>

### Q4 · Intermediate: admission for the 9-byte arrival

**Question.** Capacity is 10, and the cache holds `a`, `b`, `c` at 3 bytes each. A 9-byte entry `x` arrives. What does byte LRU do, what does it cost, and what admission rule would you add?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Byte LRU evicts from the front until `x` fits: `a` goes (size 6, $6 + 9 = 15 > 10$), `b` goes (size 3, $3 + 9 = 12 > 10$), `c` goes (size 0, $0 + 9 = 9 \leq 10$), and `x` is stored. All three resident entries are gone.

The cost is three future misses if `a`, `b`, and `c` are requested again — the eviction regret from Section 8. Run it yourself: `Cache(10)`, three 3-byte puts, then `put("x", b"123456789")`, and `get("a")`, `get("b")`, `get("c")` all return `None` while the size is 9. An 11-byte `x` is refused instead: `put` returns `False` and all three entries survive, because $11 > 10$ fails admission before any eviction.

**Reference design.** Admit `x` only if it is worth three misses. A simple rule: refuse any single entry larger than half the capacity ($s > \frac{C}{2}$, where $s$ is the entry size and $C$ is the capacity) unless it has been requested before — a "second-chance" admission that lets a large entry prove it is hot before it is allowed to evict the working set.

On this trace the rule refuses the first `x` (9 bytes is more than half of 10) and keeps all three hot entries; if `x` is requested again, admit it. Measure the trade on the Section 6 trace before adopting the rule: report hits, byte-hits, evictions, and peak bytes with and without it.

**What this teaches.** Eviction decides what leaves; admission decides what enters. A cache with only the first half can be destroyed by a single arrival, and the fix is a gate, not a bigger budget.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that byte LRU actually helps, rather than merely changing the numbers?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a mixed-size workload: hot small items, warm large items, and a one-pass scan, with sizes and request counts fixed in a file. Run byte LRU (cap 10 bytes), count LRU (5 entries), and count LRU (3 entries) against the same trace, the same seed, and the same code path.

Report object hit rate, byte-hit rate, eviction count, and peak bytes held — all four, because Section 6 showed that hits without a memory column prove nothing. Then add a size-aware admission rule (refuse entries over half the capacity on first request) and repeat. The byte cache with admission should show fewer evictions and no worse byte-hit rate than plain byte LRU; if it does not, the rule is not doing the job you think it is doing, and you should say so in the report rather than assuming the textbook is right.

**Limits.** A frozen trace establishes mechanism behavior, not production performance. It has no concurrency, no changing popularity, no value differences between entries, and no real memory pressure from other parts of the process. A real agent cache has all four, and any of them can dominate the effect of the byte budget. State these limits in the report, alongside the results, and do not present trace numbers as evidence about a deployed system.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Count the bytes, not the entries: a cache bounded by entry count can hold far more memory than planned, and only a byte budget bounds the sum. Recency decides eviction, and a read is what earns an entry its place — the `get` in Section 3 is what saved `a`.

Admission is separate from eviction: refuse what cannot fit before evicting anything, and never let a refusal destroy resident data. A byte cache does not maximize the hit rate; it maximizes the hit rate subject to a byte budget, and any comparison that omits peak bytes held is rigged. Eviction is $O(1)$ amortized because each entry is evicted at most once, but admission has a regret — the hot hits destroyed by one large arrival — that recency alone cannot see.

And the size counter is payload only: about 121 bytes of overhead per entry in this chapter's measurement, a scan that evicts the working set, and an admission gate are the three gaps between this teaching cache and a production one.

**Self-check.** Can you explain the invariant $S = \sum |v_k| \leq C$ without naming the code? Can you trace the `g` insertion from Section 6 by hand — which entries it evicts, and why the next hot phase misses `a`, `b`, and `c` once each? Can you write a new assertion, add it to the tests, and show it failing on an incorrect implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 80-weighted-lru --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into byte accounting, locality, and eviction regret. Lesson 81 turns from how much a memory holds to how long a memory stays true — the point where a byte budget stops being enough.
