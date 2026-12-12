# KV cache memory: why remembering costs, and why pages waste

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 54, especially online attention (Lesson 54)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have computed, by hand and in code, exactly how many bytes a running model holds for its past tokens. Second pass: Sections 5–9, then sweep the block size in [solution.py](solution.py) and change one variable at a time.

The mathematics in Sections 8 and 9 is the reason the allocator in Section 4 rounds lengths up to whole pages. Read them in that order and the rounding will feel earned rather than arbitrary.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a memory](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete example, step by step](#chapter-section-3)
- [4. Building the accounting](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: which page size?](#chapter-section-6)
- [7. From code to an allocator](#chapter-section-7)
- [8. The mathematics of waste](#chapter-section-8)
- [9. The cost of remembering, at scale](#chapter-section-9)
- [10. Paged, contiguous, and shared](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a memory

A page holds 16 tokens. Why might allocation double when a request grows from 16 tokens to just 17?

![Three-panel example: One full page — 16 tokens → 1 page — 16 occupied, no spare slots / Cross the boundary — 17 tokens → 2 pages — The new page has one occupied slot / Keep growing — 32 tokens → still 2 pages — Reuse that page until it fills](../../docs/diagrams/textbook/55-mobile-example.svg)
**Figure 55.1.** Reuse that page until it fills.

Imagine you run a small chat service. Two customers arrive at the same moment. One asks a ten-word question. The other pastes a ten-thousand-word contract and asks for a summary. Your server runs a language model on a GPU, and the GPU has a fixed amount of memory. Both requests need to run. How much memory does each one need, and what happens when the two together need more than the card holds?

The surprising part is that the model weights are not the problem. The weights are the same for both customers, loaded once, shared by everyone. The problem is what each request remembers about itself as it generates. A language model writes one token at a time, and to write the next token it looks back at every token it has already seen.

Recomputing that look-back from scratch at every step would be absurdly slow, so the model stores the intermediate results — the keys and the values of attention — for every token it has processed. That stored material is the KV cache, and it grows with every token the request produces.

So the short question is cheap, the long contract expensive, and the expense grows while the request runs. A request that starts small can grow into a request that no longer fits. When the memory runs out, something has to give: a request is paused, evicted, or rejected. The server's job is to know, before that moment arrives, exactly how much memory each request holds and how much it is about to need.

That is what this chapter is about. It is not about attention itself — Lesson 54 covered that. It is about the accounting: how many bytes one token costs, how a page allocator rounds lengths up, how much of the reservation is waste, and how a server decides whether a new request fits at all.

> **Key idea.** The weights are shared; the KV cache is per request, and it grows. Serving is a memory-accounting problem before it is a compute problem. If you remember one sentence from this chapter, remember that one.

The rest of the chapter is the arithmetic that makes the accounting exact: one formula for bytes per token, one rounding rule for pages, and one bound on the waste rounding creates.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later number will feel arbitrary.

### token

A token is the unit the model reads and writes: roughly a word fragment. A request's length is counted in tokens, not characters and not words. Everything in this chapter is priced per token.

### KV cache

The KV cache is the stored keys and values of attention for every token a request has processed so far. For each layer of the model, for each token, the cache holds one key vector and one value vector. It is what lets decoding reuse past work instead of recomputing it.

### page (block)

A page is a fixed-size chunk of cache slots, for example 16 tokens. An allocator hands out whole pages, never partial ones. A request of 17 tokens receives two pages, or 32 slots, even though it only uses 17 of them.

### fragmentation

Fragmentation is reserved memory that no token uses: the empty slots inside the last page of each request. It is not a leak and not a bug. It is the price of allocating in whole pages, and it can be measured exactly.

### admission

Admission is the decision to accept or reject a new request, based on whether its future KV growth fits in the memory that remains. A server that admits without this check will run out of memory mid-generation, which is the worst possible moment to discover it.

Notice what is missing from these definitions. There is no mention of a particular GPU, a particular serving engine, or a particular model. That is deliberate. The accounting is geometry, not hardware: layers, heads, dimensions, bytes, and pages. You can do all of it with pencil and paper, no GPU, no account. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: **used memory** is the bytes real tokens occupy. **Reserved memory** is the bytes the allocator has handed out, including the empty slots. The gap between them is fragmentation.

<a name="chapter-section-3"></a>

## 3. One complete example, step by step

Let us price a concrete model and watch two requests go through the allocator. The model has 32 layers, 8 KV heads, a head dimension of 128, and stores each number in 2 bytes (BF16). Here is the whole calculation, one step at a time.

First, the price of one token. Each layer stores one key vector and one value vector per token — that is the factor of 2. Each vector has as many numbers as there are KV heads times the head dimension: $8 \times 128 = 1024$ numbers. Each number costs 2 bytes.

So the bytes per token are $2 \times 32 \times 8 \times 128 \times 2 = 131072$. Read that number slowly: **one token costs 131,072 bytes**, about 128 KiB, in this model. A single token is not free, and a thousand of them are not cheap.

Now two requests arrive with lengths 17 and 32. The used memory is the total token count times the per-token price: $(17 + 32) \times 131072 = 49 \times 131072 = 6422528$ bytes, about 6.1 MiB. That is the memory real tokens occupy.

But the allocator works in pages of 16 tokens. The 17-token request needs $\lceil 17 / 16 \rceil = 2$ pages, or 32 slots. The 32-token request needs $\lceil 32 / 16 \rceil = 2$ pages, or 32 slots. Together they reserve 64 slots, and the reserved memory is $64 \times 131072 = 8388608$ bytes, exactly 8 MiB.

| Request | Tokens | Pages | Slots | Used bytes | Reserved bytes |
|---|---:|---:|---:|---:|---:|
| A | 17 | 2 | 32 | 2228224 | 4194304 |
| B | 32 | 2 | 32 | 4194304 | 4194304 |
| Total | 49 | 4 | 64 | 6422528 | 8388608 |

Three things in this table deserve attention.

First, **request A wastes almost half its reservation**. It uses 17 of its 32 slots, so 15 slots — $15 \times 131072 = 1966080$ bytes, about 1.9 MiB — sit empty. That is $15 / 32 \approx 0.469$, or 46.9% of that request's reservation. Request B wastes nothing, because 32 is an exact multiple of 16. Fragmentation is not spread evenly; it concentrates in the request whose length just misses a page boundary.

Second, **used and reserved answer different questions**. Used memory tells you what the tokens cost. Reserved memory tells you what the server must actually have free before it admits the requests. A server that budgets by used memory would admit these two requests thinking they need about 6.1 MiB, and then find the allocator demanding 8 MiB. That gap is the difference between a server that runs and a server that evicts a request mid-sentence.

Third, **the waste is bounded and known in advance**. Each request wastes fewer than 16 slots, because the last page is at most 15 slots short of full. The allocator never wastes a whole page per request, and never wastes anything at all for a request whose length is an exact multiple of the page size. Section 8 turns this observation into a formula.

![Two rows of slots: 17 of 32 used with 15 wasted, and 32 of 32 used](../../docs/diagrams/textbook/55-waste-last-page.svg)
**Figure 55.2.** Request A uses 17 of 32 slots and wastes 15; request B fills all 32 and wastes none. The waste lives in the half-empty last page, not spread across the row.

Now scale the same arithmetic up, because the small numbers hide how fast this grows. At 131,072 bytes per token, 4,096 tokens cost $4096 \times 131072 = 536870912$ bytes, exactly 512 MiB, for a single request. Double the context to 8,192 tokens and the cost is exactly 1 GiB. A 32,768-token context costs 4 GiB.

And a batch of 64 requests, each holding 2,048 tokens, costs $64 \times 2048 \times 131072 = 16384$ MiB, or 16 GiB, before a single weight or activation is counted. These are the numbers a serving engineer carries in their head, and every one of them comes from the same one-line formula.

<a name="chapter-section-4"></a>

## 4. Building the accounting

Here is the complete accounting function. It is nine lines long, and you should read every one of them, because there is nothing else hiding behind it — no hidden state, no approximation, no magic.

```python
def memory(lengths, layers, kv_heads, head_dim, element_bytes, block):
    args = (layers, kv_heads, head_dim, element_bytes, block)
    if any(type(x) is not int or x <= 0 for x in args):
        raise ValueError("invalid model geometry")
    lengths = list(lengths)
    if any(type(x) is not int or x < 0 for x in lengths):
        raise ValueError("invalid length")
    per = 2 * layers * kv_heads * head_dim * element_bytes
    return sum(lengths) * per, sum((t + block - 1) // block * block for t in lengths) * per
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`args = (layers, kv_heads, head_dim, element_bytes, block)` gathers the five geometry numbers into one tuple. They describe the model and the allocator, not any particular request: how many layers, how many KV heads, how wide each head is, how many bytes each number costs, and how big a page is.

`if any(type(x) is not int or x <= 0 for x in args)` validates the geometry. Every one of those five numbers must be a positive integer. The check uses `type(x) is not int` rather than `isinstance`, so a boolean — which Python counts as an integer — is rejected too.

A model with zero layers, a negative head dimension, or a page size of zero is not a model; it is a mistake, and the function refuses it before doing any arithmetic. That refusal is part of the contract, and the tests check it.

`lengths = list(lengths)` accepts any sequence of lengths — a list, a tuple, a generator — and turns it into a list so it can be walked twice: once for the used total, once for the reserved total.

`if any(type(x) is not int or x < 0 for x in lengths)` validates the lengths. Each length must be a non-negative integer. Note the asymmetry with the geometry check: a length of zero is allowed, because an empty request is a real thing — a request that has not produced its first token yet. A negative length is not a real thing, and it is rejected. The test suite checks both the zero case, `memory([0], 1, 1, 1, 2, 16)` returning `(0, 0)`, and the negative case.

`per = 2 * layers * kv_heads * head_dim * element_bytes` is the formula from Section 3, written as code. The factor of 2 is the key and the value. The product `kv_heads * head_dim` is the width of one vector. `element_bytes` is the dtype price: 2 for BF16 or FP16, 4 for FP32, 1 for INT8. Everything downstream is a multiple of `per`, which is why getting this one line right matters more than anything else in the function.

`return sum(lengths) * per, sum((t + block - 1) // block * block for t in lengths) * per` returns both numbers at once: used, then reserved. The used part is the plain sum of lengths times `per`. The reserved part rounds each length up to a whole number of pages first: `(t + block - 1) // block` is the ceiling division that counts how many pages a length of `t` needs, and multiplying by `block` turns pages back into slots.

For `t = 17` and `block = 16`, that is $(17 + 15) // 16 \times 16 = 32 // 16 \times 16 = 32$ slots. For `t = 32`, it is $(32 + 15) // 16 \times 16 = 47 // 16 \times 16 = 32$ slots. For `t = 0`, it is $(0 + 15) // 16 \times 16 = 0$ slots: an empty request reserves nothing, which is the only sane answer.

### Trying it with the worked example

Run the example from Section 3 through the function and check every number by hand first:

```python
used, reserved = memory([17, 32], 32, 8, 128, 2, 16)
assert used == 49 * 131072 == 6422528
assert reserved == 64 * 131072 == 8388608
assert reserved - used == 15 * 131072 == 1966080
```

Trace it by hand before you run it. `per` is $2 \times 32 \times 8 \times 128 \times 2 = 131072$. The used sum is $17 + 32 = 49$ tokens. The reserved slots are $32 + 32 = 64$. The difference is 15 slots, all of them in request A's last page. Run the tests with `python scripts/check.py 55-kv-memory --exercise`.

### What this code is not

This is not a measurement of a real GPU. Nothing here runs a model, allocates device memory, or touches an inference engine. It is an exact accounting of an idealized allocator, and the idealization is the point: when the formula and the measurement disagree, the disagreement itself is information, and Section 9 explains how to read it.

It is also not a complete admission policy. It tells you how much two requests cost right now. It does not tell you how much they will cost after another thousand tokens of generation, and it does not say what to do when the answer is "more than we have." Those are the subjects of Sections 5 and 10.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A function that only works when the inputs are sensible is a calculator. The interesting part of this design is what it refuses, and what it silently does not cover. There are three refusals in the code, and three gaps outside it.

**Invalid geometry.** A model with zero layers, a negative head dimension, or a page size of zero raises `ValueError("invalid model geometry")`. The check happens before any arithmetic, so a bad geometry can never produce a plausible-looking number. That ordering matters: a function that returned zero bytes for a zero-layer model would be lying politely, and a caller that trusted it would admit requests into a server that cannot run them.

**Invalid length.** A negative length raises `ValueError("invalid length")`. Lengths arrive from the outside world — from request queues, from user input, from other services — and the outside world makes mistakes. The zero-length case is deliberately allowed: `memory([0], 1, 1, 1, 2, 16)` returns `(0, 0)`, because a request with no tokens yet genuinely holds nothing.

**A boolean where an integer belongs.** `type(x) is not int` rejects `True` and `False`, which Python would otherwise accept as 1 and 0. This looks pedantic until a configuration file somewhere stores a flag next to a dimension and the two get swapped. Strictness is the point. A permissive function that guesses what a malformed input meant is a function that produces numbers nobody authorized.

The three gaps are more important than the three refusals, because the code cannot warn you about them.

**Growth.** The function prices the lengths you pass in. A request that is 17 tokens now will be 1,017 tokens after a thousand decoding steps, and its reservation will have grown from 32 slots to 64 pages of slots — $\lceil 1017 / 16 \rceil = 64$ pages, or 1,024 slots.

Admission decided on the current length alone is admission decided on a number that is already out of date. A real scheduler budgets for the length the request will reach, not the length it has, and Section 10 returns to this.

**Everything else on the card.** The formula counts KV bytes only. It does not count model weights, activations, allocator metadata, or the workspace a kernel needs. A server that budgets KV alone will over-admit, because the card holds more than KV. The formula is exact about its own scope and silent about everything outside it. Treating its answer as total memory is the single most expensive mistake in this chapter.

**Sharing.** The function prices each request independently, as if no two requests ever shared anything. In reality, two requests with the same system prompt share a prefix, and a good engine stores that prefix once. The formula over-counts shared work, and the over-counting is the subject of the next chapter, Lesson 56.

> **Common mistake.** Budgeting a server by used memory instead of reserved memory. Used memory is what the tokens cost; reserved memory is what the allocator demands. The gap is fragmentation, and on short requests it can nearly double the bill. Section 3 showed a 17-token request reserving almost twice what it uses. A server that forgets that gap will admit twice as many requests as it can hold, and discover the error when the first eviction lands mid-generation.

<a name="chapter-section-6"></a>

## 6. The hard question: which page size?

So far the page size has been 16, handed to us without discussion. But the page size is a choice, and it is the one choice in this chapter that trades two costs against each other. Small pages waste less; large pages are easier to manage. How do you pick?

Run the sweep yourself on the Section 3 example — lengths 17 and 32, same model — and read the table before looking for a rule.

| Block size | Reserved slots | Reserved bytes | Waste slots | Waste bytes |
|---:|---:|---:|---:|---:|
| 1 | 49 | 6422528 | 0 | 0 |
| 8 | 56 | 7340032 | 7 | 917504 |
| 16 | 64 | 8388608 | 15 | 1966080 |
| 32 | 64 | 8388608 | 15 | 1966080 |
| 64 | 128 | 16777216 | 79 | 10354688 |

```python
for block in (1, 8, 16, 32, 64):
    print(block, memory([17, 32], 32, 8, 128, 2, block))
# 1  (6422528, 6422528)
# 8  (6422528, 7340032)
# 16 (6422528, 8388608)
# 32 (6422528, 8388608)
# 64 (6422528, 16777216)
```

The used column never moves: 6,422,528 bytes in every row, because used memory does not depend on the page size at all. The reserved column is where the choice lives, and it does not move monotonically in the way you might expect. Block 32 costs exactly the same as block 16 here, because both round 17 up to 32 and 32 up to 32. Block 64 more than doubles the reservation, to 16,777,216 bytes, wasting 79 slots — more waste than the two requests use between them.

![Five shelves with the same tokens and waste growing with page size](../../docs/diagrams/textbook/55-page-size-waste.svg)
**Figure 55.3.** The same 49 tokens under page sizes 1, 8, 16, 32, and 64 waste 0, 7, 15, 15, and 79 slots. Bigger pages, bigger waste — same tokens.

Now the counterexample that breaks the naive rule "smaller is always better." A page size of 1 wastes nothing — but it also means the allocator manages one page per token. For a million-token workload that is a million pages to track, a million entries in whatever table maps pages to requests, and a million decisions the allocator must make.

The bookkeeping itself becomes the cost, and it grows with the number of pages rather than with the number of tokens. A page size of 16 cuts that bookkeeping sixteen-fold while wasting at most 15 slots per request. A page size of 64 cuts it further, but the waste in the table above shows what that costs.

> **Key idea.** Page size is a trade-off between two measurable costs: fragmentation waste, which grows with the page size, and allocator bookkeeping, which shrinks with it. There is no page size that is right in general. The right choice depends on the length distribution you actually serve, which is why the sweep above is an experiment you run on your own traffic, not a constant you copy from a blog post.

There is a second lesson hidden in the table. Block 16 and block 32 tie on this workload, which means the sweep alone cannot distinguish them. The tie breaks on other workloads: a 33-token request wastes 31 slots at block 32 but only 15 at block 16, because it just misses the boundary.

A 20-token request wastes 12 slots under either size. The point is that no single example settles the choice: **the right comparison is over your length histogram, not over one example**. Exercise Q4 asks you to do exactly that.

<a name="chapter-section-7"></a>

## 7. From code to an allocator

Up to now we have talked about the accounting as a function. It is useful to step back and describe it as an allocator, because the allocator makes the design's promises explicit — and explicit promises can be tested.

Represent the allocator's state as a table of pages. Each page belongs to one request, or is free. Each request owns a whole number of pages, and the number it owns is $\lceil T / B \rceil$, where $T$ is its current length and $B$ is the page size. The allocator has a small set of operations, and every line of the code maps to exactly one of them:

| Operation | Effect | Invariant |
|---|---|---|
| Admit request | Reserve $\lceil T / B \rceil$ pages | Reserved bytes never exceed free memory |
| Append token | If the last page is full, allocate one more | A request never writes into another request's page |
| Finish request | Release all its pages | Freed pages become reusable immediately |
| Reject request | Reserve nothing | A rejected request costs zero bytes |

Read the invariant column as a list of promises. Each one is a property you can write a test for. "Reserved bytes never exceed free memory" is a test: admit requests until the budget is gone, then check that the next admission is refused. "A request never writes into another request's page" is a test: grow one request past a page boundary and check that its neighbor's slots are untouched. "Freed pages become reusable" is a test: finish a request, admit a new one of the same size, and check that it succeeds.

The function in Section 4 computes the reserved column of this table for a frozen moment: given the lengths right now, how many pages are owned. It does not model the operations. It cannot tell you whether admitting a third request is safe, because safety depends on the free memory and on how much the admitted requests will grow.

That is why the function is an accounting tool, not a scheduler. The scheduler wraps the accounting in a policy — a growth estimate, a free-memory check, a preemption rule — and that policy is where production lives.

One more detail deserves a second look: the function prices each request independently, so two requests that share a prefix are charged twice for the shared tokens. In the allocator's table, that is the same as saying no two requests ever share a page. Real engines break that rule deliberately, with reference counting: a page can belong to several requests at once, and it is freed only when the last owner finishes.

That sharing is the whole subject of Lesson 56, and it changes the accounting in exactly one place — the reserved total stops being a sum over requests — which is why this chapter establishes the no-sharing baseline first.

<a name="chapter-section-8"></a>

## 8. The mathematics of waste

Everything so far has been about one example. Now step back and derive the waste in general, because the general form is what lets you predict it for a workload you have never measured.

Start with one request of length $T$ and page size $B$. The slots it reserves are $\lceil T / B \rceil \times B$, where $\lceil \cdot \rceil$ is the ceiling: the smallest integer at least as large as its argument. The slots it uses are $T$. The waste, in slots, is the difference:

$$w(T) = \lceil T / B \rceil \times B - T$$

Here $w(T)$ is the wasted slots for a request of length $T$, $B$ is the page size, and $\lceil T / B \rceil$ counts the pages. Work it out for the numbers you already know. For $T = 17$ and $B = 16$: $\lceil 17 / 16 \rceil = 2$ pages, $2 \times 16 - 17 = 15$ wasted slots.

For $T = 32$: $\lceil 32 / 16 \rceil = 2$ pages, $2 \times 16 - 32 = 0$. For $T = 1$: $\lceil 1 / 16 \rceil = 1$ page, $1 \times 16 - 1 = 15$ wasted slots — a one-token request wastes 15 of its 16 slots, or 93.75% of its reservation.

Now the bound. The waste is the distance from $T$ up to the next multiple of $B$, so it is always between 0 and $B - 1$ inclusive:

$$0 \le w(T) \le B - 1$$

Here $w(T)$ is the waste in slots and $B$ is the page size. It says two useful things at once. First, **no request ever wastes a full page**: the waste is strictly less than $B$ slots. Second, **the bound does not depend on the length**: a million-token request wastes at most 15 slots at $B = 16$, exactly like a 17-token request. Fragmentation is a per-request cost, not a per-token cost, which is why long requests are nearly free of it and short requests carry almost all of it.

For a batch of $N$ requests, the total waste is the sum of the individual wastes, so the total is bounded by $N \times (B - 1)$ slots:

$$W \le N \times (B - 1)$$

Here $W$ is the total wasted slots, $N$ is the number of requests, and $B$ is the page size. Check it against the Section 3 example: $N = 2$, $B = 16$, so $W \le 2 \times 15 = 30$ slots, and the actual waste is 15 slots, inside the bound.

Check it against a bigger case: 100 requests of 100 tokens each at $B = 16$. Each wastes $112 - 100 = 12$ slots, so $W = 1200$ slots, and the bound says $W \le 100 \times 15 = 1500$ slots. In bytes: used $100 \times 100 \times 131072 = 1310720000$ bytes (1,250 MiB), reserved $100 \times 112 \times 131072 = 1468006400$ bytes (1,400 MiB), waste 150 MiB, or about 10.7% of the reservation.

Now the average, because the bound is pessimistic and the average is what you budget by. If the remainder of $T$ modulo $B$ is equally likely to be any of $0, 1, \ldots, B - 1$ — a reasonable model for lengths you know nothing about — then the waste takes each value $0, 1, \ldots, B - 1$ with equal probability, and its expected value is the average of those numbers:

$$E[w] = \frac{B - 1}{2}$$

Here $E[w]$ is the expected wasted slots per request and $B$ is the page size. For $B = 16$, that is 7.5 slots per request, or $7.5 \times 131072 = 983040$ bytes — just under 1 MiB per request, on average, in this model. For 100 requests, expect about 750 wasted slots, or about 93.75 MiB.

The measured 100-request example above wasted 1,200 slots, more than the average, because lengths of exactly 100 tokens are not uniform modulo 16 — they all leave the same remainder, 4, and the same waste, 12. That is the assumption to check in your own traffic: **the average holds only when remainders spread out**.

A workload where every request has nearly the same length can waste systematically more, or systematically less, than the average predicts.

Now the assumptions, because they matter as much as the formulas. The derivation assumed every request is independent, that pages are never shared, and that the allocator charges the same price for every slot. Real engines violate the second assumption on purpose, with prefix sharing, and the first in both directions: requests in a batch often have similar lengths, which correlates their remainders.

So the bound $W \le N \times (B - 1)$ is a guarantee — it holds regardless — while the average $E[w] = (B - 1) / 2$ is a model, and its job is to motivate measuring your own histogram rather than trusting a constant.

<a name="chapter-section-9"></a>

## 9. The cost of remembering, at scale

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what changes when the model itself changes, and what happens when many requests share one card.

First, the model geometry. The per-token price is $2 \times L \times H_{kv} \times d \times b$, where $L$ is the number of layers, $H_{kv}$ is the number of KV heads, $d$ is the head dimension, and $b$ is the bytes per number. Every factor in that product is a design decision someone made, and each one multiplies the bill.

The most dramatic is the head count. A model with 32 query heads and multi-head attention keeps 32 KV heads, and its per-token price is $2 \times 32 \times 32 \times 128 \times 2 = 524288$ bytes — four times the 131,072 of the 8-head grouped-query model in Section 3.

Drop to 2 KV heads and the price falls to $2 \times 32 \times 2 \times 128 \times 2 = 32768$ bytes: sixteen times cheaper than multi-head attention, for the same 32 layers and the same head dimension. That factor of 16 is the reason grouped-query attention exists. It is not a small optimization. It is the difference between a 32,768-token context costing 16 GiB and costing 1 GiB.

The dtype matters just as directly. At FP32, with $b = 4$, the Section 3 model costs $2 \times 32 \times 8 \times 128 \times 4 = 262144$ bytes per token, and 4,096 tokens cost 1 GiB instead of 512 MiB. At INT8, with $b = 1$, it costs 65,536 bytes per token, and 4,096 tokens cost 256 MiB. Halve the bytes per number and you halve the cache; there is no subtlety to it, which is exactly why dtype is the first knob a serving team reaches for.

Second, the batch. The cache is per request, so the total grows with the number of concurrent requests as well as with their lengths. Sixty-four requests at 2,048 tokens each cost 16 GiB in the Section 3 model — and that is before weights, before activations, before allocator metadata. A card with 80 GiB of memory does not hold 80 GiB of KV cache.

It holds 80 GiB minus everything else, and the subtraction is not small. This is why admission control exists: the question is never "how much does one request cost" but "how much do all of them cost together, and how much will they cost in a hundred tokens' time."

![A glass filling with KV cache up to the 80 GiB card limit](../../docs/diagrams/textbook/55-kv-glass.svg)
**Figure 55.4.** Every request pours into the same KV cache, and the 80 GiB card must also hold weights, activations, and metadata. Admission control is what holds the next pour back.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-unit cost, multiplied across a dimension — pages, heads, bytes, requests — becomes a structural problem. The response is also the same in both cases: do not just try harder. Change the structure — fewer KV heads, smaller dtype, pages instead of contiguous blocks, shared prefixes, admission control. That is what serving engineering is.

<a name="chapter-section-10"></a>

## 10. Paged, contiguous, and shared

Three ways to lay out a KV cache, and choosing between them is the first architectural decision in any serving design, so it is worth getting the trade-offs exactly right.

A **contiguous** layout gives each request one unbroken stretch of memory, sized to its maximum length in advance. It wastes nothing inside the allocation, because there are no pages and no rounding. Its weakness is the one from Section 1: the maximum length must be guessed before generation starts. Guess too small and the request must be copied elsewhere mid-generation, or evicted.

Guess too large and the unused tail of every allocation is waste far larger than any page rounding — a request that reserves 4,096 slots and uses 17 has wasted 4,079 of them. Contiguous allocation is simple and fast, and it fails exactly when lengths are unpredictable, which is always.

A **paged** layout gives each request whole pages, grown one at a time as the request lengthens. It wastes at most $B - 1$ slots per request, and it never needs to know the final length in advance. Its weakness is the bookkeeping from Section 6: more pages to track, and a lookup step to find where a given token's key and value live. Paged allocation is the standard answer in production serving, and this chapter's function is its accounting.

A **shared** layout lets several requests point at the same pages for the tokens they have in common, and frees a page only when its last owner finishes. It removes the double-charging that Section 7 noted, and it is the subject of the next chapter. Its weakness is that sharing is only safe when the shared tokens were computed under identical conditions — same model, same tokenizer, same configuration — and getting that condition wrong corrupts results silently. Sharing is powerful and dangerous in exactly the proportions you would expect.

These three compose. A paged allocator can share pages. A contiguous allocator can be paged underneath. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with pages. Add sharing only when measured duplicate prefixes are large enough to matter. Never size a contiguous allocation to a guessed maximum length when the real length is unknown.

The common failure is the reverse: sizing every request to the model's maximum context length, because it is the only number that is certainly large enough. That turns a 17-token request into a 4,096-slot reservation, and a server that could hold hundreds of requests into one that holds dozens.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real memory.

> **Misunderstanding 1 — "The KV cache is small compared to the weights."** Not necessarily. The weights are fixed; the cache grows with context and batch. A single 32,768-token request holds 4 GiB of cache in the Section 3 model, and 64 requests at 2,048 tokens hold 16 GiB. At long contexts and large batches, the cache is the memory, and the weights are the smaller term.

> **Misunderstanding 2 — "Fragmentation is a bug to fix."** No. Fragmentation is the price of allocating in whole pages, and the price is bounded: less than one page per request. The alternative — allocating exactly the slots each request needs — costs a page table entry per token and a copy whenever a request grows. You do not eliminate the cost; you choose which form it takes.

> **Misunderstanding 3 — "A bigger page is always worse."** No. A bigger page wastes more per request, but it reduces the number of pages the allocator must track. Section 6 showed block 16 and block 32 tying on one workload. The right size depends on the length histogram, and the histogram is measured, not assumed.

> **Misunderstanding 4 — "Used memory is what the server needs."** No. Used memory is what the tokens cost; reserved memory is what the allocator demands. The gap is fragmentation, and on short requests it can nearly double the bill. Budget by reserved memory, or budget by a number that has already been proven wrong.

> **Misunderstanding 5 — "If it fits now, it fits."** No. A request's cache grows with every token it generates. A 17-token request that fits now is a 1,017-token request a thousand steps later, holding 1,024 slots instead of 32. Admission must budget for the length the request will reach, not the length it has.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of pricing memory by hand before trusting a server to do it.

### Q1 · Beginner: price two requests

**Question.** A model has 16 layers, 4 KV heads, head dimension 64, and 2 bytes per number. The page size is 8. Two requests have lengths 10 and 40. Compute the used and reserved bytes.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** First the per-token price: $2 \times 16 \times 4 \times 64 \times 2 = 16384$ bytes per token. The used total is $(10 + 40) \times 16384 = 50 \times 16384 = 819200$ bytes. For the reserved total, round each length up to a multiple of 8: 10 rounds to 16, 40 stays 40, so the reserved slots are $16 + 40 = 56$, and the reserved bytes are $56 \times 16384 = 917504$.

The waste is $917504 - 819200 = 98304$ bytes, or 6 slots — all of them in the first request's last page.

**Answer.** Used 819,200 bytes; reserved 917,504 bytes. Check it in code: `memory([10, 40], 16, 4, 64, 2, 8)` returns `(819200, 917504)`.

**What this teaches.** The per-token price is one multiplication, and everything else is counting slots. If your hand calculation disagrees with the code, the disagreement is in the rounding, not in the formula — and the rounding is where the money is.

</details>

### Q2 · Calculation: how much context fits?

**Question.** In the Section 3 model — 32 layers, 8 KV heads, head dimension 128, 2 bytes per number — how many tokens of KV cache fit in 8 GiB, ignoring weights and everything else?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** One token costs 131,072 bytes. Eight GiB is $8 \times 2^{30} = 8589934592$ bytes. Divide: $8589934592 / 131072 = 65536$ tokens. The division comes out exact, which is no coincidence: 131,072 is $2^{17}$, so 8 GiB holds exactly $2^{16}$ tokens.

**Answer.** 65,536 tokens. And the same division, run backwards, is the admission check: a request that will grow to 100,000 tokens needs $100000 \times 131072 = 13107200000$ bytes, about 12.2 GiB, and does not fit in 8 GiB no matter how empty the card looks right now.

**What this teaches.** Admission is division, not intuition. A card's free memory divided by the per-token price is the token budget, and a request whose final length exceeds it must be rejected, queued, or split — before it starts, not after it has already consumed half the card.

</details>

### Q3 · Coding: implement and test the guards

**Question.** Add tests for invalid geometry, a negative length, and the zero-length edge case.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing a refusal is the same as in any validation test: call the function with the bad input, and assert that it raises the right error. The zero-length case is the interesting one, because it is the input that looks wrong and is actually legal — an empty request holds nothing, and the function must say so rather than raising.

```python
import unittest
from solution import memory

class TestGuards(unittest.TestCase):
    def test_invalid_geometry(self):
        with self.assertRaises(ValueError):
            memory([10], 0, 8, 128, 2, 16)
        with self.assertRaises(ValueError):
            memory([10], 32, 8, 128, 2, 0)

    def test_negative_length(self):
        with self.assertRaises(ValueError):
            memory([-1], 32, 8, 128, 2, 16)

    def test_zero_length(self):
        self.assertEqual(memory([0], 1, 1, 1, 2, 16), (0, 0))
```

Trace the first test: zero layers is not a model, and a page size of zero makes the ceiling division meaningless, so both must raise `ValueError`. The second test checks that a negative length is refused. The third checks the edge case in the other direction: a single empty request, with the smallest possible geometry, holds exactly zero bytes used and zero reserved — not an error, and not a page.

**What this teaches.** Guards are part of the contract, and the tests in [test_lab.py](test_lab.py) check them for exactly that reason. Notice what is not tested here: the function cannot detect a geometry that is valid but wrong — 8 KV heads passed in for a model that really has 32. That error lives in configuration, not in code, and no unit test can catch it. The defense is to derive the geometry from the model itself rather than typing it by hand.

</details>

### Q4 · Intermediate: choose a page size from a histogram

**Question.** You serve two workloads. Workload A has 1,000 requests, all of length 100. Workload B has 1,000 requests with lengths spread evenly over 1 to 1,000. For page sizes 8, 16, and 64, which workload cares more about the choice, and by how much?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Workload A first. Every request is 100 tokens. At block 8, each rounds to 104 slots and wastes 4; at block 16, each rounds to 112 and wastes 12; at block 64, each rounds to 128 and wastes 28. Total waste: 4,000 slots at block 8, 12,000 at block 16, 28,000 at block 64. In bytes at 131,072 per token, that is 524,288,000 bytes (500 MiB) at block 8, 1,572,864,000 bytes (1,500 MiB) at block 16, and 3,670,016,000 bytes (3,500 MiB) at block 64.

Workload B is different. With lengths spread evenly, the remainders spread evenly too, so the expected waste per request is $(B - 1) / 2$ slots from Section 8: 3.5 slots at block 8, 7.5 at block 16, 31.5 at block 64. Total waste for 1,000 requests: 3,500 slots, 7,500 slots, and 31,500 slots. In bytes: 458,752,000 (437.5 MiB), 983,040,000 (937.5 MiB), and 4,128,768,000 bytes (3,937.5 MiB).

Now compare. Going from block 8 to block 64 costs workload A an extra 24,000 slots and workload B an extra 28,000 slots — similar in absolute terms. But as a fraction of what the workloads use, the picture flips. Workload A uses 100,000 tokens, so block 64 wastes 28% of the used total; workload B uses about 500,500 tokens on average, so block 64 wastes only about 6.3%. **The short, uniform workload cares far more**, because its waste is a larger fraction of a smaller total.

**Answer.** Workload A, the uniform 100-token workload, is more sensitive: at block 64 it wastes 28,000 slots (28% of its used tokens), against workload B's 31,500 slots (about 6.3% of its used tokens). Verify the A numbers in code: `memory([100] * 1000, 32, 8, 128, 2, 64)` returns used 13,107,200,000 and reserved 16,777,216,000, a difference of 3,670,016,000 bytes.

**What this teaches.** The page-size decision is a measurement over your histogram, not a constant. Short, uniform requests are the worst case for large pages, and they are also the most common case in chat serving — which is why production page sizes stay small, and why the sweep in Section 6 is worth running on real traffic.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that the formula predicts a real engine's memory use?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a model, a dtype, and a page size. Generate a fixed set of request lengths, including the edge cases: length 0, length 1, length exactly one page, and length one token past a page boundary. Compute the formula's used and reserved bytes for the set. Then run the same lengths through a real engine with a fixed configuration, warm-up, and synchronized measurement, and record the engine's reported KV allocation at the same lengths.

Compare the two series length by length, and report the difference as a function of length — not as a single average, because a single average hides exactly the per-request rounding this chapter is about.

Separate the KV bytes from everything else in the measurement: weights, activations, and allocator metadata must be measured or subtracted independently, or the comparison is meaningless. Report the cases where the formula and the engine disagree, and classify each disagreement: shared prefixes, metadata overhead, a different page size in the engine's configuration, or growth during generation that the frozen lengths did not capture.

**Limits.** The formula is exact about an idealized allocator; a real engine is not that allocator. It may share prefixes, round differently, hold metadata per page, or reserve a growth margin. A match on one engine and one model does not transfer to another engine or another model. The formula's job is to give you a baseline that a measurement can be compared against — and a disagreement is a finding, not a failure, because it names the mechanism that the idealization left out. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

The weights are shared and the KV cache is per request, growing with every token, so serving is a memory-accounting problem before it is a compute problem. One token costs $2 \times L \times H_{kv} \times d \times b$ bytes, where $L$ is the layers, $H_{kv}$ is the KV heads, $d$ is the head dimension, and $b$ is the bytes per number — 131,072 bytes in the worked model.

Pages round each request up to a whole number of slots, wasting less than one page per request, and the waste is bounded by $N \times (B - 1)$ slots for $N$ requests at page size $B$. Page size trades fragmentation against bookkeeping, and the right size is measured on your length histogram, not assumed.

Grouped-query attention and dtype are the big multipliers: 2 KV heads cost one-sixteenth of 32, and FP32 costs twice BF16. And admission must budget for the length a request will reach, because a request that fits now is a larger request a thousand steps later.

**Self-check.** Can you compute the used and reserved bytes of two requests by hand, without looking at the table? Can you explain why a 17-token request wastes 15 slots at block 16, and why a 32-token request wastes none? Can you state the waste bound, the expected waste, and the assumption the average depends on?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 55-kv-memory --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into admission, preemption, and shared prefixes. Lesson 56 turns the no-sharing baseline into prefix caching — the point where two requests stop paying twice for the same tokens.
