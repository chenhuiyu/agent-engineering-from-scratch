# Prefix caching: paying once for the tokens everyone shares

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 55, especially KV memory accounting (Lesson 55)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have built a cache that reuses a shared prefix and proved, with tests, that it never leaks across tenants. Second pass: Sections 5–9, then change one variable at a time in [solution.py](solution.py): the namespace, the prefix length, the number of stored entries.

The mathematics in Sections 8 and 9 is why the cache key in Section 4 includes the namespace. Read them in that order and the key will feel earned rather than paranoid.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a shortcut](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete example, step by step](#chapter-section-3)
- [4. Building the cache](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: how much did the cache actually save?](#chapter-section-6)
- [7. From code to a key-value store](#chapter-section-7)
- [8. The mathematics of sharing](#chapter-section-8)
- [9. The cost of remembering, at scale](#chapter-section-9)
- [10. Exact, longest-prefix, and semantic](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a shortcut

Two requests contain the same token IDs, but the model version changed. Why can't they share a prefix entry?

![Three-panel example: Initial request — v1: (1, 2, 3) — Prefill and cache the prefix / Same version, new suffix — v1: (1, 2, 4) — Reuse cached prefix (1, 2) if available / Different version — v2: (1, 2, 3) — Matching IDs do not permit reuse](../../docs/diagrams/textbook/56-mobile-example.svg)
**Figure 56.1.** Matching IDs do not permit reuse.

Imagine you run the same chat service as the last chapter. One hundred customers arrive in the same hour, and every one starts with the same message: a two-thousand-token system prompt describing your shop, its policies, and its tone — followed by a short question of their own. Your server processes the system prompt, then the question, then generates the answer.

Here is the waste: the server processes those same two thousand tokens one hundred times. The system prompt never changes. The keys and values it produces never change. The work is identical on every request, and the server pays for it every time, because nothing remembers that it was already done.

The fix is to remember: when the first request finishes the system prompt, store its keys and values under a name describing exactly what was computed. The second request looks the name up, skips the repeated work, and starts where the first left off. That is prefix caching: paying once for the tokens everyone shares, and charging each request only for the tokens that are new.

But the word "same" is doing dangerous work in that paragraph. Two requests are the same only if every token matches and every relevant setting matches: the model, the tokenizer, the adapter, the position configuration, and the tenant allowed to see the result. Get any one wrong and the cache returns work belonging to a different computation — or a different customer. This chapter is about the reuse, and even more about the exact conditions under which reuse is safe.

> **Key idea.** A cached prefix is valid only when the tokens and the entire computation context match. Reuse is a correctness question before it is a speed question. If you remember one sentence from this chapter, remember that one.

The rest of the chapter is the engineering that makes reuse safe: what the cache key must contain, how the longest match is found, how the savings are measured honestly, and what happens when the cache fills.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later number will feel arbitrary.

### prefix

A prefix is the opening run of tokens of a request. Two requests share a prefix when their token sequences agree from the first token up to some length, and differ after it. The shared part is reusable; the differing tail is not.

### cache key

A cache key is the identity under which a computed prefix is stored. In this chapter it is the namespace plus the token sequence. If two computations have different keys, they are different computations, and their stored results must never mix.

### namespace

A namespace is the trusted identity of the execution context: the tenant, the model revision, the adapter, and any other setting that changes what the tokens mean. It is part of the key, not a label on the side. The same tokens under a different namespace are a different prefix.

### hit

A hit is a request whose opening tokens match a stored prefix. The hit length is the number of matching tokens — the tokens whose prefill work the request skips. A hit of zero means nothing was reused.

### eviction

Eviction is the removal of a stored prefix when the cache is full. An evicted prefix costs nothing to lose except the work of recomputing it. A prefix that is still in use must never be evicted while a request depends on it, which is why real caches pin what they are using.

Notice what is missing from these definitions. There is no mention of a particular serving engine, a particular eviction policy, or a particular data structure. That is deliberate. The reuse is a key-matching idea, not a hardware idea. You can understand all of it with token tuples standing in for KV tensors, no GPU, no account. That is what this chapter does.

One more distinction, because it prevents a common confusion later: **a cache hit is not a saved response**. The cache stores intermediate computation — keys and values for the shared tokens — not answers. The request still generates its own answer from its own suffix. Reusing a prefix changes what the model has already processed; it never changes what the model will say about the new part.

<a name="chapter-section-3"></a>

## 3. One complete example, step by step

Let us watch two requests go through a cache. The cache already holds one entry: under the namespace `("A", "v1")`, the token sequence `[1, 2, 3]`. A new request arrives under the same namespace with tokens `[1, 2, 4]`. Here is the whole run:

Walk through it slowly, because every later section refers back to this example.

The new request's tokens are `[1, 2, 4]`. The cache compares them, position by position, with the stored `[1, 2, 3]`. Position 0: 1 matches 1. Position 1: 2 matches 2. Position 2: 4 does not match 3, so the comparison stops. The longest matching prefix has length 2, and the request reuses 2 tokens; the third token, 4, is new, and its prefill work is done fresh.

Now change one thing: the same tokens `[1, 2, 3]` arrive under the namespace `("B", "v1")`. The tokens match perfectly — but the namespace does not, so the cache returns 0. Nothing is reused. The tenant changed, and the cache treats the request as if it had never seen those tokens. That zero is the most important number in this chapter, because it is the cache refusing to leak one tenant's computation to another.

Change a different thing: the same tokens arrive under `("A", "v2")`. Again the tokens match, and again the cache returns 0. The model revision changed, and a prefix computed by v1 is not a prefix computed by v2. The cache does not know whether v2 would produce the same keys and values, and it does not guess — it recomputes.

| New request | Namespace | Tokens | Reused | Why |
|---|---|---|---|---:|
| 1 | `("A", "v1")` | `[1, 2, 4]` | 2 | First two tokens match, third differs |
| 2 | `("B", "v1")` | `[1, 2, 3]` | 0 | Tokens match, namespace does not |
| 3 | `("A", "v2")` | `[1, 2, 3]` | 0 | Tokens match, model revision does not |
| 4 | `("A", "v1")` | `[1, 2, 3, 5]` | 3 | Whole stored prefix matches, one new token |

Three things in this table deserve attention.

First, **the reuse is the longest matching prefix, not an all-or-nothing match**. Request 1 reuses 2 tokens even though its third token differs. Request 4 reuses all 3 stored tokens even though it has a fourth token the cache has never seen. A cache that only recognized exact whole-sequence matches would return 0 for both, throwing away most of the savings. The longest-prefix rule is what makes the cache useful on real traffic, where requests share an opening and diverge.

Second, **the namespace is checked before the tokens matter**. Requests 2 and 3 have perfect token matches and reuse nothing, because the namespace check comes first in the logic of the key. A cache that compared tokens first and namespaces second would leak. The order of the checks is a safety property, not a style choice.

Third, **the cache in this chapter stores token tuples, not KV tensors**. The number it returns — 2, 0, 3 — is a count of tokens whose prefill work is skipped, in an idealized accounting. A real engine stores the keys and values themselves, and the skipped work is real compute. The counting is the same in both cases, which is why a ten-line cache over token tuples can teach the real mechanism. Section 9 returns to what the idealization leaves out.

![One shared-prefix trunk splitting into two branches, guarded by the namespace padlock](../../docs/diagrams/textbook/56-shared-trunk.svg)
**Figure 56.2.** The trunk is the shared prefix [1, 2]; branches 3 and 4 grow different leaves. The red padlock is namespace (A, v1): same tokens under a different namespace share nothing.

Now scale the same idea up, because the small numbers hide how much is at stake. A two-thousand-token system prompt shared by one hundred requests is $100 \times 2000 = 200000$ tokens of prefill without a cache, and 2000 tokens with a perfect one — the first request pays for the prompt, and the other ninety-nine pay nothing for it.

That is a 99% saving in prefill tokens, and it is the reason prefix caching is the first optimization a serving team builds. But it is also a 99% saving that vanishes the moment the namespace is wrong, which is why the rest of this chapter is about the key.

<a name="chapter-section-4"></a>

## 4. Building the cache

Here is the complete cache. Fifteen lines, and you should read every one of them, because there is nothing else hiding behind it — no hidden state, no approximation, no magic.

```python
class Cache:
    def __init__(self):
        self.entries = {}
    def add(self, namespace, tokens):
        t = tuple(tokens)
        self.entries.setdefault(namespace, set()).add(t)
    def reused(self, namespace, tokens):
        t = tuple(tokens); best = 0
        for old in self.entries.get(namespace, ()):
            n = 0
            for a, b in zip(old, t):
                if a != b: break
                n += 1
            best = max(best, n)
        return best
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`self.entries = {}` creates the store: a dictionary from namespace to a set of stored token tuples. The namespace is the outer key, and that placement is the whole safety design: entries under different namespaces live in different sets, and no lookup ever crosses from one set to another. A bug that mixed them would be a leak, and the structure makes that bug hard to write.

`def add(self, namespace, tokens)` stores a prefix. `t = tuple(tokens)` converts the incoming tokens to a tuple first, because tuples are hashable and lists are not — a set can hold tuples, and the cache needs the set for membership. `self.entries.setdefault(namespace, set()).add(t)` creates the namespace's set if it does not exist yet, then adds the tuple.

Adding the same tuple twice is harmless: a set holds each value once. Adding a shorter prefix alongside a longer one is also harmless, and it matters, because the longest-match search needs every stored prefix, not just the longest one.

`def reused(self, namespace, tokens)` answers the question "how many of these tokens are already cached?" `t = tuple(tokens); best = 0` prepares the query and the running answer. `for old in self.entries.get(namespace, ())` walks only the entries under the queried namespace — and if the namespace has never been seen, `.get` returns an empty tuple, so the loop runs zero times and the answer stays 0. That empty case is the namespace check from Section 3, expressed as a dictionary lookup: an unknown namespace reuses nothing.

The inner loop is the prefix comparison itself. `for a, b in zip(old, t)` walks the stored prefix and the new request side by side. `if a != b: break` stops at the first difference — everything after it is not shared, however much happens to match later. `n += 1` counts only the matching positions before that break. `zip` stops at the shorter sequence, so a stored prefix shorter than the request compares cleanly, and vice versa.

`best = max(best, n)` keeps the longest match found across all stored entries, and `return best` hands it back. The maximum matters because the cache may hold several prefixes under one namespace — a short one and a long one that extends it — and the request should reuse the longest. The test suite checks exactly this: after adding `[1, 2]` and `[1, 2, 3, 4]` under the same namespace, a request `[1, 2, 3, 5]` reuses 3, not 2, because the longer stored prefix matches further.

### Trying it with the worked example

Run the example from Section 3 through the cache and check every number by hand first:

```python
c = Cache()
c.add(("A", "v1"), [1, 2, 3])
assert c.reused(("A", "v1"), [1, 2, 4]) == 2
assert c.reused(("B", "v1"), [1, 2, 3]) == 0
assert c.reused(("A", "v2"), [1, 2, 3]) == 0
```

Trace it by hand before you run it. The first query compares `[1, 2, 3]` with `[1, 2, 4]`, matches twice, and stops at the third position. The second query looks up the namespace `("B", "v1")`, finds no entries, and returns 0 without comparing a single token. The third does the same for `("A", "v2")`. Run the tests with `python scripts/check.py 56-prefix-cache --exercise`.

### What this code is not

This is not a production cache. It has no size limit, so it grows forever, and no eviction, so nothing is ever removed. It stores token tuples, not KV tensors, so it measures reuse without performing it. And its lookup is a linear scan over every stored entry under a namespace — fine for a teaching cache, far too slow for a real one. Section 9 covers what production adds, and what each addition costs.

It is also not a semantic cache. It matches exact token sequences, and nothing else. Two requests that mean the same thing in different words share no prefix, and this cache correctly returns 0 for both. Reusing by meaning is a different mechanism, with different correctness conditions, and it is not this chapter.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A cache that only works when the keys are honest is a demo. The interesting part of this design is what happens when the key is wrong, because a wrong key does not fail loudly — it returns the wrong computation, quickly, with confidence. There are four failure modes in the key, and two gaps outside it.

**Cross-tenant reuse.** Two tenants send the same tokens, and the cache serves one tenant's stored prefix to the other. The result is not merely wrong; it is a leak: the cached keys and values were computed for a request the second tenant was never allowed to see, and the generated answer may carry information from it.

The defense is structural, not procedural: the namespace is part of the key, and the lookup never crosses namespaces. A cache that checked the namespace "usually" would leak on the day someone forgets. The code in Section 4 cannot forget, because the dictionary lookup makes the check.

**Version mismatch.** The model is redeployed, the tokenizer updated, or an adapter swapped, and the cache keeps serving prefixes computed under the old configuration. The tokens match exactly, so a token-only key would hit — and the hit would be wrong, because the same tokens under a new model produce different keys and values.

The defense is the same as for tenants: the model revision and the adapter are part of the namespace, and a new revision starts with an empty cache. The cost is real — every deployment invalidates the cache, and the first requests after a deploy pay full prefill — but the alternative is silent corruption.

**Tokenizer mismatch.** Two requests carry the same text but were tokenized differently, perhaps by different tokenizer versions or different settings. The token sequences differ, so an exact-prefix cache returns a shorter match than the text suggests, or none at all. This failure is safe — it wastes work rather than corrupting results. The lesson is that the cache's unit is the token, not the text, and any claim about sharing must be stated in tokens.

**A mutable namespace.** The code trusts the namespace it is given. If the caller builds it from mutable state — a configuration object that changes after the entry is stored, a tenant label that is overwritten — then two different computations can end up under one key, or one computation under two.

The teaching cache treats the namespace as an opaque, hashable identity and never inspects it, which is correct only if the caller guarantees it is stable. In production, the namespace is built once, from frozen configuration, and the construction is tested.

The two gaps are more important than the four failures, because the code cannot warn you about them.

**Unbounded growth.** The cache has no size limit. Every distinct prefix ever added stays forever, and the memory grows with the number of distinct prefixes rather than with the traffic. In a real engine, the stored material is KV tensors, not token tuples, so the growth is measured in gigabytes — Lesson 55's accounting applies to every cached token. A production cache needs a byte budget and an eviction policy, and Section 9 covers both.

**Hit rate is not savings.** A cache can report a high hit rate while saving almost nothing, and Section 6 is entirely about that confusion. The code returns a count of reused tokens, and that count is the honest measure. Any summary that replaces it with a percentage of requests has already thrown away the information that matters.

> **Common mistake.** Treating a cache hit as proof that the computation was correct. A hit proves that the tokens matched and the namespace matched. It proves nothing about whether the namespace was built correctly, whether the model has changed since the entry was stored, or whether the caller passed the tenant they meant to pass. The cache can only check what is in the key; everything outside it is the caller's responsibility, and the caller is where the bugs live.

<a name="chapter-section-6"></a>

## 6. The hard question: how much did the cache actually save?

So far the cache's value has been obvious: reuse 2 tokens, skip 2 tokens of prefill. But the obvious case hides the measurement question, and the measurement question is where serving teams fool themselves. Consider two requests. The first has 1,000 tokens. The second has 10 tokens. The second request reuses all 10 of its tokens from the first — a perfect hit, every token saved. How well did the cache do?

Count it two ways. By request, one of the two requests hit, so the hit rate is $1 / 2 = 0.5$, or 50%. By tokens, the cache saved 10 tokens out of $1000 + 10 = 1010$ tokens of prefill, so the saved fraction is $10 / 1010 \approx 0.0099$, or just under 1%. Both numbers are correct; they measure different things, and the difference between them is the whole lesson.

Now the counterexample that breaks the naive reading. A dashboard reports a 50% hit rate, and the team concludes the cache is saving half the prefill work. It is saving 1%, because the hitting request is a hundred times shorter than the missing one. The hit rate counts requests; the savings count tokens. When requests have wildly different lengths — and in production they always do — the two numbers diverge, and the divergence can be as large as the length ratio.

![A tall bucket for the 50% request hit rate beside a nearly empty bucket for the 1% token saving](../../docs/diagrams/textbook/56-two-buckets.svg)
**Figure 56.3.** One of two requests hit (50%), but only 10 of 1010 tokens were saved (1%). Hit rate counts requests; savings count tokens.

Here is the same confusion in the other direction. Two requests share a 1,000-token prefix, with suffixes of 20 and 30 tokens. The second request is 1,030 tokens long and reuses 1,000 of them, so its saved fraction is $1000 / 1030 \approx 0.971$, or 97.1% of its own prefill.

One request hit, one missed, so the hit rate is again 50% — the same 50% as before, describing a completely different outcome. The hit rate cannot distinguish a cache saving 1% from one saving 97%. The saved-token fraction can, and that is why it is the number to report.

> **Key idea.** Report saved prefill tokens, not hit rate. Hit rate counts requests; savings count tokens. A cache that hits every short request and misses every long one has a wonderful hit rate and a negligible saving. If you remember one measurement rule from this chapter, remember that one.

There is a second measurement trap, subtler than the first. The teaching cache counts reused tokens, and the natural next step is to convert tokens into time: 1,000 reused tokens must mean a faster first token. It does not, or at least not proportionally. Time to first token depends on the engine, the batch, the hardware, and whether the cached prefix was on the fast path at all.

A thousand reused tokens in the idealized accounting is a thousand tokens of work skipped; the wall-clock saving is a separate measurement, made on the real engine, smaller whenever the lookup, the memory transfer, or the scheduling overhead eats into it. Report the token count as a token count, and measure latency separately.

Conflating the two is how a 97% token saving becomes a press release about a 97% faster system that nobody can reproduce.

<a name="chapter-section-7"></a>

## 7. From code to a key-value store

Up to now we have talked about the cache as a class. Step back and describe it as a key-value store, because the store makes the design's promises explicit — and explicit promises can be tested.

Represent the state as a mapping from keys to stored prefixes, where each key is a pair: the namespace and the token sequence. The store has a small set of operations, and every line of the code maps to exactly one of them:

| Operation | Effect | Invariant |
|---|---|---|
| Store prefix | Add `(namespace, tokens)` to the store | The same key always maps to the same stored prefix |
| Look up prefix | Return the longest stored prefix under the namespace | Never return a prefix from another namespace |
| Match prefix | Compare position by position, stop at the first difference | The returned length never exceeds the true shared prefix |
| Evict prefix | Remove a stored entry | Never evict a prefix a live request depends on |

Read the invariant column as a list of promises. Each one is a property you can write a test for. "Never return a prefix from another namespace" is a test: store under `("A", "v1")`, query under `("B", "v1")`, and check that the answer is 0. "The returned length never exceeds the true shared prefix" is a test: store `[1, 2, 3]`, query `[1, 2, 4]`, and check that the answer is exactly 2 — not 3, and not a number that counts the matching token after the mismatch. "Never evict a prefix a live request depends on" is a test the teaching cache cannot run, because it has no eviction at all — which is itself a statement about the code's scope.

The function in Section 4 implements the first three operations for a frozen moment: given the stored entries right now, how long is the longest match. It does not model eviction, pinning, or capacity — which is why it is a teaching cache, not a production one. Production wraps the same matching logic in a policy: a byte budget, an eviction rule, a pin count. That policy is where the real engineering lives.

One more detail deserves a second look: the store's key is the namespace plus the full token sequence, and the lookup compares whole sequences. That is the simplest correct design, and also the slowest one that works: every lookup scans every stored entry. A real engine indexes the prefixes in a radix tree — a trie sharing the common stems, so a lookup walks down one path instead of scanning all entries.

The tree changes the cost of the lookup, not the meaning of a match. That distinction is the subject of Section 9.

<a name="chapter-section-8"></a>

## 8. The mathematics of sharing

Everything so far has been about one cache and a few requests. Now step back and derive the savings in general, because the general form is what lets you predict the value of a cache for a workload you have never measured.

Start with one pair of requests. The first has length $L_1$ and the second $L_2$, and they share a prefix of length $P$ — the number of leading tokens the two sequences agree on. Without a cache, the prefill work is $L_1 + L_2$ tokens. With a cache, the first request pays $L_1$ and the second pays $L_2 - P$, because the shared prefix is skipped. The saved tokens are $P$, and the saved fraction of the total prefill is:

$$f = \frac{P}{L_1 + L_2}$$

Here $f$ is the fraction of prefill tokens saved, $P$ is the shared prefix length, and $L_1$ and $L_2$ are the two request lengths. Work it out for the numbers you already know. For $L_1 = 1000$, $L_2 = 10$, and $P = 10$: $f = 10 / 1010 \approx 0.0099$.

For $L_1 = 1020$, $L_2 = 1030$, and $P = 1000$: $f = 1000 / 2050 \approx 0.488$. For the second request alone, the saving is $1000 / 1030 \approx 0.971$ — the same shared prefix, three different fractions, depending on what you put in the denominator. The denominator is the measurement decision, and Section 6 showed why it matters.

Now a chain of requests, because real traffic is a chain, not a pair. Suppose $N$ requests share a prefix of length $P$, each with its own suffix of length $S$. Without a cache, the total prefill is $N \times (P + S)$ tokens. With a perfect cache, the first request pays $P + S$ and each later one pays only $S$, so the total is $P + N \times S$. The saved tokens are $(N - 1) \times P$, and the saved fraction is:

$$f = \frac{(N - 1) \times P}{N \times (P + S)}$$

Here $f$ is the saved fraction, $N$ is the number of requests, $P$ is the shared prefix length, and $S$ is the suffix length. Check it against a concrete case: three requests sharing a 500-token prefix, with total lengths 600, 700, and 800. The suffixes are 100, 200, and 300, so the average suffix is 200.

Without a cache the total is $600 + 700 + 800 = 2100$ tokens. With a cache it is $600 + 200 + 300 = 1100$ tokens, because the second and third requests each skip the shared 500. The saved tokens are 1000, and the saved fraction is $1000 / 2100 \approx 0.476$.

The formula with the average suffix gives $(3 - 1) \times 500 / (3 \times 700) = 1000 / 2100 \approx 0.476$ — the same answer, as it should be.

Now the limit, because it shows where the value concentrates. As $N$ grows large, the saved fraction approaches $P / (P + S)$: the fraction of each request that is shared. If the shared prefix is 2,000 tokens and the suffix is 100, that limit is $2000 / 2100 \approx 0.952$ — nearly everything is saved.

If the shared prefix is 100 tokens and the suffix is 2,000, the limit is $100 / 2100 \approx 0.048$ — nearly nothing is saved. **The cache's value is the shared fraction of the request, not the number of requests.** Ten thousand requests sharing a 10-token greeting save less than ten requests sharing a 2,000-token document, and any capacity decision that counts requests instead of tokens will get this exactly backwards.

Now the assumptions. The derivation assumed the shared prefix is identical in tokens and namespace, that the cache never evicts, and that the first request's prefix is still stored when the later ones arrive. Real traffic violates the third constantly: prefixes age out, caches fill, and a request that arrives after an eviction pays full prefill.

So the formula is an upper bound — the value of a perfect cache — and a real cache earns some fraction of it, set by its capacity, its eviction policy, and the arrival order. The formula's job is to tell you what is possible, so a measurement can tell you how much you actually captured.

<a name="chapter-section-9"></a>

## 9. The cost of remembering, at scale

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the cache costs to run, and what it costs to keep.

First, the lookup. The teaching cache scans every stored entry under a namespace and compares tokens one by one. If there are $E$ entries and the longest prefix has length $L$, the work is proportional to $E \times L$ in the worst case — every entry compared against the full query.

For ten thousand stored prefixes under one tenant, that is ten thousand comparisons per request, and the lookup that was supposed to save time starts costing it. A radix tree fixes the scaling: it stores the shared stems once, so a lookup walks down a single path of length $L$ and costs proportional to $L$, not $E \times L$.

The tree is the standard answer, and it is worth noticing what it does not change: the match it finds is the same longest prefix, the namespace rule is the same, and the saved-token arithmetic of Section 8 is untouched. The data structure changes the cost, not the meaning.

Second, the storage. The teaching cache stores token tuples, which are small. A real cache stores the keys and values for every cached token, and Lesson 55 priced those: at 131,072 bytes per token, a 1,000-token cached prefix costs $1000 \times 131072 = 131072000$ bytes, or 125 MiB, of device memory.

A cache holding a hundred such prefixes holds 12.5 GiB — memory unavailable for active requests. That is the real trade-off: **every cached token is memory that cannot serve a live request**, and the cache earns its keep only when the prefix is reused often enough to justify the space.

A prefix reused a hundred times is cheap; one stored once and never requested again is pure waste, and a cache without eviction accumulates exactly that waste.

Third, the eviction. A production cache has a byte budget, and when it is full something must go. The standard policy is least-recently-used: evict the prefix that has gone longest without a hit. It is simple and usually good enough, but it has a failure mode worth knowing: a scan of one-off requests, each with a long unique prefix, can flush everything valuable, one eviction at a time.

The defense is pinning — a request actively using a prefix holds a reference count on it, and eviction may not remove a pinned entry — and admission: a prefix is stored only when long enough, or requested often enough, to be worth the space. Both are policies layered on the matching logic, and neither changes what a match means.

![A cache tree with LRU scissors about to cut the branch untouched longest, while the pinned branch is safe](../../docs/diagrams/textbook/56-prune-tree.svg)
**Figure 56.4.** The trunk is the shared stem; each leaf is a different suffix. LRU cuts the branch untouched longest; the padlocked branch is pinned and safe.

Notice the pattern across Sections 8 and 9. Both are the same argument: a small per-unit quantity — a shared prefix, a lookup step, a cached token — multiplied across a dimension — requests, entries, memory — becomes a structural problem. The response is the same in both cases: do not just try harder. Change the structure — a tree instead of a scan, a budget instead of unbounded growth, pinning instead of blind eviction, and a measurement in tokens instead of requests. That is what caching engineering is.

<a name="chapter-section-10"></a>

## 10. Exact, longest-prefix, and semantic

Three ways to reuse past work, and choosing between them is the first architectural decision in any caching design.

An **exact-hash** cache stores whole requests under a hash of their full token sequence, and hits only when a new request matches a stored one completely. It is simple and fast, and its weakness is the one from Section 3: it returns 0 for a request that shares 999 of 1,000 tokens and differs on the last one. On real traffic, where requests share an opening and diverge, exact hashing throws away most of the savings.

A **longest-prefix** cache stores prefixes and returns the longest match — this chapter's design. It captures the shared stem and recomputes only the differing tail. Its weakness is the lookup cost from Section 9: finding the longest match is more work than hashing a whole sequence, and it needs a tree to stay fast. Longest-prefix is the standard answer in production serving, and this chapter's cache is its smallest form.

A **semantic** cache stores past answers keyed by meaning, and reuses an answer when a new question means the same thing as an old one. It can save an entire generation, not just a prefill. Its weakness is that meaning is a judgment, not a measurement: two questions that look the same can deserve different answers, and a wrong reuse serves one customer another customer's answer — silently. Its correctness condition is a similarity threshold that no test can verify in general.

These three compose: a longest-prefix cache can sit in front of a semantic cache, and an exact hash can be a fast path inside a prefix tree. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with longest-prefix matching on exact tokens. Add semantic reuse only when a measured class of requests repeats by meaning rather than by tokens, and only with a threshold whose failures you have seen and priced.

The common failure is the reverse: reaching for semantic caching because it sounds more intelligent, and discovering that the failures are silent, the threshold is untestable, and the savings were available from exact tokens all along. A shared system prompt is not a semantic problem. It is a prefix.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real correctness or real money.

> **Misunderstanding 1 — "A cache hit means the answer is cached."** No. A prefix hit reuses intermediate computation — keys and values for the shared tokens. The request still generates its own answer from its own suffix. Serving a cached answer is a different mechanism, with different correctness conditions, and confusing the two is how one customer receives another customer's response.

> **Misunderstanding 2 — "Hit rate measures the savings."** No. Hit rate counts requests; savings count tokens. Section 6 showed a 50% hit rate saving 1% of prefill tokens, and the same 50% saving 97%. Report saved prefill tokens, and measure latency separately. A hit rate is a dashboard number, not a savings number.

> **Misunderstanding 3 — "The same tokens are always reusable."** No. The same tokens under a different tenant, model revision, or adapter are a different computation. The namespace is part of the key, and a cache that compares tokens without it leaks or corrupts. Reuse is safe only when the whole computation context matches.

> **Misunderstanding 4 — "A bigger cache is always better."** No. Every cached token is device memory that cannot serve a live request — 125 MiB for a 1,000-token prefix in the Lesson 55 model. A cache without a budget accumulates prefixes nobody will ever request again. The right size is set by reuse frequency, not available memory.

> **Misunderstanding 5 — "Caching is free speed."** No. The lookup costs time, the storage costs memory, the invalidation after a deploy costs a cold start, and a wrong hit costs correctness. Caching trades one cost for another, and the trade is worth it only when the shared fraction of the traffic is large enough — a measurement, not an assumption.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a cache key by hand before trusting it.

### Q1 · Beginner: trace the longest match

**Question.** A cache holds, under the namespace `("sys", "v3")`, the prefixes `[7, 8, 9, 10]` and `[7, 8]`. What does `reused` return for each of these queries: `("sys", "v3")` with `[7, 8, 9, 11]`; `("sys", "v3")` with `[7, 8, 9, 10, 11]`; `("sys", "v4")` with `[7, 8, 9, 10]`; `("sys", "v3")` with `[7, 9]`?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Take them one at a time, comparing position by position against each stored prefix and keeping the longest match.

The first query, `[7, 8, 9, 11]`, against `[7, 8, 9, 10]`: positions 0, 1, and 2 match (7, 8, 9), position 3 differs (11 against 10), so the match is 3. Against `[7, 8]` it is 2. The longest is 3.

The second query, `[7, 8, 9, 10, 11]`, against `[7, 8, 9, 10]`: all four stored tokens match, and the query has one more token the cache has never seen. The match is 4 — the whole stored prefix, with the new token computed fresh. Against `[7, 8]` it is 2. The longest is 4.

The third query has the same tokens as the first stored prefix, but the namespace is `("sys", "v4")`, which the cache has never seen. The lookup finds no entries, and the answer is 0 without comparing a token.

The fourth query, `[7, 9]`, against `[7, 8, 9, 10]`: position 0 matches (7), position 1 differs (9 against 8), so the match is 1. Against `[7, 8]` it is also 1. The longest is 1.

**Answer.** 3, 4, 0, and 1. Check it in code:

```python
c = Cache()
c.add(("sys", "v3"), [7, 8, 9, 10])
c.add(("sys", "v3"), [7, 8])
assert c.reused(("sys", "v3"), [7, 8, 9, 11]) == 3
assert c.reused(("sys", "v3"), [7, 8, 9, 10, 11]) == 4
assert c.reused(("sys", "v4"), [7, 8, 9, 10]) == 0
assert c.reused(("sys", "v3"), [7, 9]) == 1
```

**What this teaches.** The match stops at the first difference, the namespace is checked before any token is compared, and a stored prefix shorter than the query still matches fully. If your hand trace disagrees with the code, the disagreement is in one of those three rules — each a safety property, not a detail.

</details>

### Q2 · Calculation: hit rate against saved tokens

**Question.** Two requests arrive. The first has 1,000 tokens, the second has 10 tokens, and the second reuses all 10 of its tokens from the first. What is the hit rate, and what fraction of prefill tokens did the cache save? Why do they disagree?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** By request: one of the two requests hit, so the hit rate is $1 / 2 = 0.5$, or 50%. By tokens: the cache saved 10 tokens out of $1000 + 10 = 1010$ tokens of prefill, so the saved fraction is $10 / 1010 \approx 0.0099$, or just under 1%.

They disagree because the hitting request is a hundred times shorter than the missing one: the hit rate weights requests equally, the saved fraction weights them by length. When lengths differ by a factor of 100, the two measures differ by nearly the same factor.

**Answer.** Hit rate 50%; saved fraction about 0.99%. The cache saved almost nothing, and the hit rate is the number that hides it.

**What this teaches.** Report saved prefill tokens, not hit rate. A cache that hits every short request and misses every long one has a wonderful hit rate and a negligible saving — visible only by counting tokens. The same arithmetic on the shared-prompt case from Section 6 gives the opposite result: a 1,000-token shared prefix on a 1,030-token request saves 97.1% of that request's prefill, and the hit rate of 50% hides that too.

</details>

### Q3 · Coding: implement and test isolation

**Question.** Add tests for namespace isolation, overlapping prefixes, and the empty-query edge case.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing isolation is a test that would pass if the cache leaked and fail if it does not: store under one namespace, query under another, and assert the answer is 0. The overlapping-prefix test checks that the cache keeps the longest match, not the first one it finds. The empty-query test checks the boundary: a request with no tokens shares no prefix with anything, and the answer must be 0 rather than an error.

```python
import unittest
from solution import Cache

class TestIsolation(unittest.TestCase):
    def test_namespaces(self):
        c = Cache()
        c.add(("A", "v1"), [1, 2, 3])
        self.assertEqual(c.reused(("A", "v1"), [1, 2, 4]), 2)
        self.assertEqual(c.reused(("B", "v1"), [1, 2, 3]), 0)
        self.assertEqual(c.reused(("A", "v2"), [1, 2, 3]), 0)

    def test_overlap(self):
        c = Cache()
        c.add("a", [1, 2])
        c.add("a", [1, 2, 3, 4])
        self.assertEqual(c.reused("a", [1, 2, 3, 5]), 3)

    def test_empty(self):
        c = Cache()
        c.add("a", [1, 2, 3])
        self.assertEqual(c.reused("a", []), 0)
        self.assertEqual(c.reused("missing", [1, 2, 3]), 0)
```

Trace the first test: the same tokens under three namespaces give 2, 0, and 0. The second test stores a short prefix and a longer one that extends it, and the query must reuse 3 — the longer match — not 2. The third test checks both empty cases: an empty query against a populated cache, and a populated query against an unknown namespace. Both must return 0, and neither may raise.

**What this teaches.** Isolation tests are negative tests: they assert that something did not happen. The test that stores under `("A", "v1")` and queries under `("B", "v1")` is the most valuable test in this chapter, because it catches a leak. Notice what is not tested: whether the caller built the namespace correctly in the first place. The cache can only check what is in the key, and the key's construction is the caller's job.

</details>

### Q4 · Intermediate: bound the cache

**Question.** The teaching cache grows forever. Design a bounded version with a byte budget and an eviction policy, and say what you would measure to know whether it helps.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Start from the runnable minimal answer in [solution.py](solution.py): the same namespace-keyed matching, unchanged. Add a byte budget: each stored prefix costs its length in tokens times the per-token KV price from Lesson 55, and the cache refuses to store a prefix that would exceed the budget. When the budget is full, evict the least-recently-used unpinned prefix — the one whose last hit is oldest — and never evict a prefix a live request is using.

Track a pin count per entry: increment when a request starts using it, decrement when it finishes.

Measure three things on a frozen trace: saved prefill tokens, evicted bytes, and pinned-block failures — cases where every eviction candidate was pinned and the new prefix could not be stored. Compare against the unbounded cache on the same trace: the bounded cache should save nearly as many tokens while using a fixed amount of memory. If it saves far fewer, the budget is too small or the eviction policy is flushing valuable prefixes, and the trace will show which: a long tail of one-off prefixes is the usual cause.

Tune the budget on frozen traces — shared-prompt, near-match, and disjoint traffic — and measure saved tokens as well as memory used. Report both numbers, and let the service owner decide the trade-off.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that prefix caching improves a real serving system?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a request trace covering shared prompts, near matches, disjoint requests, and a tenant boundary that must never be crossed. For each request, record the token sequence, the namespace, and the expected reuse. Run the trace through the system twice — cache disabled, then enabled — keeping the model, hardware, and batching identical. Report saved prefill tokens, time to first token, the isolation result — zero reuse across the tenant boundary — and the memory the cache held at its peak.

For stochastic serving, use paired runs and record the engine version and the configuration, so the comparison measures the cache rather than the luck of a scheduling order. Prefer the token count as the primary metric and latency as secondary, because the token count is exact and latency depends on the engine. Invalidate the cache on a version change and measure the cold-start cost after it.

**Limits.** A frozen trace establishes mechanism behavior, not live-traffic value. A cache perfect on a replayed trace can still fail on real traffic with shifting prefixes, adversarial tenants, or a deployment that invalidates it at peak hour. Production requires online measurement of reuse, eviction, and isolation — none of which a frozen trace can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A cached prefix is valid only when the tokens and the entire computation context match, so reuse is a correctness question before it is a speed question. The key is the namespace plus the token sequence, and the lookup returns the longest match. Report saved prefill tokens, not hit rate: a 50% hit rate can mean 1% saved or 97% saved, depending on the lengths.

The saved fraction for a shared prefix of length $P$ across requests of lengths $L_1$ and $L_2$ is $P / (L_1 + L_2)$, and its value is the shared fraction of the request, not the number of requests. The lookup must scale with a tree rather than a scan, storage must fit a byte budget with eviction and pinning, and the namespace must be built once from frozen configuration.

And the cache stores intermediate computation, not answers — it changes what the model has already processed, never what it will say about the new part.

**Self-check.** Can you trace a longest-prefix match by hand, including the namespace check, without looking at the table? Can you explain why a 50% hit rate can hide a 1% saving, and which number to report instead? Can you state what a production cache adds — budget, eviction, pinning, a tree — and what each costs?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 56-prefix-cache --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into radix trees, eviction policy, and cross-tenant isolation. Lesson 57 turns reuse into prediction — speculative sampling, where the model guesses its own next tokens before verifying them.
