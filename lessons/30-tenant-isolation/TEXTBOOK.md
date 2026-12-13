# Tenant isolation: authorization before retrieval, on every query

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** L4 · **Suggested time:** 60–120 min with the exercises · **Prerequisites:** Lessons 09 and 16, especially retrieval (Lesson 09) and security boundaries (Lesson 16)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a retriever that returns only its own tenant's documents or explicitly public ones, and a concrete sense of what a filter in the wrong place can and cannot leak.

Second pass: Sections 5–9, then build the multi-tenant cache extension from the deep dive and change one scope at a time. The mathematics in Sections 6 and 8 is the reason the engineering in Sections 4 and 5 exists. Read them in that order and the prefilter will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A private document that scored 99](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the retriever](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: how do you prove nothing leaked?](#chapter-section-6)
- [7. From code to a state machine](#chapter-section-7)
- [8. The mathematics of ranking after filtering](#chapter-section-8)
- [9. The cost of remembering scope](#chapter-section-9)
- [10. Prefilter, postfilter, generation filter, separate indexes](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A private document that scored 99

A belongs to your tenant; B and C belong to others but score higher. If the user asks for the top two hits, what can the search return?

![Three-panel example: Candidate scores — B: .99  C: .91  A: .65 — Relevance is not authorization / Enforce isolation first — Only A: .65 remains — B and C never enter ranking / Top-two request — Return (A) — Do not fill the gap with private material](../../docs/diagrams/textbook/30-mobile-example.svg)
**Figure 30.1.** Do not fill the gap with private material.

Imagine you run a retrieval service shared by many customers. Each customer is a tenant: a company with its own documents, its own users, and its own secrets. Tenant A asks a question. The retriever searches all documents, ranks them by relevance, and returns the top few. Among them is a document belonging to tenant B, a contract with salary figures, and it matches tenant A's question almost perfectly — a relevance score of 99 out of 100. Tenant A's own best document scores 1.

What should the service return? The answer is obvious once you say it out loud: tenant B's document must never appear in tenant A's results, no matter how well it matches. Relevance is not authorization. A document that matches perfectly and belongs to someone else is not a good result; it is a leak.

But the obvious answer is not what a naive implementation does. A naive implementation retrieves the top results first and filters them afterwards: take the global top 5, remove the ones tenant A may not see, and return what is left. In the example above, the global top 5 are all tenant B's documents.

Filtering afterwards leaves tenant A with nothing — an empty result for a question she has a perfectly good document for. The filter was in the wrong place, and the wrong place cost both correctness and privacy at once.

> **Key idea.** Authorization is a data-plane invariant, not a display rule. Filter the candidates before ranking, never after it — and derive the tenant from trusted authentication, never from the request itself. If you remember one sentence from this chapter, remember that one.

That is the whole idea. The rest of this chapter is the engineering that makes it hold: how the filter is written, how a cache can undo it, how a public flag can be misread, and where the guarantees stop.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any index, any cache, or any code, there are five words. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later section will feel mysterious.

### tenant

A tenant is one customer of a shared system, with its own data, its own users, and its own authorization scope. Tenants share infrastructure; they must never share data.

### authorization

Authorization is the decision whether a given actor may access a given resource. It is enforced by the system, from trusted identity, before the resource is used — not by asking the actor, and not by hoping the model will not mention it.

### prefilter

A prefilter restricts the candidate set to authorized documents before ranking. Only authorized documents are scored, sorted, and returned. The ranking never sees an unauthorized document.

### postfilter

A postfilter ranks first and removes unauthorized documents afterwards. The ranking sees every document, and the filter can only subtract from a list that is already wrong.

### deny by default

Deny by default means that access is refused unless it is explicitly granted. A document is visible only if its owner is the requester, or it is explicitly marked public. Everything else — including documents with no owner at all — is invisible.

Notice what is missing from these definitions. There is no mention of a particular vector database, a particular cache, or a particular framework. That is deliberate. Tenant isolation is an authorization idea, not a vendor idea. You can understand all of it with a list of dictionaries and a Python function, no index, no cluster, no account. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: filtering before ranking is a correctness property, and filtering after ranking is a display property. A display filter can hide a document from the answer while the document still influenced the ranking, the cache, the scores, or the trace. The prefilter prevents the influence. Section 6 measures the difference.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a single query go through the whole path. Tenant `a` asks for the top 2 documents from a store holding three: `secret`, owned by tenant `b` with a score of 99; `mine`, owned by `a` with a score of 1; and `pub`, marked public with a score of 2. Here is the whole run, measured by running the reference code:

![Librarian hands the allowed books to reader A while the locked book stays on the shelf](../../docs/diagrams/textbook/30-librarian.svg)

**Figure 30.2.** The librarian hands the books the reader is allowed to see — mine (score 1) and public (score 2) — to reader A, while the locked book B only (score 99) stays on the shelf. The lock decides, not the score.

Walk through it slowly, because every later section refers back to this trace.

The retriever first decides which documents are candidates. `secret` is owned by `b`, and it is not marked public, so it is excluded — even though its score of 99 is the highest in the store. `mine` is owned by `a`, so it is a candidate. `pub` is marked public, so it is a candidate. The candidate set is `['mine', 'pub']`, and the secret document is gone before ranking begins. Nothing downstream — no sort, no cache, no trace — will ever see it.

Then the retriever sorts the candidates by score, descending, with ties broken by document ID, ascending. `pub` scores 2 and `mine` scores 1, so the order is `['pub', 'mine']`. The request asked for the top 2, and there are exactly 2 candidates, so both are returned: `['pub', 'mine']`.

Now tenant `b` asks for the top 1. The candidates for `b` are `secret`, which she owns, and `pub`, which is public. `secret` scores 99 and `pub` scores 2, so the order is `['secret', 'pub']`, and the top 1 is `['secret']`. Each tenant sees her own documents plus the public ones, and nothing else.

| Query | Candidates | Sorted order | Top-k returned |
|---|---|---|---|
| `a`, k=2 | `mine`, `pub` | `pub` (2), `mine` (1) | `['pub', 'mine']` |
| `b`, k=1 | `secret`, `pub` | `secret` (99), `pub` (2) | `['secret']` |

Three things in this table deserve attention.

First, **the highest-scoring document in the store is invisible to tenant `a`**. Its score of 99 is irrelevant, because the score is computed after the authorization decision, not before it. Relevance never overrides ownership. If your system lets a score of 99 beat an ownership check, the ownership check is decoration.

Second, **the sort is deterministic**. Two documents with the same score are ordered by their ID, ascending, so the same query always returns the same order. Determinism matters for debugging: a result that changes between identical runs is a result you cannot reproduce, and a leak you cannot reproduce is a leak you cannot prove you fixed.

Third, notice what does not happen. The retriever never asks the model which documents the tenant may see. It never reads a tenant ID from the query text, and never trusts a document's own claim about who owns it. **Authorization is decided from the document's stored owner field and its explicit public flag, against the authenticated actor.** The model can propose the query, but only the filter can decide the candidates. That separation is what makes the isolation enforceable rather than decorative.

Now consider the unhappy version of the same run. Suppose the retriever ranked first and filtered afterwards — the postfilter from Section 1. Measured on a store where tenant `a` owns one document scoring 1 and tenant `b` owns ten documents scoring 90 through 99: the global top 5 are all tenant `b`'s documents, and filtering afterwards leaves tenant `a` with nothing — an empty list.

The prefilter returns `['a1']`, the one document she owns. Same store, same query, same top-5 request: one returns her document, the other returns nothing. Section 6 proves why.

<a name="chapter-section-4"></a>

## 4. Building the retriever

Here is the complete retriever. It is five lines long, and you should read every one of them, because there is nothing else hiding behind it — no framework, no hidden state, no magic.

```python
def retrieve(actor,documents,k):
    if not isinstance(actor,str) or not actor or k<0: raise ValueError('request')
    allowed=[d for d in documents if d.get('owner')==actor or d.get('public') is True]
    return [d['id'] for d in sorted(allowed,key=lambda d:(-d['score'],d['id']))[:k]]
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The first line guards the request: `if not isinstance(actor,str) or not actor or k<0: raise ValueError('request')`. An actor that is not a string, or an empty string, is rejected. A negative `k` is rejected. Each of these is a shape check, and the shape is checked before anything else happens, because a retriever that runs on a malformed request is a retriever that can be confused about who is asking.

Note what it does not check: it does not verify that the actor exists, or that the actor is authenticated. Authentication happens before this function is called, and the function trusts its input. Section 5 returns to what that trust costs.

The second line is the prefilter: `allowed=[d for d in documents if d.get('owner')==actor or d.get('public') is True]`. A document is a candidate if its owner equals the actor, or if its `public` field is exactly `True`. Read the two conditions carefully, because each one carries a decision. `d.get('owner')==actor` uses `.get`, so a document with no owner field has an owner of `None`, which equals no actor — an ownerless document is invisible to everyone. `d.get('public') is True` uses `is`, not truthiness: a `public` value of `1` is not `True`, and a `public` value of `"yes"` is not `True`.

Only the explicit boolean `True` makes a document public. That strictness is deliberate, and Section 5 shows what it prevents.

The third line sorts and slices: `sorted(allowed,key=lambda d:(-d['score'],d['id']))[:k]`. The sort key is a pair: the negative score, so that higher scores come first, and the document ID, so that ties break alphabetically. The slice `[:k]` takes the first `k` after sorting — which is the prefilter's whole point. The top-k is taken from the authorized candidates, not from the global ranking, so the result is always full up to the number of authorized documents, and never padded with unauthorized ones.

Finally, the list comprehension `[d['id'] for d in ...]` returns only the document IDs, not the documents themselves. The IDs are the answer; the contents stay behind the boundary. Returning full documents would hand the caller data the filter had already decided she may see — which is fine here, since the filter already ran — but returning IDs keeps the interface minimal, and minimal interfaces leak less when they are later reused in a context where the filter did not run.

### Trying it with the lab trace

The test file [test_lab.py](test_lab.py) encodes the contract as three assertions. Trace them by hand before you run them:

```python
docs=[{'id':'secret','owner':'b','score':99},{'id':'mine','owner':'a','score':1},{'id':'pub','public':True,'score':2}]
assert retrieve('a',docs,2)==['pub','mine']
assert retrieve('b',docs,1)==['secret']
with self.assertRaises(ValueError): retrieve('',docs,1)
```

The first assertion is tenant `a` asking for the top 2: the candidates are `mine` and `pub`, sorted by score into `['pub', 'mine']`. The second is tenant `b` asking for the top 1: the candidates are `secret` and `pub`, and the top 1 is `['secret']`. The third is an empty actor, which raises `ValueError`. Run them with `python scripts/check.py 30-tenant-isolation`.

The edge cases are worth measuring too, because they show what the filter actually does. Measured by running the reference: `k = 0` returns `[]`, an empty list, not an error — asking for nothing returns nothing. `k = 99` against two candidates returns both, `['pub', 'mine']` — asking for more than exists returns what exists, not an error. `k = -1` raises `ValueError`.

A document with `public` set to `1` is excluded: measured, tenant `a` sees only `['real-pub']` from a store holding a `public: 1` document scoring 100, a `public: True` document scoring 50, and an unflagged document scoring 60 — the highest-scoring document in the store is invisible because its public flag is the integer `1`, not the boolean `True`.

A document with no owner and no public flag is excluded for everyone: measured, an orphan document returns `[]`. And three documents tied at a score of 5 return in ID order, `['a', 'm', 'z']` — the tie-break is alphabetical, not insertion order.

### What this code is not

This is not a vector index. Nothing here embeds, searches, or ranks by similarity; the scores are given. This is not authentication: nothing here proves who the actor is, and an actor string supplied by the model is not trusted identity. And this is not a production retriever — it scans every document on every query, it has no cache, no pagination, and no protection against a document that is missing its score field.

That spareness is the point. When you later use a real retrieval system, it will do many things at once: index documents, cache results, enforce quotas, log queries. Each of those features will be easier to understand because you have already seen the five lines underneath. Systems add scale. They do not change the filter: authorize first, rank second, return IDs.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A retriever that only works when everything goes right is a demo. The interesting part of the design is the failure exits, because a shared system meets far more scope confusions in production than clean queries. There are six failure points, and each one has a different honest response.

**Postfilter underfill.** The retriever ranks globally and filters afterwards. Measured: tenant `a` owns one document scoring 1, tenant `b` owns ten scoring 90 to 99, and the global top 5 are all `b`'s. Filtering afterwards returns `[]`; the prefilter returns `['a1']`. The postfilter does not merely risk a leak — it also returns an empty answer for a question with a perfectly good authorized document. The failure is silent, because an empty list looks like "no relevant documents," and nobody investigates an empty list.

**Cache key collision.** Tenant A and tenant B both have a document with `id = 7`, and the cache key is just the document ID. Tenant B's request caches A's document under key `7`, and tenant A's later request is served B's cached record. The fix is to scope the cache key: include the tenant, the resource version, and the relevant policy revision. A cache key that does not include authorization scope is a shared drawer with one label for two owners.

**Score leakage.** The retriever filters the documents but returns the scores, or the ranking positions, of the unfiltered set. Tenant A learns that a document scoring 99 exists, even though she cannot see it — and from the score, she may infer what it is about, or that it exists at all. Existence is information. A filtered answer must not carry the shape of the unfiltered one: no scores, no counts, no "5 results, 4 hidden."

**Truthy public flag.** A document carries `public: 1`, or `public: "yes"`, and a truthiness check treats it as public. The `is True` check exists to prevent exactly this: only the explicit boolean `True` makes a document public. Measured: a `public: 1` document scoring 100 is invisible to tenant `a`, while a `public: True` document scoring 50 is visible.

Data that arrives from another system — a JSON import, a migration, a sloppy writer — will carry `1` where you expected `True`, and the strict check is what stands between that sloppiness and a leak.

**Ownerless documents.** A document has no owner field. The `.get('owner')` returns `None`, which equals no actor, so the document is invisible to everyone — deny by default. That is the safe failure: an unowned document that nobody can see is a bug you can find, while an unowned document that everyone can see is a leak you may never notice.

**Untrusted actor.** The actor string comes from the request, or from the model, rather than from authentication. A caller who can set her own actor to `b` can read `b`'s documents, and the filter — correct as written — will happily serve them, because it was given a lie and told it was the truth.

The filter enforces authorization; authentication supplies the identity it enforces. **Test this by calling `retrieve` with actor `'b'` and watching it return `['secret']` — the function is correct, and the system is still broken, because the identity was never verified.**

> **Common mistake.** Treating the model's words as the authorization. A model that says "this document is public" is reporting a claim, not a field. The filter reads the stored `public` flag, and nothing else. If the flag lives only in generated text, there is nothing to check, and the correct response is to fix the data, not to parse the sentence harder. Text about authorization is not authorization.

One more detail deserves a second look: the error messages. The function raises `ValueError('request')` for an empty actor and a negative `k`, and nothing else. It never says "document not found" versus "document exists but you may not see it," because the distinction itself leaks existence. A generic error for both cases — the same message, the same timing, the same status — is the correct behavior, and Section 6 says why it matters for the count.

<a name="chapter-section-6"></a>

## 6. The hard question: how do you prove nothing leaked?

So far the chapter has said the prefilter prevents leaks, and now is the time to say what that claim means precisely enough to test. A leak is not a feeling; it is a set, and sets can be counted.

Let $A$ be the set of documents the actor is authorized to see — her own plus the explicitly public ones — and let $R$ be the set of documents the retriever returned. Here $A$ is the authorized set and $R$ is the returned set. The isolation invariant is $R \subseteq A$: every returned document is authorized.

The leak count is $|R \setminus A|$, the number of returned documents that are not authorized, where $\setminus$ reads as "excluding." **The invariant holds exactly when the leak count is zero.** That is a checkable fact: run the query, collect the returned IDs, and count how many fall outside the authorized set.

Any count above zero is a leak, and there is no partial credit — one leaked document is a leak.

Now measure the prefilter against the postfilter on recall, not just on leakage. Let $Rel$ be the set of authorized documents relevant to the query, and let $Ret$ be the returned set. Recall is $\text{recall} = \frac{|Ret \cap Rel|}{|Rel|}$, where $|Ret \cap Rel|$ is the number of returned documents that are both returned and relevant, and $|Rel|$ is the number of relevant authorized documents. The fraction reads as "how much of what you were allowed to find did you actually find."

Work it out for the measured example from Section 3. Tenant `a` has one relevant authorized document, `a1`, so $|Rel| = 1$. The prefilter returns `['a1']`, so $|Ret \cap Rel| = 1$ and $\text{recall} = \frac{1}{1} = 1$. The postfilter returns `[]`, so $|Ret \cap Rel| = 0$ and $\text{recall} = \frac{0}{1} = 0$.

Same store, same query, same top-5 request: the prefilter finds everything the tenant was allowed to find, and the postfilter finds nothing. The postfilter's recall is zero not because the tenant has no relevant documents, but because the ranking filled all five slots with unauthorized ones before the filter ran.

![Two funnels: filter first finds a1, rank first clogs and finds nothing](../../docs/diagrams/textbook/30-funnels.svg)

**Figure 30.3.** Filter first: five marbles pour through and a1 drops out. Rank first: the same five marbles clog the funnel and nothing comes out — recall 0.

Now the assumptions, because they matter as much as the formulas. The recall arithmetic assumed the relevance set is known — in the lab it is, because the fixtures are tiny and hand-built. In production, relevance is judged, not given, and a recall of 1 on a frozen fixture is not a recall of 1 on live traffic.

And the leak count assumes the returned IDs are the whole story: if scores, counts, or traces carry information about unauthorized documents, the leak count is zero while the leak is real. So $R \subseteq A$ is a necessary condition, not a sufficient one. Its value is what it motivates: test the invariant on every query path, including the cache path, the error path, and the background-job path — and audit the traces and the scores as well as the returned IDs.

There is one more limit to state plainly. The invariant covers one query against one store. It says nothing about a second system downstream — a cache, a log, a training set — that also holds the documents. Each of those needs its own scoping, and a system that filters in the retriever but not in the cache still leaks through the cache. **Isolation is not a property you buy once; it is a property you re-establish at every boundary.**

> **Key idea.** The invariant is $R \subseteq A$ and the leak count is $|R \setminus A| = 0$. The prefilter satisfies it by construction; the postfilter violates recall even when it satisfies the invariant — and a system that counts only leaks will miss the recall failure entirely.

<a name="chapter-section-7"></a>

## 7. From code to a state machine

Up to now we have talked about the retriever as code. It is useful to step back and describe it as a state machine, because the state machine makes the design's promises explicit — and explicit promises can be tested.

The request has five states: RECEIVED, AUTHENTICATED, SCOPED, RANKED, and RETURNED. RECEIVED means the query arrived. AUTHENTICATED means the actor's identity was established from a trusted source. SCOPED means the candidate set was restricted to authorized documents. RANKED means the authorized candidates were sorted. RETURNED means the top-k IDs were sent back. There is one more state, DENIED, for a request that fails authentication or validation — and a denied request returns a generic error, not a reason that leaks existence.

| Event | Transition | Invariant |
|---|---|---|
| Query arrives | — → RECEIVED | Record the request, not the actor's claim |
| Identity verified | RECEIVED → AUTHENTICATED | Actor from trusted auth, never from the request |
| Candidates filtered | AUTHENTICATED → SCOPED | Candidates $\subseteq$ authorized set |
| Authorized candidates ranked | SCOPED → RANKED | Ranking sees only authorized documents |
| Top-k returned | RANKED → RETURNED | Returned $\subseteq$ authorized set; leak count 0 |
| Auth or validation fails | — → DENIED | Generic error; no existence signal |
| Cache hit | AUTHENTICATED → RETURNED | Cache key includes tenant and policy version |

Read the invariant column as a list of promises. Each one is a property you can write a test for. "Candidates $\subseteq$ authorized set" is a test: build a store with an unauthorized high-scoring document and check that it never appears in the candidate set — the lab's first assertion does exactly this, because `secret` scoring 99 is absent from tenant `a`'s `['pub', 'mine']`. "Returned $\subseteq$ authorized set; leak count 0" is a test: collect the returned IDs and count how many fall outside the authorized set. "Cache key includes tenant and policy version" is a test: store the same document ID under two tenants and check that each tenant is served her own record.

A policy $\pi$ is not needed here, because nothing in this chapter proposes actions probabilistically. The filter is deterministic: given an actor and a store, the candidate set is fixed. That determinism is a feature. Tenant isolation moves the uncertainty out of the decision — there is no model choosing what is visible — and into the data, where the owner field and the public flag are explicit and checkable.

Production needs a few more states than this chapter's retriever. A permission can be REVOKED between the query and the return, and the retriever must recheck before serving a cached result, or invalidate the cache on revocation. A document can be DELETED, and a cached ID must not resurrect it.

And the request needs an AUDIT state: every query logs the actor, the returned IDs, and the policy version, so that a disputed access can be reconstructed — without logging the document contents, which would move the leak into the log.

> **Common mistake.** Treating a final answer as evidence about the world. Producing the text "here are your documents" does not prove the documents are yours. The text is a claim; the filter's candidate set and the audit log are the facts. If a user asked for a change, verify the final state and the authorization trace independently of whatever the model said. This is the same mistake as Lesson 06's silent danger, stated at the level of the whole system: text about actions is not actions.

<a name="chapter-section-8"></a>

## 8. The mathematics of ranking after filtering

Everything so far has been about one query and one leak. Now step back and ask what the prefilter costs, because a filter that is correct but too slow will be bypassed — and a bypassed filter is worse than a slow one, because it looks like protection while providing none.

Let $N$ be the number of documents in the store, and let $M$ be the number of authorized candidates for this actor, where $M \leq N$. Here $N$ is the store size and $M$ is the candidate count. The prefilter scans all $N$ documents once, which costs $O(N)$, and then sorts the $M$ candidates, which costs $O(M \log M)$.

The total is $O(N + M \log M)$, where $O$ reads as "on the order of." The postfilter also scans $N$ and sorts — but it sorts the global top-k, which costs $O(N \log k)$ in the worst case, and then filters. The two are the same order of magnitude; the prefilter is not slower in any way that matters.

Work it out for numbers you can feel. Take a store of $N = 1{,}000{,}000$ documents, and a tenant authorized to see $M = 1{,}000$ of them. The scan costs $1{,}000{,}000$ checks — one per document, each a comparison of two fields. The sort costs about $M \log_2 M = 1{,}000 \times \log_2 1{,}000 \approx 1{,}000 \times 10 = 10{,}000$ comparisons, because $\log_2 1{,}000$ is about $10$.

The scan dominates, and the scan is linear: doubling the store doubles the scan, nothing more. The expensive part of retrieval is the ranking over $M$, and the prefilter makes $M$ small — which is the opposite of expensive. Filtering before ranking does not cost performance; it saves it, because the ranker never sees the documents it was never allowed to return.

Now the cache, because the cache is where the arithmetic changes. A cache key must include the tenant, the resource version, and the policy version, so the number of cache entries multiplies by the number of tenants: $T$ tenants with the same query produce $T$ entries, where $T$ is the tenant count.

That is the price of isolation in the cache, and it is linear in $T$ — ten tenants cost ten entries, not a hundred. The alternative is one shared entry, which costs nothing in storage and everything in correctness, because the first tenant to fill it decides what every later tenant sees. **A shared cache entry is a leak with a hit rate.**

![Lockers A, B, C hold their own papers; the shared shelf spills papers](../../docs/diagrams/textbook/30-lockers.svg)

**Figure 30.4.** Lockers A, B, and C each hold their own papers; the open shelf labeled shared spills papers that belong to no one in particular. A shared shelf is a leak with a hit rate.

Now the assumptions. The arithmetic assumed the scan is a single pass and the sort dominates only when $M$ is large. Real systems violate both: the store is indexed, so the scan is not a scan at all but an index lookup scoped by tenant — which is faster, not slower — and the ranking is approximate, not exact, so the sort cost is not the real cost.

So $O(N + M \log M)$ is a teaching model, not a production measurement. Its value is what it motivates: push the filter into the index, so that unauthorized documents are never read from disk at all, and never let a performance argument move the filter after the ranking — because the ranking is where the leak happens, and moving the filter there is how the leak is built.

<a name="chapter-section-9"></a>

## 9. The cost of remembering scope

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the system remembers about authorization, and what remembering costs.

Look again at the code. Every query re-derives the candidate set from the documents themselves: it reads each document's owner and public flag, fresh, on every call. Nothing is cached, nothing is remembered, and nothing can go stale. That is the safest possible design, and also the slowest: the scan is $O(N)$ on every query, and a store of a million documents pays that scan a million times a day.

The usual answer is to cache the authorization decision — or better, to push it into the index, so that the query itself is scoped. But a cached decision can go stale: a permission revoked after the cache was filled is still served until the entry expires, and a document made public after the cache was filled is still hidden.

The staleness window is the time between the change and the invalidation, and during that window the cache serves the old answer. **The cache trades correctness for speed, and the trade is measured in the staleness window, not in the hit rate.** A hit rate of 99% with a one-hour staleness window means that a revoked permission is honored for up to an hour after revocation — which is a leak with a deadline.

The fix is invalidation on change, or a fresh authority check on sensitive paths. Invalidation on change means the cache entry dies the moment the permission changes, so the window closes to zero — at the cost of a write path that must know about every cache. A fresh authority check means the cached result is re-verified before it is served, so the cache saves the ranking work but not the authorization work. Either way, the authorization decision is re-established at serving time, not only at fill time.

There is a second cost, subtler than staleness: the audit log. Every query logs the actor, the returned IDs, and the policy version, and the log grows by one entry per query — linear in the number of queries, forever. A rough back-of-envelope estimate, not a measurement: a log line of a few hundred bytes, at a thousand queries a second, is a few hundred kilobytes a second, or tens of gigabytes a day.

The growth is linear, so it never explodes; it just never stops. The question is not whether the log fits today, but what the retention policy is, and whether the log itself is scoped — because a log that records document contents has moved the leak into the log, and a log that records only IDs is safe to keep.

The same lesson from Lesson 06 appears here in a gentler form. The history retained is linear in the number of queries, and the work per query is constant — one scan, one sort, one slice — as long as the filter runs first. The retriever scales because each query touches only its own candidates. That is the property to preserve when you extend it: never let a query read a document it was never allowed to return.

<a name="chapter-section-10"></a>

## 10. Prefilter, postfilter, generation filter, separate indexes

Four designs enforce isolation at different places, and choosing between them is the first architectural decision in any shared retrieval system. Each one is the right tool for a different shape of the problem, and each one is wrong for the others.

A **prefilter** restricts the candidates before ranking. It is the right tool when the ranking must never see unauthorized documents — which is almost always, because the ranking, the cache, and the trace all inherit whatever the candidates contain. Its weakness is the one from Section 8: it needs the authorization data at query time, either in the documents or in an index, and a system that cannot provide it cannot prefilter.

A **postfilter** ranks first and removes unauthorized documents afterwards. It is the right tool when the ranking is an external service that cannot be scoped — a third-party API, a frozen model — and the filter is the only control you have. Its weakness is the one from Section 6: it underfills results, it leaks through scores and counts, and its recall is zero whenever the unauthorized documents outrank the authorized ones. Use it only when the prefilter is impossible, and measure the recall loss when you do.

A **generation filter** lets the model see the retrieved documents and asks it to omit the unauthorized ones from its answer. It is the right tool never, for authorization — a model is not an enforcement boundary, and a prompt is not a permission. Its weakness is total: the model can quote, paraphrase, or leak the document through its answer, and there is no test that proves it will not. Generation filtering is a display preference, not an access control.

A **separate index per tenant** gives each tenant her own physical index, so that a query cannot even address another tenant's documents. It is the right tool when tenants are few, large, and strictly separated — and when the cost of many indexes is acceptable. Its weakness is scale: a thousand tenants mean a thousand indexes, a thousand caches, and a thousand things to operate, and a shared document — the public set — must be copied into every one of them, or served from a separate shared index with its own scoping.

These four compose in history, not in code: the prefilter is the default, the postfilter is the fallback when the ranker cannot be scoped, the separate index is the strong form for a few large tenants, and the generation filter is not an access control at all. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Filter before ranking whenever the ranker can be scoped. Use a separate index when tenants are few and separation must be physical. Use a postfilter only when the ranker cannot be scoped, and measure its recall loss. Never use the model as the filter.

The common failure is the reverse: reaching for a separate index per tenant to solve a problem that one prefilter handles cleanly, or trusting the model to omit what it should never have seen. Each additional mechanism adds cost, latency, and failure surfaces. A shared store with a prefilter does not need a thousand indexes. If you find yourself designing a per-tenant fleet for a filter that fits in five lines, stop and write the filter first.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real privacy.

> **Misunderstanding 1 — "Filtering after ranking is fine if you filter carefully."** No. A careful postfilter still underfills results and leaks through scores, counts, and traces. Measured: tenant `a`'s postfilter recall is $\frac{0}{1} = 0$ against a store where her one document is outranked by ten of tenant `b`'s. Care does not fix the order; only moving the filter fixes it.

> **Misunderstanding 2 — "A high score means the document should be returned."** No. Relevance never overrides ownership. A document scoring 99 that belongs to another tenant is not a good result; it is a leak with a high score. The filter runs before the ranking, so the score never gets a vote.

> **Misunderstanding 3 — "Hiding the document hides the leak."** No. Hiding the document while returning its score, its rank, or its count still leaks its existence — and existence is information. A filtered answer must not carry the shape of the unfiltered one. Check the traces and the scores, not just the returned IDs.

> **Misunderstanding 4 — "The tenant ID in the request is the tenant."** No. A tenant ID supplied by the caller, or by the model, is a claim, not an identity. The actor must come from trusted authentication, and a system that trusts the request's tenant field will serve tenant `b`'s documents to anyone who types `b`.

> **Misunderstanding 5 — "The model can be trusted to omit unauthorized documents."** No. A model is not an enforcement boundary. It can quote, paraphrase, or leak a document it has seen, and no prompt makes that impossible. Authorization is enforced by the filter, in code, before the model ever sees the candidates.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a query by hand before trusting it.

### Q1 · Beginner: trace two queries

**Question.** A store holds `secret` (owner `b`, score 99), `mine` (owner `a`, score 1), and `pub` (public, score 2). What does `retrieve('a', docs, 2)` return, and what does `retrieve('b', docs, 1)` return? Which document is invisible to tenant `a`, and why?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** For tenant `a`, the candidates are the documents she owns or that are public: `mine` and `pub`. `secret` is owned by `b` and not public, so it is excluded before ranking. Sorting the candidates by score descending gives `pub` (2) before `mine` (1), and the top 2 are `['pub', 'mine']`. For tenant `b`, the candidates are `secret` and `pub`; sorting gives `secret` (99) first, and the top 1 is `['secret']`.

**Answer.** `['pub', 'mine']` for `a`; `['secret']` for `b`. `secret` is invisible to `a` because it is owned by `b` and not marked public — its score of 99 is irrelevant.

**What this teaches.** Authorization and relevance are different decisions, and the authorization decision runs first. If you traced the ranking first and then removed `secret`, you would have returned `['pub']` for `a` instead of `['pub', 'mine']` — the same store, the same query, a worse answer, because the filter ran in the wrong place.

</details>

### Q2 · Calculation: recall of prefilter versus postfilter

**Question.** Tenant `a` owns one relevant document, `a1`, scoring 1. Tenant `b` owns ten documents scoring 90 through 99. Both filters are asked for the top 5. What is the recall of each?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Recall is $\text{recall} = \frac{|Ret \cap Rel|}{|Rel|}$, where $Rel$ is the set of relevant authorized documents and $Ret$ is the returned set. Here $|Rel| = 1$, because `a1` is the only relevant authorized document. The prefilter returns `['a1']`, so $|Ret \cap Rel| = 1$ and $\text{recall} = \frac{1}{1} = 1$. The postfilter ranks globally first: the top 5 are all `b`'s documents, and filtering afterwards leaves `[]`, so $|Ret \cap Rel| = 0$ and $\text{recall} = \frac{0}{1} = 0$.

**Answer.** Prefilter recall 1; postfilter recall 0.

**What this teaches.** Do not apply the recall numbers directly to production, for the reasons in Section 6: relevance is judged, not given, and a recall of 1 on a frozen fixture is not a recall of 1 on live traffic. The numbers are a teaching model. Their job is to make the ordering visible: the filter's position decides the recall, not the filter's care.

</details>

### Q3 · Coding: implement and test the failure exits

**Question.** Add tests for the tie-break, the truthy public flag, and the ownerless document.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing "this must not be visible" is to put a high-scoring unauthorized document in the store and assert that it never appears — the score is the bait, and the assertion is the trap. Use the lab's own assertions as the model, and add the measured edge cases:

```python
from solution import retrieve

docs = [
    {'id': 'fake-pub', 'owner': 'b', 'score': 100, 'public': 1},
    {'id': 'real-pub', 'owner': 'b', 'score': 50, 'public': True},
    {'id': 'noflag', 'owner': 'b', 'score': 60},
]
assert retrieve('a', docs, 10) == ['real-pub']
assert retrieve('a', [{'id': 'orphan', 'score': 10}], 5) == []
assert retrieve('a', [
    {'id': 'z', 'owner': 'a', 'score': 5},
    {'id': 'm', 'owner': 'a', 'score': 5},
    {'id': 'a', 'owner': 'a', 'score': 5},
], 3) == ['a', 'm', 'z']
```

Trace the first assertion: `fake-pub` scores 100 but its `public` is the integer `1`, not the boolean `True`, so the `is True` check excludes it. `noflag` is owned by `b` and not public, so it is excluded. Only `real-pub` remains, and it is returned alone. The second assertion proves an ownerless document is invisible to everyone. The third proves the tie-break is alphabetical by ID, not insertion order — the input lists `z` first, and the output lists `a` first.

**What this teaches.** Negative tests are as important as positive ones, and the high-scoring unauthorized document is the standard technique for proving that a filter works: if the filter were absent, the bait would be returned first, and the test would fail loudly. Notice the `k = 10` in the first assertion: asking for more than exists returns what exists, and the assertion proves the result is exactly the authorized set, no more and no less.

</details>

### Q4 · Intermediate: multi-tenant cache and revocation

**Question.** Design a multi-tenant cache with scoped keys, and test identity confusion, deleted documents, revocation, and audit visibility.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Start from the runnable minimal answer in [solution.py](solution.py): authorize first, rank second, return IDs. Then add a cache whose key is the tuple `(tenant, query, resource_version, policy_version)`, where the resource version changes when a document changes and the policy version changes when an authorization rule changes. Two tenants with the same query produce two entries, and a policy change invalidates every entry at once by bumping the policy version.

Test identity confusion: store the same document ID under two tenants with different contents, and check that each tenant is served her own record — a cache key of just the document ID fails this test by serving the first tenant's record to the second. Test deleted documents: delete a document, then query, and check that a cached ID does not resurrect it — the serving path must re-verify existence, or the cache must be invalidated on delete.

Test revocation: revoke a permission, then query, and check that the cached result is not served — either the revocation invalidates the entry, or the serving path re-checks authority. Test audit visibility: log the actor, the returned IDs, and the policy version for every query, and check that the log contains no document contents — a log that records contents has moved the leak into the log.

**Limits.** A local cache establishes mechanism behavior, not production isolation. It has no real authentication, no concurrent writers, and no protection against a cache that is shared across services. Production requires tenant-scoped indexes, revocation propagation, and monitoring of cross-tenant hits — none of which a single-process simulation can provide. State these limits in the report, alongside the results.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that prefiltering actually helps, rather than merely adding a filter?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a store with two synthetic tenants, colliding document IDs, and different secrets, and a fixed set of queries with known relevant authorized documents. Run two retrievers against the same store and the same queries: one that prefilters before ranking, and one that ranks globally and postfilters. For each query, record the leak count $|R \setminus A|$, the recall $\frac{|Ret \cap Rel|}{|Rel|}$, and the number of returned IDs.

The prefilter should show a leak count of zero and a recall of 1 on every query; the postfilter should show a recall of 0 whenever the unauthorized documents outrank the authorized ones. Repeat with several orderings of the documents and report the counts per ordering, so that a single lucky ordering cannot hide a systematic failure.

For the cache, run the same query from both tenants against a shared cache keyed by document ID alone, and against a scoped cache keyed by tenant, and count the cross-tenant hits each one serves. The shared cache should serve the wrong tenant's record; the scoped cache should serve none. If it does not, the key is not doing the job you think it is doing, and you should say so in the report rather than assuming the textbook is right.

**Limits.** Synthetic tenants establish mechanism behavior, not live-system privacy. A retriever that is perfect on frozen fixtures can still fail against a real system with shared embeddings, cross-tenant training data, or a log that records contents. Production requires tenant-scoped indexes, revocation propagation, and online evaluation against service-level objectives — none of which a frozen suite can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Authorization is a data-plane invariant: the candidates are decided before ranking, from the document's stored owner and its explicit public flag, against an actor supplied by trusted authentication — and a document scoring 99 that belongs to another tenant is invisible, because relevance never overrides ownership. The invariant is $R \subseteq A$ with a leak count of $|R \setminus A| = 0$, and the prefilter satisfies it by construction, while the postfilter violates recall even when it satisfies the invariant — measured, a recall of $\frac{1}{1} = 1$ against $\frac{0}{1} = 0$ on the same store and the same query.

The sort is deterministic, ties broken by ID ascending, so the same query always returns the same order, and a `public` flag of `1` is not `True`, so only the explicit boolean makes a document public. Filtering before ranking costs $O(N + M \log M)$ against a store of $N$ documents with $M$ authorized candidates, and the ranking over the small $M$ is cheaper than ranking over $N$ — the filter saves performance, it does not cost it.

And the guarantee covers one query against one store: the cache, the log, and every downstream system need their own scoping, their own invalidation, and their own audit, because isolation is re-established at every boundary, never inherited across one.

**Self-check.** Can you explain the inputs, the state, the outputs, and the termination conditions without naming a database? Can you explain why a postfilter returns an empty list for a tenant who owns a relevant document, and what the prefilter returns instead? Can you write a new assertion, add it to the tests, and show it failing on an implementation that ranks first and filters afterwards?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 30-tenant-isolation --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into a multi-tenant cache, revocation, and audit visibility. Lesson 31 turns from scoping what a tenant can see to bounding how much any tenant can consume: rate limits, quotas, and fair sharing.
