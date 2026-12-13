# Relevant, but not the same answer twice

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** L3 · **Suggested time:** 90–180 min with the exercises · **Prerequisites:** Lessons 09 (RAG retrieval), 22 (BM25), 23 (hybrid retrieval)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have run maximal marginal relevance by hand on five documents and watched the second pick change when the trade-off knob moves. Second pass: Sections 5–9, then try the research assignment in the [core lesson](README.md).

The mathematics in Sections 7 and 8 is the reason the engineering in Sections 5 and 6 exists: the greedy rule is a local decision, and the formulas show exactly where a local decision stops being the right global one.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. Three documents, one fact, and a missing answer](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the selector](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why the maximum, not the average?](#chapter-section-6)
- [7. From code to lines in lambda](#chapter-section-7)
- [8. The mathematics of greedy: a counterexample and a cost](#chapter-section-8)
- [9. The cost of remembering the maximum](#chapter-section-9)
- [10. MMR, top-k, clustering, and determinantal point processes](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. Three documents, one fact, and a missing answer

Retrieval picks a good help article first. Should the next slot go to its duplicate or a less relevant complement?

![Three-panel example: Pick A first — Relevance 1.0 — No redundancy penalty on the first pick. / Score near-duplicate B — Relevance 0.9, similarity 0.9 — With equal weights, score is 0. / Score complementary C — Relevance 0.6, similarity 0.2 — Score is 0.20, so select C.](../../docs/diagrams/textbook/83-mobile-example.svg)
**Figure 83.1.** Score is 0.20, so select C.

Imagine you run a retrieval agent that answers questions from a company handbook. A user asks: "How many days of annual leave can I carry over, and what happens to the rest?" The retriever returns its top three passages. All three say the same thing: the carry-over limit is five days.

The answer is confident — and it is missing half the question, because the passage that explains what happens to the rest (it expires, unless your manager approves an exception) ranked fourth. The top three were near-duplicates, and the diverse fourth document never made it into the context.

This is the failure that maximal marginal relevance exists to prevent. Top- $k$ by relevance alone rewards redundancy: if one passage is highly relevant, its near-copies are highly relevant too, and they crowd out everything else. The context budget is spent three times on the same fact, while a second fact the question needs gets nothing.

The fix is to score each candidate not only by how relevant it is to the query, but also by how different it is from what has already been selected. That second term — the penalty for repeating what you already have — is the whole chapter.

> **Key idea.** Relevance asks "does this help answer the question?" Diversity asks "does this help in a way nothing selected so far does?" A context that is only relevant is a context that repeats itself.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, five words. Learn them properly and the rest of the chapter is arithmetic.

### relevance

Relevance is a score for how well a document answers the query: $\text{rel}(d)$, a number between $0$ and $1$. Here $\text{rel}(d)$ is the relevance of document $d$, $0$ means unrelated, and $1$ means a perfect match. Relevance is measured against the query, not against other documents.

### similarity

Similarity is a score for how much two documents overlap: $\text{sim}(d, s)$, a number between $0$ and $1$. Here $\text{sim}(d, s)$ is the similarity between documents $d$ and $s$, $0$ means nothing in common, and $1$ means near-identical. Similarity is measured between documents, not against the query.

### redundancy

Redundancy is the similarity between a candidate and the most similar document already selected: $\max_{s \in S} \text{sim}(d, s)$, where $S$ is the selected set. Here $\max$ takes the largest value, $s$ ranges over the documents already selected, and the result is the candidate's closest match among them. One near-duplicate already selected is enough to make a candidate redundant, however different it is from everything else.

### the trade-off weight

The trade-off weight is a number $\lambda$ between $0$ and $1$ that sets the balance between relevance and diversity. Here $\lambda$ is the weight, $\lambda = 1$ means pure relevance with no diversity penalty, and $\lambda = 0$ means pure diversity with no relevance term. The weight is a choice the system designer makes, not a property of the data.

### greedy selection

Greedy selection builds the selected set one document at a time, always taking the best-scoring candidate right now, and never revisiting an earlier pick. It is fast and simple, and — as Section 8 shows — it is not guaranteed to find the best set.

Notice what the definitions already imply. Relevance and similarity live on the same $0$ to $1$ scale, and they must, because the formula is about to subtract one from the other. If relevance were measured on a $0$ to $100$ scale and similarity on a $0$ to $1$ scale, the subtraction would be meaningless.

Comparable scales are not a detail; they are a precondition. And redundancy uses the **maximum** similarity, not the average: a candidate that duplicates one selected document is redundant even if it is unlike all the others. That choice is the subject of Section 6.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Take five passages from the handbook. Their relevance scores and pairwise similarities are:

| Doc | Relevance $\text{rel}(d)$ | Similarity to a | Similarity to b | Similarity to c | Similarity to d | Similarity to e |
|---|---|---|---|---|---|---|
| a | 1.0 | — | 1.0 | 0.1 | 0.2 | 0.0 |
| b | 0.9 | 1.0 | — | 0.15 | 0.1 | 0.05 |
| c | 0.7 | 0.1 | 0.15 | — | 0.8 | 0.3 |
| d | 0.65 | 0.2 | 0.1 | 0.8 | — | 0.25 |
| e | 0.5 | 0.0 | 0.05 | 0.3 | 0.25 | — |

Document a is the most relevant passage and b is its near-duplicate. Documents c and d overlap each other heavily. Document e is the least relevant but the most different from everything else. We select $k = 3$ documents with $\lambda = 0.5$.

The rule at each step: pick the document with the highest score, where the score is

$$\text{score}(d) = \lambda \cdot \text{rel}(d) - (1 - \lambda) \cdot \max_{s \in S} \text{sim}(d, s)$$

Here $\text{score}(d)$ is the MMR score of candidate $d$, $\lambda$ is the trade-off weight, $\text{rel}(d)$ is the relevance, $S$ is the set already selected, and $\max_{s \in S} \text{sim}(d, s)$ is the redundancy — the similarity to the closest already-selected document. When $S$ is empty, the redundancy is $0$: there is nothing to duplicate yet.

**Step 1.** The selected set is empty, so every candidate's redundancy is $0$ and the score is just $\lambda \cdot \text{rel}(d)$. With $\lambda = 0.5$: a scores $0.5$, b scores $0.45$, c scores $0.35$, d scores $0.325$, e scores $0.25$. Pick **a**, the most relevant document. The first pick is always pure relevance, because there is nothing to be redundant with yet.

**Step 2.** Now $S = \{\text{a}\}$, and every candidate pays a penalty for its similarity to a. The scores are:

| Candidate | Relevance term $0.5 \cdot \text{rel}$ | Penalty $0.5 \cdot \text{sim}(d, \text{a})$ | Score |
|---|---|---|---:|
| b | 0.45 | 0.50 | **−0.05** |
| c | 0.35 | 0.05 | **0.30** |
| d | 0.325 | 0.10 | **0.225** |
| e | 0.25 | 0.00 | **0.25** |

Pick **c** with $0.30$. Document b is the second most relevant passage in the whole set, and it scores **below zero**: its similarity to a is $1.0$, so the penalty $0.5 \times 1.0 = 0.50$ wipes out its relevance term $0.45$. The duplicate is punished exactly as hard as it deserves. Document e, the least relevant of all, beats b — because e brings something new and b brings nothing.

**Step 3.** Now $S = \{\text{a}, \text{c}\}$, and the redundancy is the maximum similarity to either selected document:

| Candidate | Relevance term | Redundancy $\max$ sim to a, c | Penalty | Score |
|---|---|---|---|---:|
| b | 0.45 | $\max(1.0, 0.15) = 1.0$ | 0.50 | **−0.05** |
| d | 0.325 | $\max(0.2, 0.8) = 0.8$ | 0.40 | **−0.075** |
| e | 0.25 | $\max(0.0, 0.3) = 0.3$ | 0.15 | **0.10** |

Pick **e** with $0.10$. The final selection is $[\text{a}, \text{c}, \text{e}]$. Compare that with pure relevance, which would have picked $[\text{a}, \text{b}, \text{c}]$: two copies of the same fact plus one more. MMR traded b away — the second most relevant document — and got e instead, the least relevant one, because e covers ground nothing else selected covers.

![Five document cards, pick a, then c, then e; b the copy is crossed out](../../docs/diagrams/textbook/83-market-picks.svg)

**Figure 83.2.** Pick a first, then c, then e. b is a copy of a, so it is crossed out — diversity beats duplication.

Now move the knob and watch the selection change. These are the actual outputs of the reference implementation on the same five documents with $k = 3$:

| $\lambda$ | Selection | What happened |
|---:|---|---|
| 1.0 | $[\text{a}, \text{b}, \text{c}]$ | Pure relevance: the duplicate b is second |
| 0.7 | $[\text{a}, \text{c}, \text{b}]$ | Diversity first, then relevance wins the last slot |
| 0.5 | $[\text{a}, \text{c}, \text{e}]$ | The balanced pick from the walkthrough |
| 0.0 | $[\text{a}, \text{e}, \text{d}]$ | Pure diversity: relevance ignored after the first pick |

Read the table as a story about $\lambda$. At $\lambda = 1.0$ there is no penalty at all, and the result is the top three by relevance. At $\lambda = 0.0$ there is no relevance term at all after the first pick, and the result is the three most mutually different documents.

At $\lambda = 0.7$ the order is $[\text{a}, \text{c}, \text{b}]$: c still beats b in step 2, but b recovers the third slot once the weight shifts. The knob does not tune a vague feeling; it moves a precise boundary, and Section 7 computes exactly where that boundary sits.

One more run, because it sets up Section 5. With $k = 5$ and $\lambda = 0.5$, the selection is $[\text{a}, \text{c}, \text{e}, \text{b}, \text{d}]$ — all five documents, in MMR order. When $k$ reaches the size of the pool, every document is eventually selected, and MMR only decides the order. Diversity is a ranking over a budget, not a filter: it cannot create documents that do not exist, and it cannot refuse a document forever when the budget is large enough to take everything.

<a name="chapter-section-4"></a>

## 4. Building the selector

Here is the complete selector. It is short, and you should read every line of it, because there is nothing else hiding behind it.

```python
def mmr(relevance, similarity, k, lam):
    import math
    if type(k) is not int or k < 0 or not 0 <= lam <= 1 or any(not math.isfinite(v) or not 0 <= v <= 1 for v in [*relevance.values(), *similarity.values()]):
        raise ValueError("invalid input")
    remaining = set(relevance)
    chosen = []
    while remaining and len(chosen) < k:
        def score(d):
            red = max((similarity.get(frozenset((d, s)), 0) for s in chosen), default=0)
            return lam * relevance[d] - (1 - lam) * red
        d = min(remaining, key=lambda x: (-score(x), x))
        chosen.append(d)
        remaining.remove(d)
    return chosen
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The validation line guards four ways the input can be meaningless. `type(k) is not int` insists $k$ is a genuine integer — a float like $3.0$ is rejected, because "select three documents" is a count, not a measurement. `k < 0` rejects a negative count. `not 0 <= lam <= 1` rejects a trade-off weight outside its range: $\lambda = 1.5$ would make the penalty term negative, which would reward redundancy instead of punishing it.

And the `any(...)` check walks every relevance value and every similarity value, requiring each to be finite and inside $[0, 1]$. A similarity of $1.5$ or a relevance of $-0.2$ would break the comparability the formula depends on. Any failure raises `ValueError("invalid input")`, and the selector refuses to run rather than returning a ranking built on broken scales.

`remaining = set(relevance)` builds the pool of candidates from the keys of the relevance dictionary. Note what this implies: a document with no relevance score is not a candidate at all. Relevance is the admission ticket. Similarity alone cannot get a document into the pool, however different it is from everything else.

`chosen = []` starts the selected set empty, and the `while remaining and len(chosen) < k` loop runs until either the pool is empty or $k$ documents have been chosen. Both conditions matter. `len(chosen) < k` is the budget: stop at $k$. `remaining` is the pool: stop when there is nothing left to pick, even if the budget is not used up.

Asking for $k = 5$ from a pool of $3$ returns $3$ documents, not an error — the function returns what exists rather than failing on a budget the pool cannot fill.

The `score` function is the formula from Section 3, written as code. `similarity.get(frozenset((d, s)), 0)` looks up the similarity between the candidate $d$ and one selected document $s$, defaulting to $0$ when the pair is absent from the dictionary. The key is a `frozenset`, an unordered pair, so the similarity between a and b is the same entry as the similarity between b and a — the dictionary stores one number per pair, not two. `max(..., default=0)` takes the largest similarity across all selected documents, and returns $0$ when nothing is selected yet, which is exactly the "first pick has no redundancy" rule from Section 3. Then `lam * relevance[d] - (1 - lam) * red` is the score itself.

`d = min(remaining, key=lambda x: (-score(x), x))` picks the winner. The key is a pair: first `-score(x)`, so the highest score wins (because `min` on a negated value is a maximum on the original), and then `x` itself, the document id, as the tie-breaker. Ties are broken alphabetically, deterministically: if two candidates score exactly the same, the one whose id sorts first wins.

That determinism is a contract, not a convenience — the same input must always produce the same selection, and the tests check it. A selector that broke ties by dictionary order or by hash order would be untestable.

Finally, `chosen.append(d)` and `remaining.remove(d)` move the winner from the pool to the selected set, and the loop repeats. A document can never be selected twice, because it leaves the pool the moment it is chosen. The function returns `chosen`, a list in selection order — and the order is information: the first element is the most relevant, and each later element is the best marginal addition given everything before it.

### Trying it with the handbook example

Run the selector on the five documents from Section 3 with $k = 3$ and $\lambda = 0.5$:

```python
rel = {"a": 1.0, "b": 0.9, "c": 0.7, "d": 0.65, "e": 0.5}
sim = {frozenset(("a", "b")): 1.0, frozenset(("a", "c")): 0.1,
       frozenset(("a", "d")): 0.2, frozenset(("a", "e")): 0.0,
       frozenset(("b", "c")): 0.15, frozenset(("b", "d")): 0.1,
       frozenset(("b", "e")): 0.05, frozenset(("c", "d")): 0.8,
       frozenset(("c", "e")): 0.3, frozenset(("d", "e")): 0.25}
mmr(rel, sim, 3, 0.5)
# ["a", "c", "e"]
```

The output matches the hand computation exactly: $[\text{a}, \text{c}, \text{e}]$. Now check the edges. `mmr(rel, sim, 3, 1.0)` returns `["a", "b", "c"]` — pure relevance order. `mmr(rel, sim, 3, 0.0)` returns `["a", "e", "d"]` — pure diversity after the first pick. `mmr({}, {}, 5, 0.5)` and `mmr(rel, sim, 0, 0.5)` both return `[]`: an empty pool or a zero budget selects nothing, and neither is an error.

### What this code is not

This is not a retriever. Nothing here searches, embeds, or ranks against a query — the relevance scores arrive ready-made, and the selector only decides which of them to keep. This is not a global optimiser either: the greedy loop never looks ahead, never revisits a pick, and Section 8 shows a case where that costs it the best set. And this is not a relevance model: if the relevance scores are wrong, MMR will faithfully diversify the wrong documents. Garbage in, diverse garbage out.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A selector that only works when the scores are clean is a demo. The interesting part of the design is what it refuses to do, and what it silently assumes.

**Scales that do not match.** The formula subtracts a similarity from a relevance, so the two must live on the same scale. Suppose relevance comes from a BM25 score (Lesson 22) that ranges from $0$ to $40$, while similarity is a cosine that ranges from $0$ to $1$. Then the relevance term dominates the penalty by a factor of $40$, and $\lambda$ stops meaning anything: at $\lambda = 0.5$ the selector behaves almost like pure relevance, because the penalty is rounding error next to the relevance term.

The validation line checks that every value is inside $[0, 1]$, but it cannot check that two $[0, 1]$ values mean the same thing. A relevance of $0.9$ and a similarity of $0.9$ must both mean "very high" in the same sense, or the subtraction is nonsense. Normalise before you call the selector, and check the normalisation, because this is the single most common MMR bug in production.

**A missing similarity defaults to zero.** `similarity.get(..., 0)` treats an absent pair as completely different. That is the right default for a sparse similarity dictionary — most pairs are never compared — but it is also a silent assumption. If your similarity computation failed for a pair, or the dictionary was built from a stale index, the selector will happily treat two near-duplicates as unrelated and select both.

A missing entry and a measured zero look identical to the code. If your similarities come from a computation that can fail, distinguish "measured zero" from "never measured" before the selector sees the data.

**Ties are broken alphabetically, not meaningfully.** When two candidates score exactly the same, the smaller id wins. That is deterministic, which is good, and arbitrary, which is worth knowing. In the handbook example, no tie occurs. But in a real system, scores are often rounded or quantised, and ties are common — two documents with relevance $0.7$ and identical similarities will tie, and the selector will pick whichever id sorts first.

Alphabetical order is not a quality judgement. If ties matter to you, break them with a second criterion you actually care about, such as recency or source authority, before calling the selector — or accept that the tie-break is arbitrary and say so.

**Asking for more than the pool holds.** With $k = 5$ and five documents, the selector returns all five. With $k = 10$ and five documents, it also returns all five — the `while remaining` condition stops the loop when the pool is empty. That is the right behaviour, but it changes what the output means: a five-document result from $k = 10$ is not "the top ten", it is "everything there was".

If your downstream code assumes the context always has $k$ documents, it will break on a short pool. Check the length of the result, not just its contents.

> **Common mistake.** Tuning $\lambda$ on the test set. The trade-off weight is a design choice about what the system should value, and it must be chosen on held-out data or by a principled argument, not by trying values until the test metric goes up. A $\lambda$ tuned on the test set is a $\lambda$ that memorised the test set. The research assignment in the core lesson fixes the protocol before the sweep for exactly this reason.

<a name="chapter-section-6"></a>

## 6. The hard question: why the maximum, not the average?

The redundancy term takes the **maximum** similarity to any selected document. A natural question is why it does not take the average, or the sum. The average feels fairer: a candidate that is moderately similar to everything seems more redundant than one that duplicates a single document. The maximum feels harsh: one near-duplicate condemns a candidate, however different it is from the rest. So why the maximum?

Because redundancy is about the marginal fact, not the average document. Ask what the candidate adds. If it duplicates one selected document almost exactly, then everything it says is already in the context — the fact it carries is already covered. It does not matter that it is unlike the other selected documents, because "unlike the others" is not the same as "adds something new".

The candidate's contribution is limited by its closest match, not by its average match. The maximum captures exactly that: the candidate is only as new as its least new part.

Work it through on the handbook example. After selecting a, consider document b. Its similarities to the selected set are a single number, $1.0$, so maximum and average agree: b is fully redundant. Now consider a hypothetical document f with relevance $0.8$, similarity $0.95$ to a, and similarity $0.05$ to c and to e.

Its average similarity to the selected set $\{\text{a}, \text{c}, \text{e}\}$ is $(0.95 + 0.05 + 0.05) / 3 = 0.35$. Its maximum is $0.95$. Under the average rule with $\lambda = 0.5$, f would score $0.5 \times 0.8 - 0.5 \times 0.35 = 0.40 - 0.175 = 0.225$ — a respectable score.

Under the maximum rule, f scores $0.5 \times 0.8 - 0.5 \times 0.95 = 0.40 - 0.475 = -0.075$ — below zero, rejected. The average rule would select a document that is 95% a copy of something already in the context, because its average looked moderate. The maximum rule sees the copy for what it is.

There is a second reason, and it is about what the penalty is protecting. The context budget is small — three documents, five documents — and each slot is precious. A duplicate does not merely waste its own slot; it wastes the slot that could have held the missing fact. The maximum is the strictest reading of "do not repeat yourself", and strictness is appropriate when the budget is tight.

The sum has the opposite problem from the average: it grows with the size of the selected set, so a candidate's penalty would increase simply because more documents have been selected, even if none of them resembles it. A sum-based penalty punishes late picks for being late. The maximum does not grow with the set size unless a genuinely closer match appears, which is exactly the behaviour you want: the penalty should reflect the closest thing already in the context, nothing more.

> **Key idea.** Redundancy is a property of the closest match, not the average match. A candidate that copies one selected document adds nothing, however different it is from the rest. The maximum is the honest measure of that fact.

<a name="chapter-section-7"></a>

## 7. From code to lines in lambda

The score is a function of $\lambda$, and that function is a straight line. Seeing the lines makes the knob in Section 3 precise: every pair of candidates has a crossover point, a value of $\lambda$ where their order flips, and the selection changes only at those points.

Rewrite the score by collecting the $\lambda$ terms:

$$\text{score}(d) = \lambda \cdot \text{rel}(d) - (1 - \lambda) \cdot \text{red}(d) = \lambda \cdot (\text{rel}(d) + \text{red}(d)) - \text{red}(d)$$

Here $\text{score}(d)$ is the MMR score of candidate $d$, $\lambda$ is the trade-off weight, $\text{rel}(d)$ is the relevance, and $\text{red}(d)$ is the redundancy — the maximum similarity to the selected set. The second form shows the structure: the score is a line in $\lambda$ with slope $\text{rel}(d) + \text{red}(d)$ and intercept $-\text{red}(d)$.

A candidate with high relevance and high redundancy has a steep slope and a low intercept: it looks bad at low $\lambda$ and good at high $\lambda$. A candidate with low relevance and low redundancy has a shallow slope and a high intercept: it looks good at low $\lambda$ and fades as $\lambda$ rises.

Apply it to step 2 of the handbook example, where the selected set is $\{\text{a}\}$ and the redundancy is the similarity to a. For b: $\text{rel} = 0.9$, $\text{red} = 1.0$, so the line is $\text{score}(\text{b}) = \lambda \cdot (0.9 + 1.0) - 1.0 = 1.9\lambda - 1$. For c: $\text{rel} = 0.7$, $\text{red} = 0.1$, so $\text{score}(\text{c}) = \lambda \cdot (0.7 + 0.1) - 0.1 = 0.8\lambda - 0.1$.

The two lines cross where $1.9\lambda - 1 = 0.8\lambda - 0.1$, which gives $1.1\lambda = 0.9$, so $\lambda = 0.9 / 1.1 \approx 0.818$.

That number explains the whole table in Section 3. Below $\lambda \approx 0.818$, c scores higher than b, and the second pick is c. Above it, b scores higher, and the second pick is b. At $\lambda = 0.7$ the scores are $0.33$ for b and $0.46$ for c, so c wins — matching the measured selection $[\text{a}, \text{c}, \text{b}]$.

At $\lambda = 1.0$ the scores are $0.9$ for b and $0.7$ for c, so b wins — matching $[\text{a}, \text{b}, \text{c}]$. The crossover is not a vague region; it is a single number, $0.818$, and it is computable from the relevance and similarity values before any selection runs.

![Two lines crossing at λ ≈ 0.818; c wins on the left, b wins on the right](../../docs/diagrams/textbook/83-crossing-lines.svg)

**Figure 83.3.** The steep line b starts low and the shallow line c starts high; they cross at λ ≈ 0.818, and the winner flips there.

There is a practical consequence. The selection changes only at crossover points, so the number of distinct selections as $\lambda$ moves from $0$ to $1$ is small — bounded by the number of candidate pairs, not by the number of $\lambda$ values you could try. Sweeping $\lambda$ in steps of $0.01$ gives 101 runs, but most of them produce identical selections.

A smarter sweep computes the crossovers first and tests one $\lambda$ value in each interval between them. And there is a design consequence too: if the crossover between your two best candidates sits at $\lambda = 0.818$, then a "balanced" choice of $\lambda = 0.5$ is not balanced at all for that pair — it is deep in c's territory. Balance is a property of the numbers, not of the knob's midpoint.

<a name="chapter-section-8"></a>

## 8. The mathematics of greedy: a counterexample and a cost

Greedy selection is fast and simple. This section shows what it costs: a case where greedy picks the wrong set, and the running time you pay for the simplicity.

First, the counterexample. Three documents, $k = 2$, $\lambda = 0.5$. Document a has relevance $1.0$. Documents b and c each have relevance $0.99$. The similarities are $\text{sim}(\text{a}, \text{b}) = 0.99$, $\text{sim}(\text{a}, \text{c}) = 0.99$, and $\text{sim}(\text{b}, \text{c}) = 0$. Documents b and c are each near-copies of a, but they are completely different from each other — imagine a is a long passage that contains both b's fact and c's fact, while b and c each contain only one.

Greedy picks a first, because the first pick is pure relevance and a has the highest relevance at $1.0$. Then it scores b and c against $\{\text{a}\}$: each has $\text{score} = 0.5 \times 0.99 - 0.5 \times 0.99 = 0.495 - 0.495 = 0$. The tie is broken alphabetically, so greedy picks b. The greedy set is $[\text{a}, \text{b}]$.

Now judge the sets by the objective the formula is trying to maximise — relevance summed over the set, minus redundancy summed over its pairs:

$$V(S) = \lambda \sum_{d \in S} \text{rel}(d) - (1 - \lambda) \sum_{\{d, s\} \subseteq S} \text{sim}(d, s)$$

Here $V(S)$ is the value of the selected set $S$, $\lambda$ is the trade-off weight, the first sum adds the relevance of every selected document, and the second sum adds the similarity of every pair of selected documents — the total redundancy inside the set. For the greedy set $\{\text{a}, \text{b}\}$: $V = 0.5 \times (1.0 + 0.99) - 0.5 \times 0.99 = 0.995 - 0.495 = 0.5$.

For the alternative set $\{\text{b}, \text{c}\}$: $V = 0.5 \times (0.99 + 0.99) - 0.5 \times 0 = 0.99 - 0 = 0.99$. The alternative is worth almost twice as much — $0.99$ against $0.5$ — and greedy missed it, because greedy committed to a on the first pick and could never go back. The reference implementation confirms the greedy pick: `mmr` returns `["a", "b"]` on this input.

The failure has a shape worth remembering. The first pick is made with no redundancy information at all, so it takes the most relevant document — and the most relevant document can be a hub that resembles everything else, blocking every good second pick. The greedy set reaches only $0.5 / 0.99 \approx 0.51$, about 51%, of the best set's value on this instance. That is not a small gap. It is the price of never looking back.

A natural question is whether some guarantee bounds the gap. There is a classical result for a related problem: when the objective is monotone submodular and the constraint is a fixed number of picks, greedy achieves at least $(1 - 1/e) \approx 0.632$ of the optimum, where $e$ is Euler's number.

But that guarantee does not transfer to MMR's objective, because the objective is **not** monotone: the redundancy penalty can make the marginal gain of adding a document negative, as b's score of $0$ in step 2 and d's score of $-0.075$ in step 3 already showed. A guarantee for monotone objectives says nothing about an objective that can go down when you add to it.

So the honest statement is narrower: greedy MMR is a heuristic with no general optimality guarantee, and the counterexample above proves the gap can be large. If the best set matters more than speed, the alternatives in Section 10 are the next step.

Second, the cost. The naive implementation recomputes every candidate's redundancy from scratch at every step. Each step scores up to $n$ candidates, and each score takes a maximum over up to $k$ selected documents. So one step costs $O(n \cdot k)$ similarity lookups, and $k$ steps cost $O(n \cdot k^2)$ in total, where $n$ is the pool size and $k$ is the budget.

For $n = 100$ and $k = 10$, that is up to $100 \times 100 = 10,000$ lookups — trivial. For $n = 100,000$ and $k = 50$, it is $100,000 \times 2,500 = 250,000,000$ lookups, which is not trivial at all.

The fix is the observation from Section 6: redundancy is a running maximum. When a new document is selected, each remaining candidate's redundancy becomes the maximum of its old redundancy and its similarity to the new document — one lookup per candidate per step. That brings the total to $O(n \cdot k)$ lookups: $100,000 \times 50 = 5,000,000$ for the large case, fifty times fewer.

The reference implementation in this chapter uses the naive form, because it is clearer to read; the cached form is the stretch assignment in the core lesson, and it is the version you would deploy. The lesson is general: a greedy algorithm's cost is usually dominated by the score it recomputes, and the first optimisation is to update the score incrementally instead of recomputing it.

![Greedy picks a first, then stuck between b and c; the best pair is {b, c}](../../docs/diagrams/textbook/83-team-picks.svg)

**Figure 83.4.** Greedy picks a first, then must choose between b and c — but the best pair, {b, c} at 0.99, never includes a.

<a name="chapter-section-9"></a>

## 9. The cost of remembering the maximum

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the selector remembers between steps, and what happens when the similarity values themselves are expensive.

The cached implementation from Section 8 stores one number per remaining candidate: its current redundancy, the maximum similarity to anything selected so far. That is $n$ numbers, so the memory cost is $O(n)$, linear in the pool size. The similarity dictionary itself is the larger cost: in the worst case it holds one entry per pair, which is $n(n - 1) / 2$ entries, or $O(n^2)$.

For $n = 100$ that is $4,950$ entries — nothing. For $n = 100,000$ it is about $5 \times 10^9$ entries, which no machine holds. Real systems never materialise the full matrix: they compute similarities on demand from embeddings, or they keep only the top few neighbours per document.

And that is where the real cost lives. If similarity is a cosine between embedding vectors, each lookup costs a dot product over the embedding dimension — hundreds of multiplications. The cached form needs $O(n \cdot k)$ lookups. With $n = 100,000$, $k = 50$, and 768-dimensional embeddings, that is $5,000,000 \times 768 \approx 3.8 \times 10^9$ multiplications.

That is the number that decides whether MMR runs in milliseconds or in seconds, and it is the reason production systems pre-filter: run a cheap relevance ranking first, take the top few hundred, and run MMR only on those. Diversity is applied to a shortlist, not to the whole corpus, because the whole corpus is too expensive to diversify.

<a name="chapter-section-10"></a>

## 10. MMR, top-k, clustering, and determinantal point processes

MMR is one way to diversify a ranking. Here is how it compares with the alternatives, because the choice between them is a real design decision.

**Top- $k$ by relevance** is what MMR replaces. It is the simplest option, it is exactly what $\lambda = 1.0$ gives, and it is the right choice when the retrieved documents are already diverse — for example, when the query is narrow and the corpus has little duplication. Its failure is Section 1's: near-duplicates crowd out the missing fact. Use top- $k$ when you have checked that duplication is rare; use MMR when you have not.

**Clustering, then one pick per cluster** is the most intuitive alternative. Group the candidates by similarity, then take the most relevant document from each cluster. Its strength is that it guarantees at most one pick per cluster. Its weakness is that clustering has its own parameters — how many clusters, which algorithm, what threshold — and a bad clustering gives a bad selection. MMR avoids the clustering step entirely. Use clustering when the groups are meaningful on their own; use MMR when the groups are only a means to diversity.

**Determinantal point processes (DPPs)** are the principled alternative. A DPP defines a probability distribution over subsets in which diverse subsets are more likely, using a kernel matrix built from quality and similarity. Its strength is that it samples whole sets rather than building them greedily, so it can avoid the first-pick trap of Section 8.

Its weakness is cost: exact DPP sampling needs a matrix decomposition that is cubic in the pool size, $O(n^3)$, which is far more expensive than MMR's $O(n \cdot k)$. Use a DPP when the pool is small and the best set matters more than speed; use MMR when the pool is large and a good set is enough.

**Round-robin by source** is the cheapest alternative of all: take the best document from each source, then the second-best from each, and so on. Its strength is that it needs no similarity computation at all. Its weakness is that source diversity is not content diversity: two sources can publish the same fact, and one source can hold two different facts. Use round-robin when sources are the diversity you actually want; use MMR when the diversity has to be about content.

The rule for choosing is simple: **use the cheapest method whose diversity matches the diversity you need**. Usually that means top- $k$ when duplication is rare, MMR when content diversity matters and the pool is large, and a DPP or exhaustive search when the pool is small and the best set is worth paying for. Whatever you choose, apply a hard relevance floor first: no diversity method should select a document too irrelevant to help, however different it is.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real quality.

> **Misunderstanding 1 — "MMR finds the best diverse set."** No. MMR is greedy: it picks the best document now and never revisits the pick. Section 8 shows a case where the greedy set is worth $0.5$ while the best set is worth $0.99$. Greedy is fast and usually good, and it is not optimal. If the best set matters, search for it; do not assume the greedy set is it.

> **Misunderstanding 2 — "A higher lambda means a better selection."** No. $\lambda$ is a trade-off, not a quality knob. At $\lambda = 1.0$ the selection is pure relevance and the duplicate b is second; at $\lambda = 0.0$ relevance is ignored after the first pick. The right $\lambda$ depends on the task, the corpus, and the cost of a missing fact — and Section 7 shows it is a crossover point between specific candidates, not a universal constant.

> **Misunderstanding 3 — "Diversity means picking the least similar documents."** No. Diversity means picking documents that add something new, subject to being relevant enough to help. At $\lambda = 0.0$ the selector picks the most mutually different documents, and in the handbook example that includes d, which overlaps c heavily — because with no relevance term, the selector has no reason to prefer a useful document over a merely different one. Pure diversity without a relevance floor selects noise.

> **Misunderstanding 4 — "The first pick is the safest pick."** No. The first pick is made with the least information — no redundancy term at all — and it can never be revised. In the Section 8 counterexample, the first pick is exactly what ruins the set: a is the most relevant document and also the hub that blocks every good second pick. The first pick deserves the most scrutiny, not the least.

> **Misunderstanding 5 — "MMR fixes bad relevance scores."** No. MMR reranks the scores it is given; it does not repair them. If the relevance scores are wrong, MMR will faithfully diversify the wrong documents. If the similarity scores are wrong — a missing entry defaulting to zero, a stale index — MMR will treat duplicates as diverse and select both. Fix the scores first; diversify second.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing a score by hand before trusting a ranking.

### Q1 · Beginner: choose after the first pick

**Question.** Three documents have relevance $A = 0.95$, $B = 0.9$, $C = 0.7$. The similarities are $\text{sim}(A, B) = 0.98$ and $\text{sim}(A, C) = 0.1$. Document A is already selected. With $\lambda = 0.5$, which document is picked next, and with what scores?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The score is $\lambda \cdot \text{rel} - (1 - \lambda) \cdot \text{red}$, with the redundancy equal to the similarity to A. For B: $0.5 \times 0.9 - 0.5 \times 0.98 = 0.45 - 0.49 = -0.04$. For C: $0.5 \times 0.7 - 0.5 \times 0.1 = 0.35 - 0.05 = 0.30$. C scores higher, so C is picked next.

**Answer.** C, with scores $-0.04$ for B and $0.30$ for C. Verified by running the reference implementation on this input.

**What this teaches.** A highly relevant duplicate can score below zero: its redundancy penalty can exceed its entire relevance term. Diversity is not a gentle nudge to the ranking; at $\lambda = 0.5$ it can reverse the relevance order completely.

</details>

### Q2 · Calculation: where does the order flip?

**Question.** In the handbook example, after selecting a, the score lines for b and c are $\text{score}(\text{b}) = 1.9\lambda - 1$ and $\text{score}(\text{c}) = 0.8\lambda - 0.1$. At what value of $\lambda$ do they cross, and what does that imply for the choice $\lambda = 0.5$?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Set the lines equal: $1.9\lambda - 1 = 0.8\lambda - 0.1$. Subtract $0.8\lambda$ from both sides: $1.1\lambda - 1 = -0.1$. Add $1$ to both sides: $1.1\lambda = 0.9$. Divide: $\lambda = 0.9 / 1.1 \approx 0.818$. Below this value c scores higher; above it b scores higher.

Check the ends: at $\lambda = 0.7$, b scores $1.9 \times 0.7 - 1 = 0.33$ and c scores $0.8 \times 0.7 - 0.1 = 0.46$, so c wins. At $\lambda = 1.0$, b scores $0.9$ and c scores $0.7$, so b wins. Both match the measured selections.

**Answer.** $\lambda \approx 0.818$. The choice $\lambda = 0.5$ sits well below the crossover, deep in c's territory — it is not a neutral or balanced setting for this pair, it is a decisive vote for diversity.

**What this teaches.** The trade-off weight is not a feeling; it is a crossover point between two lines, computable from the scores. "Balanced" means nothing until you compute where the balance actually sits for the candidates you have.

</details>

### Q3 · Coding: implement and test the selector exits

**Question.** Add tests for the diversity case, the pure-relevance case, the empty pool, and the tie-break.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The diversity test is the lab's own: relevance $\{\text{a}: 1, \text{b}: 0.9, \text{c}: 0.7\}$ with $\text{sim}(\text{a}, \text{b}) = 1$, $k = 2$, $\lambda = 0.5$ must return `["a", "c"]`, because b is a full duplicate of a. The pure-relevance test is the same input with $\lambda = 1$: it must return `["a", "b"]`, because with no penalty the ranking is relevance order.

The empty test is `mmr({}, {}, 5, 0.5) == []`: an empty pool selects nothing and is not an error. The tie-break test needs two candidates with exactly equal scores: relevance $\{\text{m}: 0.5, \text{n}: 0.5\}$, no similarities, $k = 1$, $\lambda = 0.5$ must return `["m"]`, because the tie is broken alphabetically and m sorts before n.

```python
import unittest
from solution import mmr

class MmrTest(unittest.TestCase):
    def test_diversity(self):
        rel = {"a": 1, "b": 0.9, "c": 0.7}
        sim = {frozenset(("a", "b")): 1}
        self.assertEqual(mmr(rel, sim, 2, 0.5), ["a", "c"])
        self.assertEqual(mmr(rel, sim, 2, 1), ["a", "b"])

    def test_empty(self):
        self.assertEqual(mmr({}, {}, 5, 0.5), [])
        self.assertEqual(mmr({"a": 1}, {}, 0, 0.5), [])

    def test_tie_break_alphabetical(self):
        rel = {"m": 0.5, "n": 0.5}
        self.assertEqual(mmr(rel, {}, 1, 0.5), ["m"])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            mmr({"a": 1}, {}, 2, 1.5)
        with self.assertRaises(ValueError):
            mmr({"a": 1.5}, {}, 1, 0.5)
```

Trace the tie-break test: with no similarities, both candidates have redundancy $0$, so both score $0.5 \times 0.5 = 0.25$. The key `(-score, id)` breaks the tie on the id, and `"m" < "n"`, so m wins. If the implementation broke ties by insertion order instead, this test would catch it on a differently-ordered input. Run these against the reference with `python scripts/check.py 83-mmr`, and against your own implementation with `python scripts/check.py 83-mmr --exercise`.

**What this teaches.** The two $\lambda$ values in the first test are the whole chapter in miniature: the same scores, the same similarities, a different selection, decided by one number. And the tie-break test shows why determinism is a contract: a selector whose ties break differently on different runs cannot be tested or trusted.

</details>

### Q4 · Intermediate: cache the redundancy and sweep lambda honestly

**Question.** Implement the cached-redundancy version of MMR, and design a sweep over $\lambda$ that does not tune on the test set.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Keep one redundancy value per remaining candidate, initialised to $0$. When a document is selected, update each remaining candidate's redundancy to the maximum of its current value and its similarity to the newly selected document — one lookup per candidate. The scores then use the cached redundancy instead of recomputing the maximum.

The result must be identical to the naive version on every input: verify that by running both on the handbook example and on random small inputs, comparing the selections exactly. The running time drops from $O(n \cdot k^2)$ similarity lookups to $O(n \cdot k)$, where $n$ is the pool size and $k$ is the budget.

For the sweep, split the evaluation data into three parts before trying any $\lambda$: a development set for the sweep, a validation set for choosing between the best few $\lambda$ values, and a test set that is touched once, at the end, for the reported number. Fix the relevance scorer, the similarity function, the budget $k$, and the evaluation protocol before the sweep.

Sweep $\lambda$ over the crossover points computed from the development set rather than over a blind grid: one value in each interval between consecutive crossovers is enough, because the selection is constant within an interval. Report, for each $\lambda$: fact coverage, mean relevance, duplicate-token ratio, and selection latency. Choose the $\lambda$ on the validation set, report it on the test set, and state the gap between the two numbers.

**Limits.** The cached version is identical in output to the naive version, so it inherits the greedy counterexample of Section 8: faster does not mean more optimal. A $\lambda$ that is right for one corpus can be wrong for another, so report the corpus duplication rate alongside the chosen $\lambda$.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that MMR improves on top- $k$ relevance ranking for a RAG system?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze the task suite: the same questions, corpus, relevance scorer, similarity function, budget $k$, and fact-coverage labels — the atomic facts each correct answer needs. Run top- $k$ ($\lambda = 1.0$) and MMR at three $\lambda$ values chosen on a development split, and compare on the same questions. Report fact coverage, answer correctness judged by a frozen checker, duplicate-token ratio, and end-to-end latency. Use paired comparisons: for each question, record which method covered more facts, so the comparison measures the method rather than the difficulty of the questions.

Also report the failure mode explicitly: the questions where MMR covered fewer facts than top- $k$, and whether the cause was a low-relevance diverse pick displacing a relevant document. That failure mode is the price of diversity, and a report that hides it is not a report. State the limits: the experiment measures reranking on a frozen corpus with a frozen scorer, not live retrieval; the similarity function is itself a model with errors; and the fact-coverage labels bound everything the experiment can see. A real deployment needs online monitoring of answer completeness, not just an offline suite.

**Limits.** Offline reranking experiments establish mechanism behaviour, not live-system quality. A $\lambda$ that wins on the suite can fail on a corpus with a different duplication rate, and a similarity function that is accurate on the suite can fail on new document types. Production requires the hard relevance floor from Section 10, a cached implementation from Q4, and a rollback rule written before the numbers arrive — for example, "if fact coverage on the live sample falls below the top- $k$ baseline for two consecutive days, revert to top- $k$". State that rule in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Top- $k$ by relevance rewards redundancy: in the handbook example the three most relevant passages were two copies of one fact plus one more, and the passage with the missing fact ranked fourth. MMR scores each candidate by $\lambda \cdot \text{rel}(d) - (1 - \lambda) \cdot \max_{s \in S} \text{sim}(d, s)$, and at $\lambda = 0.5$ it selected $[\text{a}, \text{c}, \text{e}]$ — trading the second most relevant document away for the least relevant one, because the least relevant one brought something new.

The score is a straight line in $\lambda$, and the lines for b and c cross at $\lambda \approx 0.818$, so the knob's effect is a precise boundary, not a feeling. Greedy selection is not optimal: on a three-document counterexample the greedy set is worth $0.5$ while the best set is worth $0.99$, about 51%, because the first pick is made with no redundancy information and can never be revised.

The naive implementation costs $O(n \cdot k^2)$ similarity lookups, and caching the running maximum brings it to $O(n \cdot k)$ — the version you would deploy. And diversity is a ranking over a budget, not a filter: when the budget is large enough to take everything, every document is selected, and MMR only decides the order.

**Self-check.** Can you compute an MMR score by hand, including the maximum-redundancy term? Can you explain why the score lines for b and c cross at $\lambda \approx 0.818$, and what that implies about the choice $\lambda = 0.5$? Can you construct the three-document counterexample where greedy reaches only about 51% of the best set's value, and explain which pick goes wrong?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 83-mmr --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into retrieval diversity, cached similarity, and a layered experiment on redundant evidence tasks. Lesson 84 turns from diversifying a ranking to covering a set of required facts under a budget — the point where diversity becomes a coverage problem with a cost.
