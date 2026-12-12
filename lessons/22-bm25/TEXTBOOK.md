# BM25: lexical ranking that counts

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 21, especially chunking and the unit of evidence

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working ranker and a hand-computed score you can check against the code. Second pass: Sections 5–9, then run the saturation and length experiments in Sections 6 and 8 by hand and in code, changing one variable at a time.

The mathematics in Sections 7 and 8 is the reason the engineering in Sections 5 and 6 exists. Read them in that order and the formulas will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs an exact code](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the ranker](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: how fast does repetition stop paying?](#chapter-section-6)
- [7. From code to a formula](#chapter-section-7)
- [8. The mathematics of saturation](#chapter-section-8)
- [9. The cost of scanning everything](#chapter-section-9)
- [10. Lexical, dense, and hybrid ranking](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs an exact code

Does repeating “refund” multiply its ranking score? Hold document length fixed and vary only the term count.

![Three-panel example: One occurrence — Term count = 1 — Use this contribution as the baseline. / Double the count — Term count = 2 — The contribution rises, but not twofold. / Keep increasing the count — Each extra match adds less — Repeats can't lift the score without bound.](../../docs/diagrams/textbook/22-mobile-example.svg)
**Figure 22.1.** Repeats can't lift the score without bound.

Imagine you run the support search for a software company. A customer types `SKU123` into the search box — a product code, copied from an invoice. Somewhere in your help centre there is a short page that says exactly that code, once, in a single line. There is also a long troubleshooting guide that mentions the words "product", "code", and "error" dozens of times but never mentions `SKU123` at all.

A dense embedding search will often return the long guide first. It understands that the guide is about products and codes, and the short page is just a code with almost no surrounding meaning to embed. The customer, who typed an exact identifier, gets a generic page. The short page — the one that actually answers the question — sits at rank five, below the fold, unread.

This is the lexical retrieval problem, and BM25 is its standard answer. BM25 does not understand meaning. It counts. It counts how often each query term appears in each document, how rare each term is across the whole collection, and how long each document is. A rare term that appears in a short document is strong evidence.

A common term repeated fifty times in a long document is weak evidence. Those three counts, combined in one formula, are enough to put the exact code first — and that is a property no amount of semantic understanding can replace, because meaning and identity are different questions.

The rest of this chapter is about making those counts precise. You will build a BM25 ranker in twelve lines, derive its formula term by term, hand-compute every number in a worked example, and learn exactly where counting stops being enough.

> **Key idea.** BM25 ranks by counting: rare terms weigh more, repeated terms saturate, and long documents are normalized. An exact identifier in a short document beats a vague match in a long one. If you remember one sentence from this chapter, remember that one.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, any code, or any trade-off, there are five words. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later section will feel mysterious.

### term frequency

Term frequency, written $f$, is the number of times a query term appears in one document. Here $f$ is a plain count: $f = 3$ means the term occurs three times in that document. It is the rawest signal in the chapter.

### document frequency

Document frequency, written $df$, is the number of documents in the collection that contain a term at least once. Here $df$ is a count over the corpus: $df = 2$ in a collection of $N = 3$ means two of the three documents contain the term. It measures how common a term is, and commonness is the opposite of evidence.

### inverse document frequency

Inverse document frequency, written $IDF$, is a number that is large when a term is rare and small when it is common. In symbols, $IDF(t) = \log\left(1 + \frac{N - df(t) + 0.5}{df(t) + 0.5}\right)$, where $N$ is the number of documents, $df(t)$ is the document frequency of term $t$, and $\log$ is the natural logarithm. A term in every document has an IDF near zero; a term in one document out of a thousand has an IDF above six.

![Rarity is the evidence: a tall bar and a flat bar](../../docs/diagrams/textbook/22-rarity.svg)
**Figure 22.2.** A term in one document out of a thousand has an IDF above six, while a term in every document has an IDF near zero — rarity is the evidence.

### saturation

Saturation is the property that the tenth occurrence of a term adds far less score than the first. In symbols, the term-frequency factor is $\frac{f(k_1 + 1)}{f + k_1(1 - b + b \cdot dl/avgdl)}$, where $f$ is the term frequency, $k_1$ is a parameter that sets how fast the gain flattens, $b$ is a parameter that sets how strongly length is penalized, $dl$ is the document length, and $avgdl$ is the average document length. As $f$ grows without bound, the factor approaches $k_1 + 1$ and never passes it.

### length normalization

Length normalization is the adjustment that stops long documents from winning simply by containing more words. In symbols, the length factor is $1 - b + b \cdot \frac{dl}{avgdl}$, where $dl$ is the document length, $avgdl$ is the average document length, and $b$ is a parameter between 0 and 1. A document of average length has a factor of 1; a document twice the average has a factor of $1 + b$; and $b = 0$ turns the normalization off entirely.

Notice what is missing from these definitions. There is no mention of vectors, of neural networks, or of any particular embedding model. That is deliberate. BM25 is a counting idea, not a learning idea. You can understand all of it with arithmetic and a three-document corpus, no GPU, no API key, no account. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: **BM25 scores terms, not documents.** The score of a document is a sum over query terms, and each term contributes its own IDF times its own saturated frequency. A document with no query term scores zero for that term — not a small number, exactly zero. Section 10 returns to what that implies for queries whose words never appear in the corpus at all.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a tiny corpus go through the ranker. There are three documents, and the query is `sku123`:

- **Doc a:** `sku123` — one word, the exact code and nothing else.
- **Doc b:** `generic item generic item generic item` — six words, no code at all.
- **Doc c:** `sku123 generic item` — three words, the code once plus two generic words.

The parameters are the standard ones: $k_1 = 1.2$ and $b = 0.75$. Here is the whole run, as measured by running the reference code:

![BM25 worked example: SKU123](../../docs/diagrams/textbook/22-worked-example.svg)
**Figure 22.3.** A short document with the exact rare term SKU123 outranks a long generic description: high IDF, plus length normalization favoring the short doc; repeated matches saturate instead of growing linearly.

The corpus statistics come first. The number of documents is $N = 3$. The document lengths are $dl_a = 1$, $dl_b = 6$, $dl_c = 3$, so the average length is $avgdl = (1 + 6 + 3)/3 = 10/3 \approx 3.333$. The query has one distinct term, `sku123`, and its document frequency is $df = 2$, because docs a and c contain it and doc b does not.

The IDF is the same for every document, because it depends only on the corpus: $IDF = \log\left(1 + \frac{3 - 2 + 0.5}{2 + 0.5}\right) = \log\left(1 + \frac{1.5}{2.5}\right) = \log(1.6) \approx 0.4700$. Hold that number: it is the weight every occurrence of `sku123` will be multiplied by.

Now the per-document part. For doc a, the term frequency is $f = 1$ and the length is $dl = 1$. The length factor is $1 - 0.75 + 0.75 \times 1/3.333 = 0.25 + 0.225 = 0.475$. The saturation factor is $\frac{1 \times 2.2}{1 + 1.2 \times 0.475} = \frac{2.2}{1.57} \approx 1.4013$. Multiply by the IDF: $0.4700 \times 1.4013 \approx 0.6586$. That is doc a's score.

For doc c, the term frequency is also $f = 1$, but the length is $dl = 3$. The length factor is $0.25 + 0.75 \times 3/3.333 = 0.25 + 0.675 = 0.925$. The saturation factor is $\frac{2.2}{1 + 1.2 \times 0.925} = \frac{2.2}{2.11} \approx 1.0427$. Multiply by the IDF: $0.4700 \times 1.0427 \approx 0.4901$. That is doc c's score.

For doc b, the term frequency is $f = 0$. The term contributes nothing, and the score is exactly $0$. There is no partial credit for being about the right topic.

| Doc | Text | $f$ | $dl$ | Length factor | TF factor | Score |
|---|---|---:|---:|---:|---:|---:|
| a | `sku123` | 1 | 1 | 0.475 | 1.4013 | 0.6586 |
| c | `sku123 generic item` | 1 | 3 | 0.925 | 1.0427 | 0.4901 |
| b | `generic item ...` | 0 | 6 | — | 0 | 0 |

The ranking is **a, c, b**, and the reference code returns exactly `['a', 'c', 'b']`. Three things in this table deserve attention.

First, **docs a and c contain the term the same number of times, but a scores higher**. The difference is entirely the length normalization: doc a is one word long, doc c is three. The short document wins because the same evidence is packed into fewer words. That is length normalization doing its job, and it is the reason the exact-code page beats the longer page that also contains the code.

Second, **doc b scores exactly zero, not a small number**. BM25 gives no credit for topical similarity. A document that never contains the query term contributes nothing, however relevant its subject matter. This is both the strength of lexical ranking — it never hallucinates a match — and its weakness, which Section 10 examines.

Third, notice what does not happen. **No document is scored by its length alone.** The length factor only ever modifies the term-frequency factor; it never adds or subtracts a score of its own. A long document with no query term still scores zero. Length normalization is a penalty on evidence, not a score in itself.

Now consider the same corpus with the query `generic item`. Both terms appear in docs b and c, and the measured ranking is `['b', 'c', 'a']`. Doc b scores $1.2610$, doc c scores $0.9801$, and doc a scores $0$. Here the long document wins, because it contains each term three times: repetition still counts, it just saturates. The two queries together show the whole behaviour: rarity and brevity win for the exact code, repetition wins for the common words.

<a name="chapter-section-4"></a>

## 4. Building the ranker

Here is the complete ranker. It is twelve lines long, and you should read every one of them, because there is nothing else hiding behind it — no index, no library, no magic.

```python
import math
from collections import Counter
def rank(query,docs,k):
    if k<0: raise ValueError('k')
    tokens={i:d.lower().split() for i,d in docs.items()}; n=len(tokens)
    if not n: return []
    avg=sum(map(len,tokens.values()))/n or 1; q=set(query.lower().split()); scores={}
    df={t:sum(t in v for v in tokens.values()) for t in q}
    for i,words in tokens.items():
        c=Counter(words); norm=1.2*(.25+.75*len(words)/avg)
        scores[i]=sum(math.log1p((n-df[t]+.5)/(df[t]+.5))*c[t]*2.2/(c[t]+norm) for t in q)
    return sorted(scores,key=lambda i:(-scores[i],i))[:k]
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`if k<0: raise ValueError('k')` validates the request before anything else happens. A negative $k$ asks for a negative number of results, which is meaningless, and the code refuses it loudly. **Validation happens before execution, always.** Notice what is not rejected: $k = 0$ is legal and returns an empty list, and a $k$ larger than the number of documents simply returns all of them, truncated by the final slice.

`tokens={i:d.lower().split() for i,d in docs.items()}; n=len(tokens)` tokenizes every document once, up front. The tokenizer is lowercase whitespace splitting: `SKU123` and `sku123` become the same token, and punctuation stays attached to its word. This is an explicit teaching approximation, and it is worth naming as one. Real systems use a tokenizer that handles punctuation, stemming, and languages without spaces, and the choice of tokenizer is part of the retrieval contract — change it and every score changes. The lab uses whitespace so that you can count by hand.

`if not n: return []` handles the empty corpus. Zero documents produce zero results, not an error. The danger here is not in the ranker but in the caller: a pipeline that assumes every query returns at least one result will crash on an empty index. The contract is explicit — empty in, empty out.

`avg=sum(map(len,tokens.values()))/n or 1` computes the average document length, with a guard: if every document is empty, the sum is 0, and `or 1` replaces the average with 1 rather than dividing by zero later. An empty document has length 0, and its length factor becomes $0.25$ — the minimum — which is the correct behaviour: an empty document can never score above zero anyway, because its term frequencies are all zero.

`q=set(query.lower().split())` takes the distinct query terms. The `set` matters: a query term repeated twice in the query is counted once, not twice. A query of `sku123 sku123` scores the same as `sku123`, because the query is a set of terms to match, not a bag of weights.

`df={t:sum(t in v for v in tokens.values()) for t in q}` counts, for each query term, how many documents contain it. This is the document frequency from Section 2, computed by scanning every document. It is the most expensive step in the code, and it is the reason production uses an inverted index: instead of scanning all documents for each term, an index stores the list of documents per term directly. The lab scans, because the corpus is tiny and the scan makes the definition visible.

`c=Counter(words); norm=1.2*(.25+.75*len(words)/avg)` prepares each document's counts. The `Counter` is the term-frequency table for one document. The `norm` is $k_1 \times (1 - b + b \cdot dl/avgdl)$ with $k_1 = 1.2$ and $b = 0.75$, written in its factored form: $1.2 \times (0.25 + 0.75 \times dl/avgdl)$. Notice that $0.25 = 1 - 0.75$ and $0.75 = b$ — the two constants in the code are $1 - b$ and $b$, not magic numbers. If you change $b$, both must change together.

`scores[i]=sum(math.log1p((n-df[t]+.5)/(df[t]+.5))*c[t]*2.2/(c[t]+norm) for t in q)` is the whole formula in one line. Read it as three factors multiplied together for each query term: `math.log1p((n-df[t]+.5)/(df[t]+.5))` is the IDF, where `log1p(x)` computes $\log(1 + x)$ accurately for small $x$; `c[t]` is the term frequency $f$; and `2.2/(c[t]+norm)` is the saturation factor $(k_1 + 1)/(f + k_1(\ldots))$ with the $f$ in the numerator already accounted for — the product `c[t]*2.2/(c[t]+norm)` is exactly $\frac{f(k_1+1)}{f + norm}$.

Terms absent from the document contribute $c[t] = 0$, so their product is zero, and the sum simply skips them.

`return sorted(scores,key=lambda i:(-scores[i],i))[:k]` ranks the documents and takes the top $k$. The sort key is a pair: minus the score, then the document id. The minus sign sorts by descending score, and the id breaks ties deterministically — two documents with equal scores always come out in the same order, sorted by id.

The test suite pins this down: `rank('x', {'b':'', 'a':''}, 2)` returns `['a', 'b']`, because both documents score zero and `a` sorts before `b`. Deterministic ties are not a nicety; they are what make the ranking reproducible, debuggable, and testable.

### Trying it with the worked example

Run the reference on the three-document corpus from Section 3 and check the output against the table you already traced by hand:

```python
rank('sku123', {'a': 'sku123', 'b': 'generic item generic item generic item', 'c': 'sku123 generic item'}, 3)
# ['a', 'c', 'b']
rank('generic item', {'a': 'sku123', 'b': 'generic item generic item generic item', 'c': 'sku123 generic item'}, 3)
# ['b', 'c', 'a']
```

Trace the first call by hand before you run it. The query has one term, `sku123`, with $df = 2$ and $IDF \approx 0.4700$. Doc a scores $0.6586$, doc c scores $0.4901$, doc b scores $0$. The sort puts a first, c second, b last. The test suite in [test_lab.py](test_lab.py) checks the contract — including the empty corpus and the rejected $k$ — and you can run it with `python scripts/check.py 22-bm25`.

### What this code is not

This is not a search engine. It scans every document for every query, which is $O(N)$ per term, and it holds every token list in memory. A production system builds an inverted index once and answers queries from it. This is not a semantic ranker: it cannot match a paraphrase, a synonym, or a translation, and it will score a document that negates the query term exactly as highly as one that affirms it.

And this is not a tuned system: $k_1 = 1.2$ and $b = 0.75$ are the standard defaults, not values fitted to your corpus, and Section 12, Q4 explains how to fit them properly.

That spareness is the point. When you later use a real search library, it will do many things at once: index, tokenize, stem, tune. Each of those features will be easier to understand because you have already seen the twelve lines underneath. Libraries add convenience. They do not change the formula.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A ranker that only works when everything goes right is a demo. The interesting part of the design is the failure exits, because a pipeline meets far more awkward corpora in production than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**A negative $k$.** Asking for $-1$ results is meaningless, and the code rejects it with `ValueError('k')` before any scoring happens. The boundary is worth noting: $k = 0$ is legal and returns `[]`, because asking for zero results is a coherent request, just an empty one. The test suite checks exactly this edge: `rank('x', {}, -1)` must raise, while `rank('x', {}, 2)` returns `[]`.

**An empty corpus.** Zero documents produce an empty list, as Section 4 showed. The subtle case is a corpus of empty documents: `rank('x', {'b':'', 'a':''}, 2)` returns `['a', 'b']`, because both documents score zero and the tie is broken by id. An empty document never scores above zero — it contains no terms — but it still appears in the ranking when $k$ is large enough. A caller that assumes every returned document matched the query will be surprised.

**A query term that appears nowhere.** If no document contains a query term, its $df$ is 0, and the IDF is $\log(1 + (N + 0.5)/0.5)$, which is large — the rarest possible value. But the term frequency is 0 in every document, so the term contributes zero to every score, and the IDF never matters.

The ranking falls back to the other query terms, or to all-zero ties broken by id. The large IDF is harmless here, but it reveals a design choice: this IDF formula never goes negative, so a term in every document still contributes a small positive weight rather than being ignored entirely.

**A corpus of one document.** With $N = 1$, the average length is that document's length, so the length factor is exactly 1 for it, and the IDF of any term it contains is $\log(1 + (1 - 1 + 0.5)/(1 + 0.5)) = \log(1.333\ldots) \approx 0.2877$. Every term has the same IDF, so the ranking is decided purely by term frequency and saturation. A single-document corpus cannot distinguish rare terms from common ones, because rarity is a property of the collection, not of the document.

**The silent danger: tokenization mismatch.** The lab lowercases and splits on whitespace, so `SKU123`, `sku123`, and `sku123.` are three different tokens only if the case and punctuation differ — the first two match after lowercasing, but `sku123.` with its trailing period does not match `sku123`. In production, a query typed by a user and a document written by an author go through different paths, and if the two tokenizers disagree, exact matches silently fail.

The fix is to tokenize the query and the documents with the same function, and to test that function on the actual query log, not on clean examples. The lab's tokenizer is a teaching approximation that must be replaced — and, more importantly, shared — before production.

> **Common mistake.** Treating BM25 as a semantic model. A document that says "this product does not support SKU123" scores exactly as highly as one that says "this product is SKU123", because BM25 counts the term and never reads the negation. Lexical ranking is not entailment, and a high score is not evidence that the document supports the answer.

<a name="chapter-section-6"></a>

## 6. The hard question: how fast does repetition stop paying?

So far the term frequency has been a given. Now it becomes a question, and it is the central question of the chapter: how much is the tenth occurrence of a term worth, compared with the first? The answer is the saturation curve, and it is the reason BM25 exists instead of plain term counting.

Fix the length factor at 1 — a document of exactly average length — and $k_1 = 1.2$. The term-frequency factor is then $\frac{f \times 2.2}{f + 1.2}$. Here is what it actually gives, measured by running the formula:

| $f$ | TF factor | Gain over $f = 1$ |
|---:|---:|---:|
| 1 | 1.000 | 1.00× |
| 2 | 1.375 | 1.38× |
| 3 | 1.571 | 1.57× |
| 5 | 1.774 | 1.77× |
| 10 | 1.964 | 1.96× |
| 20 | 2.075 | 2.08× |
| 100 | 2.174 | 2.17× |

Read the table as a story of diminishing returns. The first occurrence is worth 1.000. The second adds 0.375. The tenth occurrence brings the total to only 1.964 — not 10, as plain counting would give, and not even 2. The hundredth occurrence brings it to 2.174, barely above the tenth. The factor approaches its ceiling of $k_1 + 1 = 2.2$ and never passes it: no matter how many times a term repeats, it can contribute at most 2.2 times what a single occurrence contributes.

This is the editorial question for the lesson, and the answer is the same: two equal-length documents containing a query term once and ten times compare as 1 against $22/11.2 \approx 1.964$, not 1 against 10. The arithmetic is $f = 1$ gives $\frac{1 \times 2.2}{1 + 1.2} = \frac{2.2}{2.2} = 1$, and $f = 10$ gives $\frac{10 \times 2.2}{10 + 1.2} = \frac{22}{11.2} \approx 1.964$.

Now the other side of the trade: length. Keep $f = 1$ and double the document length, from average to twice the average. The length factor goes from 1 to $0.25 + 0.75 \times 2 = 1.75$, and the factor falls from $\frac{2.2}{1 + 1.2} = 1.000$ to $\frac{2.2}{1 + 1.2 \times 1.75} = \frac{2.2}{3.1} \approx 0.710$. The same single occurrence is worth 29% less in a document twice as long. That is the length penalty doing its job: the evidence is diluted across twice as many words.

![BM25 vs dense retrieval](../../docs/diagrams/textbook/22-vs-dense.svg)
**Figure 22.4.** BM25 wins on exact IDs and rare terms but cannot match paraphrases; dense embeddings win on meaning but can miss exact codes; production uses an inverted index instead of scanning all documents.

The parameter $k_1$ sets where the ceiling sits and how fast the curve approaches it. A larger $k_1$ raises the ceiling — $k_1 = 2$ would cap the factor at 3 — and makes the curve climb more slowly toward it, so repetition keeps paying for longer. A smaller $k_1$ lowers the ceiling and flattens the curve sooner, so the second occurrence is worth almost as much as the tenth.

The default $k_1 = 1.2$ is a compromise fitted decades ago on news corpora, not a law of nature. Section 12, Q4 explains how to fit it to your own corpus — on validation data, never on the test set.

![Saturation curve: steep, then flat](../../docs/diagrams/textbook/22-saturation-curve.svg)
**Figure 22.5.** The factor climbs steeply from the origin and flattens toward its ceiling: 1.000 at f = 1, 1.964 at f = 10, 2.174 at f = 100. A single occurrence in a short document counts for far more than the same occurrence in a long one.

There is no formula that outputs the right $k_1$ and $b$, and anyone who sells you one is selling a default, not a derivation. The honest procedure is a sweep on validation data, and the editorial extension for this lesson states it: compare overlap, TF, and BM25 with a fixed tokenizer and relevance judgments; sweep $k_1$ and $b$ on validation only; report recall, nDCG, and query latency on held-out data.

Add empty documents, unseen terms, and length extremes. Use real corpus counts rather than invented IDF values or answer accuracy. Section 12, Q4 turns this into a concrete design.

<a name="chapter-section-7"></a>

## 7. From code to a formula

Up to now the score has been something you observe by running the code. It is useful to step back and write the formula as a whole, because the formula makes the design's three ingredients explicit — and explicit ingredients can be reasoned about separately.

The BM25 score of document $D$ for query $Q$ is:

$$\text{score}(D, Q) = \sum_{t \in Q} IDF(t) \cdot \frac{f(t, D) \cdot (k_1 + 1)}{f(t, D) + k_1 \cdot \left(1 - b + b \cdot \frac{|D|}{avgdl}\right)}$$

Here $Q$ is the set of distinct query terms, $t$ is one query term, $D$ is the document being scored, $f(t, D)$ is the term frequency of $t$ in $D$, $|D|$ is the length of $D$ in tokens, $avgdl$ is the average document length in the corpus, $k_1$ is the saturation parameter, $b$ is the length-normalization parameter, and $IDF(t)$ is the inverse document frequency of $t$. The sum runs over the distinct query terms, so a term repeated in the query is counted once.

The IDF is:

$$IDF(t) = \log\left(1 + \frac{N - df(t) + 0.5}{df(t) + 0.5}\right)$$

Here $N$ is the number of documents in the corpus, $df(t)$ is the document frequency of $t$ — the number of documents containing it at least once — and $\log$ is the natural logarithm. The $+0.5$ terms are smoothing constants: they keep the fraction defined when $df(t) = 0$ or $df(t) = N$, and they keep the IDF positive even for a term in every document.

Work it out for the numbers in this chapter. For the corpus of Section 3, $N = 3$ and the query term `sku123` has $df = 2$, so $IDF = \log(1 + 1.5/2.5) = \log(1.6) \approx 0.4700$. For a term in exactly one of the three documents, $df = 1$, and $IDF = \log(1 + 2.5/1.5) = \log(2.666\ldots) \approx 0.9808$.

For a term in all three documents, $df = 3$, and $IDF = \log(1 + 0.5/3.5) = \log(1.1429) \approx 0.1335$. The rarest term weighs about seven times the most common one, even in a corpus of three.

Now scale the corpus up, keeping the same formula. For $N = 1000$, a term in one document has $df = 1$ and $IDF = \log(1 + 999.5/1.5) = \log(667.33\ldots) \approx 6.5033$. A term in half the documents has $df = 500$ and $IDF = \log(1 + 500.5/500.5) = \log(2) \approx 0.6931$. A term in every document has $df = 1000$ and $IDF = \log(1 + 0.5/1000.5) = \log(1.0005) \approx 0.0005$. The rarest term weighs about thirteen thousand times the most common one.

| $N$ | $df$ | $IDF$ |
|---:|---:|---:|
| 3 | 1 | 0.9808 |
| 3 | 2 | 0.4700 |
| 3 | 3 | 0.1335 |
| 1,000 | 1 | 6.5033 |
| 1,000 | 500 | 0.6931 |
| 1,000 | 1,000 | 0.0005 |

Every value in this table was computed from the formula above, and every one matches what the code computes: the code's `math.log1p((n-df[t]+.5)/(df[t]+.5))` is exactly this IDF, with `log1p(x)` computing $\log(1 + x)$. When a formula and a program agree on six different inputs, you can trust the formula to reason about the cases you have not run yet.

Notice what the table says about scale. The IDF grows like $\log(N/df)$: doubling the corpus adds a constant to the IDF of a rare term, while the IDF of a ubiquitous term stays near zero whatever the corpus size. That logarithmic growth is why BM25 keeps working as a corpus grows from three documents to three million: the rare terms get steadily more weight, and the common terms never do.

<a name="chapter-section-8"></a>

## 8. The mathematics of saturation

Section 6 showed the saturation curve. Now derive it, because the derivation shows that the ceiling is not an accident of the numbers — it is built into the shape of the formula.

Fix the length factor at 1, so the document is exactly average length. The term-frequency factor is then:

$$g(f) = \frac{f \cdot (k_1 + 1)}{f + k_1}$$

Here $f$ is the term frequency, $k_1$ is the saturation parameter, and $g(f)$ is the factor by which one term's IDF is multiplied. Three properties of this function explain everything in the table from Section 6.

First, $g(0) = 0$. A term that never appears contributes nothing. That is the zero in doc b's row of the Section 3 table, derived rather than asserted.

Second, $g(1) = \frac{k_1 + 1}{1 + k_1} = 1$. A single occurrence contributes exactly its IDF, no more and no less. The IDF is calibrated so that one occurrence is the unit of evidence, and every other frequency is measured against it. With $k_1 = 1.2$, $g(1) = \frac{2.2}{2.2} = 1$.

Third, as $f$ grows without bound, $g(f)$ approaches $k_1 + 1$. Divide the numerator and the denominator by $f$: $g(f) = \frac{k_1 + 1}{1 + k_1/f}$, and as $f \to \infty$ the term $k_1/f$ vanishes, leaving $k_1 + 1$. With $k_1 = 1.2$, the ceiling is 2.2, and the table confirms it: $g(100) = 2.174$, still below 2.2, still climbing, but with almost nothing left to gain.

![The mathematics of saturation: g(f) and its ceiling](../../docs/diagrams/textbook/22-saturation-math.svg)
**Figure 22.6.** The saturation factor g(f) starts at 0, passes through 1 at f = 1, and flattens toward the ceiling k₁ + 1 = 2.2; at f = 10 it is 1.964 and at f = 100 it is 2.174 — almost nothing left to gain.

> **Key idea.** Saturation is a ceiling, not a slope. The factor $g(f)$ starts at 0, passes through 1 at $f = 1$, and approaches $k_1 + 1$ from below, never reaching it. The tenth occurrence is worth less than the second, and the hundredth is worth almost nothing at all.

Now the length factor, derived the same way. The full denominator is $f + k_1 \cdot (1 - b + b \cdot dl/avgdl)$, so the length factor multiplies $k_1$, not $f$. A document twice the average length, with $b = 0.75$, has a length factor of $0.25 + 0.75 \times 2 = 1.75$, so its effective $k_1$ is $1.2 \times 1.75 = 2.1$ instead of 1.2.

Two things happen at once: the ceiling rises — the document can now gain up to $k_1 + 1 = 2.2$ times its IDF, unchanged, because the ceiling is on $g(f)$ as a whole — but the curve climbs more slowly, so a single occurrence is worth less. That is exactly the 0.710 measured in Section 6: $\frac{2.2}{1 + 2.1} = \frac{2.2}{3.1} \approx 0.710$.

The parameter $b$ sets how strongly this penalty applies. With $b = 0$, the length factor is 1 for every document, and length is ignored entirely: a 10,000-word document and a 10-word document are scored on frequency alone. With $b = 1$, the length factor is exactly $dl/avgdl$, and the penalty is at full strength.

The default $b = 0.75$ is a compromise: length matters, but a long document that repeats a term many times can still outscore a short one, as doc b did for the query `generic item` in Section 3.

Now the assumptions, because they matter as much as the formula. The derivation assumed the query terms are independent — that the score of a document is the sum of its terms' contributions, with no interaction between them. Real queries violate this: `new york` is not `new` plus `york`, and a document containing both terms together is worth more than the sum of the parts.

BM25 has no phrase handling, no proximity, and no interaction term. So the sum is not a prediction of a real query's quality. It is a teaching model, and its value is what it motivates: add phrase and proximity features when multi-word queries matter, and never mistake a sum of term scores for a judgment about meaning.

<a name="chapter-section-9"></a>

## 9. The cost of scanning everything

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the ranker costs to run, and why the lab's design cannot be the production design.

Look again at the code. For each query term, the document frequency is computed by scanning every document: `sum(t in v for v in tokens.values())`. For each document, the score is computed by summing over the query terms. The total work per query is proportional to $N \times |Q|$, where $N$ is the number of documents and $|Q|$ is the number of distinct query terms.

For the three-document corpus in this chapter, that is trivial. For a corpus of three million documents and a five-term query, it is fifteen million membership tests per query — before any embedding, any reranking, or any generation.

The fix is the inverted index: a map from each term to the list of documents containing it, built once when the corpus is indexed. Answering a query then means looking up $|Q|$ lists and scoring only the documents that appear in at least one of them, which is usually a tiny fraction of $N$.

The index costs memory — one entry per distinct term per document it appears in — and it costs maintenance, because every new document must update it. But it turns a per-query scan of the whole corpus into a lookup plus a scoring pass over the candidates, and that is the difference between a demo and a search engine.

There is a subtler cost in the same code. The token lists for every document are held in memory: `tokens={i:d.lower().split() for i,d in docs.items()}`. For a large corpus, that memory is proportional to the total size of the corpus, and the tokenization is repeated on every run. Production separates indexing from querying: tokenize once, store the index, and load only what a query needs.

Finally, the ranking itself has a cost worth naming. Sorting all $N$ documents to take the top $k$ is $O(N \log N)$, and when $k$ is small — ten results out of three million — a heap that keeps only the top $k$ is $O(N \log k)$, which is strictly cheaper. The code sorts everything, because three documents make the difference invisible. At scale, the difference is the difference between a query that returns in milliseconds and one that does not.

<a name="chapter-section-10"></a>

## 10. Lexical, dense, and hybrid ranking

Three ways to rank documents, and the choice between them is the first architectural decision in any retrieval system. Each one is right for some queries and wrong for others, and the failure mode of each is the reason the next one exists.

A **lexical** ranker, BM25, counts exact term matches. It is predictable, cheap, explainable, and unbeatable on identifiers: product codes, error codes, names, numbers. Its weakness is the one from Section 3: it cannot match a paraphrase, a synonym, or a translation, and it scores a negation exactly as highly as an affirmation. It is the right choice when queries contain exact terms that must match exactly — and the wrong choice when users describe what they want in their own words.

A **dense** ranker embeds the query and the documents into vectors and ranks by similarity. It matches meaning: a query about "refunds" finds a page about "returns" even if the words differ. Its weakness is the mirror image: it can miss an exact code, because the code's embedding is dominated by its surrounding words, and it is opaque — when it ranks a document first, there is no count to point at and explain why.

Dense ranking is the right choice when queries are expressed in natural language and the vocabulary is unpredictable — and the wrong choice when the query is an identifier.

A **hybrid** ranker runs both and merges the results, which is the subject of Lesson 23. It inherits the strengths of both and the costs of both: two indexes, two scoring passes, and a fusion step that must combine scores that live on different scales. Hybrid ranking is the right choice when the query log contains both kinds of query — and a research project, not a default, when one kind dominates.

> **Key idea.** Start with the simplest verifiable ranker. Add dense retrieval only when paraphrase failures show up in measurement. Add hybrid fusion only when both failure modes appear in the same query log. Each step up costs predictability, and predictability is what lets you explain, test, and debug a ranking.

A support search dominated by error codes and product IDs does not need embeddings. If you find yourself training a bi-encoder for queries that are mostly identifiers, stop and check the query log first.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "More occurrences always mean a better match."** No. Term frequency saturates at $k_1 + 1$: the tenth occurrence is worth 1.96 times the first, not 10 times. A document that repeats a term fifty times is barely better than one that repeats it ten times, and plain term counting is the mistake BM25 was built to fix.

> **Misunderstanding 2 — "A high BM25 score means the document supports the answer."** No. BM25 counts the term and never reads the negation. A document that says a product does not support `SKU123` scores exactly as highly as one that says it is `SKU123`. Lexical ranking is not entailment, and a score is not evidence of support.

> **Misunderstanding 3 — "Long documents always win because they contain more words."** No. Length normalization penalizes long documents: a single occurrence in a document twice the average length is worth 0.710 instead of 1.000. Long documents win only when their repetition outweighs the penalty, as doc b did for `generic item`.

> **Misunderstanding 4 — "IDF is a property of a term."** No. IDF is a property of a term in a corpus. The same term has $IDF \approx 0.9808$ in a three-document corpus where it appears once, and $IDF \approx 6.5033$ in a thousand-document corpus where it appears once. Change the corpus and every score changes, which is why the corpus statistics are part of the retrieval contract.

> **Misunderstanding 5 — "BM25 understands what the query means."** No. BM25 understands which terms appear where, and how often. It has no notion of synonym, paraphrase, or meaning, and a query whose words never appear in the corpus scores every document zero. Meaning is a dense ranker's job, and Lesson 23 is where the two meet.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing a score by hand before trusting the code.

### Q1 · Beginner: saturation, once versus ten times

**Question.** Two equal-length documents contain a query term once and ten times. With $k_1 = 1.2$ and the length factor equal to 1, compare the term-frequency multipliers.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The multiplier is $g(f) = \frac{f \times 2.2}{f + 1.2}$. For $f = 1$: $g(1) = \frac{2.2}{2.2} = 1$. For $f = 10$: $g(10) = \frac{22}{11.2} \approx 1.964$. The ratio is $1.964 : 1$, not $10 : 1$.

**Answer.** 1 for one occurrence, $\approx 1.964$ for ten occurrences.

**What this teaches.** Repetition pays, but it pays less with every occurrence, and it stops paying at 2.2. A document stuffed with a keyword is barely better than one that mentions it ten times, which is why keyword stuffing stopped working decades ago.

</details>

### Q2 · Calculation: hand-compute a ranking

**Question.** Rank the three documents of Section 3 for the query `sku123`, showing every step: corpus statistics, IDF, length factors, saturation factors, and final scores.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The corpus has $N = 3$ documents with lengths 1, 6, and 3, so $avgdl = 10/3 \approx 3.333$. The query term `sku123` has $df = 2$, so $IDF = \log(1 + 1.5/2.5) = \log(1.6) \approx 0.4700$. Doc a: $f = 1$, length factor $0.25 + 0.75 \times 1/3.333 = 0.475$, saturation factor $\frac{2.2}{1 + 1.2 \times 0.475} = \frac{2.2}{1.57} \approx 1.4013$, score $0.4700 \times 1.4013 \approx 0.6586$.

Doc c: $f = 1$, length factor $0.25 + 0.75 \times 3/3.333 = 0.925$, saturation factor $\frac{2.2}{1 + 1.2 \times 0.925} = \frac{2.2}{2.11} \approx 1.0427$, score $0.4700 \times 1.0427 \approx 0.4901$. Doc b: $f = 0$, score exactly 0. Ranking: a, c, b.

**Answer.** a $\approx 0.6586$, c $\approx 0.4901$, b $= 0$; ranking `['a', 'c', 'b']`.

**What this teaches.** Every number in a BM25 ranking is hand-computable from three counts and two parameters. When a ranking surprises you, recompute it by hand: the arithmetic will show whether the surprise is in the IDF, the saturation, or the length.

</details>

### Q3 · Coding: implement and test the failure exits

**Question.** Write tests for the rejected $k$, the empty corpus, and the deterministic tie-break, and implement `rank` so they pass.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing "this must not happen" is a test that expects the exception. For $k$, `rank('x', {}, -1)` must raise `ValueError`. For the empty corpus, `rank('x', {}, 2)` must return `[]` — an empty list, not an error. For the tie-break, two empty documents must come out sorted by id: `rank('x', {'b':'', 'a':''}, 2)` returns `['a', 'b']`, because both score zero and the sort key falls through to the id.

```python
with self.assertRaises(ValueError):
    rank('x', {}, -1)
assert rank('x', {}, 2) == []
assert rank('x', {'b': '', 'a': ''}, 2) == ['a', 'b']
assert rank('sku123', {'a': 'generic item', 'b': 'sku123'}, 1) == ['b']
```

Trace the last assertion by hand. The corpus has $N = 2$ documents with lengths 2 and 1, so $avgdl = 1.5$. The query term `sku123` has $df = 1$, so $IDF = \log(1 + 1.5/1.5) = \log(2) \approx 0.6931$. Doc b: $f = 1$, length factor $0.25 + 0.75 \times 1/1.5 = 0.75$, saturation factor $\frac{2.2}{1 + 1.2 \times 0.75} = \frac{2.2}{1.9} \approx 1.1579$, score $\approx 0.8026$. Doc a: $f = 0$, score 0. With $k = 1$, only `b` is returned.

**What this teaches.** Boundary tests are the contract. The tie-break test is the one that catches a sort key without a deterministic second element, and the empty-corpus test is the one that catches a ranker that assumes every query matches something. Both are one-line tests, and both protect a real production failure.

</details>

### Q4 · Intermediate: tune $k_1$ and $b$ properly

**Question.** How would you choose $k_1$ and $b$ for a real corpus, and how would you know the choice is right?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Start from the editorial extension: fix the tokenizer and the relevance judgments first, because changing either one changes every score and makes the sweep meaningless. Compare three rankers on the same data — plain term overlap, raw TF, and BM25 — so the gain from saturation and normalization is measured, not assumed.

Sweep $k_1$ over a small grid, for example 0.8, 1.2, and 2.0, and $b$ over 0, 0.5, and 0.75, on validation data only. For each setting, report recall and nDCG on held-out data, plus query latency, because a better ranker that is ten times slower is not a free win.

Add the edge cases to the evaluation set: empty documents, query terms that appear nowhere, and documents at the length extremes, so the tuned parameters are tested where they are most likely to break. Freeze the winning settings, then report them once on the test set. If the sweep finds that $b = 0$ wins, say so. A sweep tuned on the test set is not a measurement; it is a leak.

**What this teaches.** Parameters are fitted, not chosen. The measurements that matter — recall, nDCG, latency — are all computable from a corpus with relevance judgments, with no model in the loop, and the validation-test split is what keeps the measurement honest.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that BM25 improves on plain term overlap, and where would you stop using it?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a corpus that covers exact-identifier queries, natural-language queries, paraphrases of the same information need, and negations — documents that contain the query terms but deny them. For each query, record the relevance judgments and the query class. Run plain overlap, raw TF, and BM25 against the same corpus, the same tokenizer, and the same top- $k$. Report recall and nDCG overall and per query class, plus query latency.

The per-class breakdown is the point of the experiment. BM25 should win on the identifier class and lose on the paraphrase class, and the negation slice should show that all three lexical rankers score denials as highly as affirmations. That result is not a failure of the experiment; it is the evidence that lexical ranking needs a dense complement, which is Lesson 23.

Prefer BM25 alone when the query log is dominated by exact terms. Add dense retrieval when paraphrase failures show up in measurement. Add a reranker only when the top- $k$ list contains the right documents in the wrong order.

**Limits.** A frozen corpus establishes mechanism behaviour, not live-user quality. A ranker that wins on nDCG can still lose on downstream answer quality if its top documents are harder for the generator to use, and a sweep on one corpus may not transfer to another. Production requires an inverted index, query-log monitoring, and online evaluation against user-visible outcomes — none of which a frozen corpus can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

BM25 ranks by counting: the score of a document is the sum over distinct query terms of IDF times a saturated term-frequency factor, with length normalization penalizing long documents. The IDF is $\log(1 + (N - df + 0.5)/(df + 0.5))$, large for rare terms and near zero for ubiquitous ones, growing like $\log(N/df)$ as the corpus grows.

The term-frequency factor $\frac{f(k_1+1)}{f + k_1(\ldots)}$ starts at 0, passes through 1 at $f = 1$, and approaches the ceiling $k_1 + 1$ from below, so the tenth occurrence is worth 1.964 times the first and the hundredth barely more. A single occurrence in a document twice the average length is worth 0.710 instead of 1.000, which is length normalization doing its job.

The lab scans every document per query, which is $O(N \times |Q|)$, and production replaces the scan with an inverted index. And BM25 counts terms, never meaning: it cannot match a paraphrase, it scores a negation as highly as an affirmation, and a high score is not evidence that the document supports the answer.

**Self-check.** Can you hand-compute the ranking of the three-document corpus for `sku123` without running the code? Can you derive the saturation ceiling $k_1 + 1$ from the formula, and explain why $g(1) = 1$ exactly? Can you write a new tie-break test, add it to the tests, and show it failing on an implementation that sorts by score alone?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 22-bm25 --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into parameter tuning on validation data and the SciFact experiment. Lesson 23 merges this ranker with a dense one — the point where counting meets meaning.
