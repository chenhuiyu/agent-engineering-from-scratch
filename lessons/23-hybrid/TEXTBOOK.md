# Hybrid search: merging two rankers with reciprocal rank fusion

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 21–22, especially chunking and BM25

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working fusion function and a hand-computed score you can check against the code. Second pass: Sections 5–9, then run the fusion-constant experiments in Sections 6 and 8 by hand and in code, changing one variable at a time.

The mathematics in Sections 7 and 8 is the reason the engineering in Sections 5 and 6 exists. Read them in that order and the formulas will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question with two right answers](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the fusion function](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: what does the constant do?](#chapter-section-6)
- [7. From code to a formula](#chapter-section-7)
- [8. The mathematics of agreement](#chapter-section-8)
- [9. The cost of running two retrievers](#chapter-section-9)
- [10. RRF, score fusion, and reranking](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question with two right answers

One ranker puts A first and another puts B first. Can C win if both rankers found it?

![Three-panel example: Keyword ranking — A first, C second — A gets just one contribution. / Vector ranking — B first, C second — B also gets one contribution. / Add reciprocal rank scores — C: 2 / 62 > 1 / 61 — With c = 60, C ranks first.](../../docs/diagrams/textbook/23-mobile-example.svg)
**Figure 23.1.** With c = 60, C ranks first.

Imagine you run the support search for a software company. A customer types `refund annual plan` into the search box. Two rankers look at the same corpus and disagree.

The BM25 ranker returns the billing page first. It contains the words "refund" and "annual plan" exactly, and nothing in the corpus matches the query terms better. The dense ranker returns a different page first: a help article about "getting your money back when you cancel a yearly subscription". It contains neither "refund" nor "annual plan", but it is about exactly what the customer wants, and the embedding knows it.

Which ranker is right? Both of them. The billing page is the exact-match answer; the help article is the meaning-match answer. Either one alone would satisfy some customers and fail others. The customer who typed the product code from their invoice needs the first. The customer who described their situation in their own words needs the second. A search system that runs only one ranker has already decided, before seeing the query, which kind of customer matters more.

This is the hybrid retrieval problem, and reciprocal rank fusion — RRF — is its standard answer. RRF does not try to compare the two rankers' scores, because those scores live on different scales and cannot be compared honestly. Instead it combines the ranks: a document ranked second by both rankers can beat a document ranked first by only one. Ranks are the common currency, and fusion is the exchange.

The rest of this chapter is about making that exchange precise. You will build a fusion function in seven lines, derive its formula term by term, hand-compute every number in a worked example, and learn exactly where rank fusion stops being enough.

> **Key idea.** Lexical and dense scores live on different scales and cannot be compared directly. Reciprocal rank fusion merges ranks instead of scores: a document ranked second by both retrievers can beat one ranked first by just one. If you remember one sentence from this chapter, remember that one.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, any code, or any trade-off, there are five words. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later section will feel mysterious.

### ranking

A ranking is an ordered list of document ids, best first, produced by one retriever for one query. Here a ranking is written as a list like `['A', 'B', 'C']`, where `A` is the retriever's top result. The position of a document in the list is its rank, and ranks start at 1, not 0: the first document has rank 1.

### fusion

Fusion is the combination of two or more rankings into a single ranking. Here fusion takes the rankings as its only input: it never sees the scores that produced them, the embeddings behind them, or the query that prompted them. That blindness is deliberate, and it is what makes fusion robust.

### reciprocal rank

A reciprocal rank is one divided by a constant plus a rank: $\frac{1}{c + r}$, where $r$ is the rank of a document in one ranking and $c$ is the fusion constant. A document ranked 1st contributes $\frac{1}{c + 1}$; a document ranked 10th contributes $\frac{1}{c + 10}$. The reciprocal is what makes high ranks worth much more than low ones, and the constant is what sets how much more.

### fusion constant

The fusion constant, written $c$, is the number added to every rank before taking the reciprocal. Here $c = 60$ is the standard default, from the original RRF paper. A large $c$ flattens the differences between ranks; a small $c$ sharpens them. Section 8 derives exactly how.

### candidate

A candidate is a document that appears in at least one input ranking. Here the candidate set is the union of the rankings: a document ranked by either retriever is a candidate, and a document ranked by neither is not. Fusion can only reorder candidates; it can never recover a document that both retrievers missed.

![Two ranked ladders, one candidate set](../../docs/diagrams/textbook/23-candidate-set.svg)
**Figure 23.2.** Two ranked ladders, BM25 and dense; the union of their documents is the candidate set, and a document in neither list can never be recovered by fusion.

Notice what is missing from these definitions. There is no mention of scores, of embeddings, or of any particular model. That is deliberate. Fusion is a ranking idea, not a scoring idea. You can understand all of it with counting and a four-document example, no GPU, no API key, no account. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: **fusion reorders, it does not retrieve.** The input rankings decide which documents are candidates, and fusion only decides their order. If the right document is missing from every input ranking, no fusion formula can bring it back. Section 10 returns to what that implies for how many candidates each retriever must return.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch two rankings go through the fusion function. The lexical ranker returns `['A', 'B', 'C']` and the dense ranker returns `['C', 'A', 'D']`. The fusion constant is $c = 60$. Here is the whole run, as measured by running the reference code:

![RRF worked example: second place twice beats first place once](../../docs/diagrams/textbook/23-worked-example.svg)
**Figure 23.3.** Doc X ranked 2nd by both retrievers scores $1/(60+2) + 1/(60+2) = 0.0323$, beating doc Y ranked 1st by one at $1/(60+1) = 0.0164$; ranks start at 1 and $c = 60$.

The candidate set is the union: A, B, C, D. Four documents, each scored by adding one reciprocal per ranking it appears in. A document absent from a ranking contributes zero from that ranking — not a small number, exactly zero.

Doc A is ranked 1st by the lexical ranker and 2nd by the dense ranker. Its score is $\frac{1}{60 + 1} + \frac{1}{60 + 2} = \frac{1}{61} + \frac{1}{62} \approx 0.01639 + 0.01613 = 0.03252$.

Doc C is ranked 3rd by the lexical ranker and 1st by the dense ranker. Its score is $\frac{1}{60 + 3} + \frac{1}{60 + 1} = \frac{1}{63} + \frac{1}{61} \approx 0.01587 + 0.01639 = 0.03227$.

Doc B is ranked 2nd by the lexical ranker and absent from the dense ranking. Its score is $\frac{1}{60 + 2} = \frac{1}{62} \approx 0.01613$, plus zero from the dense side.

Doc D is ranked 3rd by the dense ranker and absent from the lexical ranking. Its score is $\frac{1}{60 + 3} = \frac{1}{63} \approx 0.01587$, plus zero from the lexical side.

| Doc | Lexical rank | Dense rank | RRF score |
|---|---|---|---:|
| A | 1 | 2 | 0.03252 |
| C | 3 | 1 | 0.03227 |
| B | 2 | — | 0.01613 |
| D | — | 3 | 0.01587 |

The fused ranking is **A, C, B, D**, and the reference code returns exactly `['A', 'C', 'B', 'D']`. Three things in this table deserve attention.

First, **A beats C by 0.00025, a margin of less than one percent**. Both documents are ranked once at the top and once lower down, and the winner is the one whose lower rank is less low: A's worst rank is 2nd, C's worst rank is 3rd. The fusion is decided by the second-best rank, not the best one. That is the signature behaviour of RRF: it rewards agreement between the rankers more than it rewards a single first place.

Second, **B and D score about half of A and C**. A document that appears in only one ranking gets one reciprocal, while a document in both gets two. The gap between one list and two lists is the largest gap in the whole table — larger than the gap between rank 1 and rank 3 within a single list. Presence in both lists is worth more than a good rank in one.

Third, notice what does not happen. **No score from either ranker is ever read.** The BM25 score of A and the cosine similarity of A are both invisible to the fusion. The function sees only positions in lists. That blindness is the whole design: it is what lets two rankers with incomparable scores be combined at all.

Now consider the headline case from the figure. A document ranked 2nd by both retrievers scores $\frac{1}{62} + \frac{1}{62} = \frac{2}{62} \approx 0.03226$. A document ranked 1st by one retriever only scores $\frac{1}{61} \approx 0.01639$. Second place twice beats first place once, by nearly a factor of two. That is the result the chapter is named after, and it is the reason hybrid systems exist: two independent witnesses agreeing are worth more than one witness shouting.

<a name="chapter-section-4"></a>

## 4. Building the fusion function

Here is the complete fusion function. It is seven lines long, and you should read every one of them, because there is nothing else hiding behind it — no weights, no learning, no magic.

```python
from collections import defaultdict
def fuse(rankings,k,c=60):
    if k<0 or c<=0: raise ValueError('policy')
    scores=defaultdict(float)
    for ids in rankings:
        for rank,i in enumerate(dict.fromkeys(ids),1): scores[i]+=1/(c+rank)
    return sorted(scores,key=lambda i:(-scores[i],i))[:k]
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`if k<0 or c<=0: raise ValueError('policy')` validates the request before anything else happens. Two conditions, both load-bearing. A negative $k$ asks for a negative number of results, which is meaningless. A non-positive $c$ breaks the reciprocal: $c = 0$ would make a rank-0 document divide by zero, and a negative $c$ could make $c + rank$ zero or negative, flipping the sign of the contribution. **Validation happens before execution, always.** Notice the boundary: $k = 0$ is legal and returns an empty list, and $c$ must be strictly positive, however small.

`scores=defaultdict(float)` creates the accumulator. Every candidate document will get one entry, starting at 0.0, and the fusion adds one reciprocal per ranking the document appears in. The dictionary is the whole state of the function: there is nothing else to remember.

`for ids in rankings:` iterates over the input rankings, one list at a time. The order of the rankings does not matter: addition is commutative, so swapping the lexical and dense lists produces exactly the same scores. That symmetry is a property worth remembering, because it means neither retriever is privileged — the fusion treats both as equal witnesses.

`for rank,i in enumerate(dict.fromkeys(ids),1): scores[i]+=1/(c+rank)` is the whole formula in one line. Read it as three steps. `dict.fromkeys(ids)` deduplicates the list, keeping the first occurrence of each id: a document that appears twice in one ranking counts once, at its first — best — rank. `enumerate(...,1)` assigns ranks starting at 1, which is the convention the formula assumes: the first document has rank 1, not rank 0. `scores[i]+=1/(c+rank)` adds the reciprocal rank to the document's running total.

A document absent from this ranking is simply never visited, so it contributes zero — exactly the rule from Section 3.

`return sorted(scores,key=lambda i:(-scores[i],i))[:k]` ranks the candidates and takes the top $k$. The sort key is a pair: minus the score, then the document id. The minus sign sorts by descending score, and the id breaks ties deterministically — two documents with equal fused scores always come out in the same order, sorted by id.

The test suite pins this down: `fuse([['a','b'],['c','b']],3)` returns `['b','a','c']`, because a and c both score $\frac{1}{61} \approx 0.01639$ and `a` sorts before `c`. Deterministic ties are not a nicety; they are what make the ranking reproducible, debuggable, and testable.

### Trying it with the worked example

Run the reference on the two rankings from Section 3 and check the output against the table you already traced by hand:

```python
fuse([['A', 'B', 'C'], ['C', 'A', 'D']], 4)
# ['A', 'C', 'B', 'D']
fuse([['a', 'b'], ['c', 'b']], 3)
# ['b', 'a', 'c']
fuse([['a', 'a', 'b'], ['b']], 2)
# ['b', 'a']
```

Trace the third call by hand before you run it. The first list deduplicates to `['a', 'b']`, so a gets $\frac{1}{61}$ and b gets $\frac{1}{62}$ from it. The second list is `['b']`, so b gets another $\frac{1}{61}$. The totals are b $= \frac{1}{62} + \frac{1}{61} \approx 0.03252$ and a $= \frac{1}{61} \approx 0.01639$, so the ranking is `['b', 'a']`.

Without the deduplication, a would have been counted twice in the first list — once at rank 1 and once at rank 2 — and scored $\frac{1}{61} + \frac{1}{62}$, which would be wrong: a document cannot be two ranks at once. The test suite in [test_lab.py](test_lab.py) checks the contract — including the empty input and the deduplication — and you can run it with `python scripts/check.py 23-hybrid`.

### What this code is not

This is not a learned ranker. Nothing here is trained, fitted, or tuned on data: $c = 60$ is a constant from a paper, not a parameter learned from your corpus, and the function has no weights to adjust. This is not a score fusion: it never sees a BM25 score or a cosine similarity, and it cannot use the size of a score gap even when that gap is informative.

And this is not a reranker: it reorders the candidates it is given, and it cannot recover a document that neither retriever returned.

That spareness is the point. When you later use a real hybrid search system, it will do many things at once: retrieve, fuse, rerank, filter. Each of those features will be easier to understand because you have already seen the seven lines underneath. Systems add convenience. They do not change the reciprocal.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A fusion function that only works when everything goes right is a demo. The interesting part of the design is the failure exits, because a pipeline meets far more awkward inputs in production than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**A negative $k$ or a non-positive $c$.** Both are rejected up front with `ValueError('policy')`, before any score is computed. The boundary is worth noting: $k = 0$ is legal and returns `[]`, because asking for zero results is a coherent request, just an empty one; but $c = 0$ is not legal, because the reciprocal $\frac{1}{0 + rank}$ would divide by the rank alone and change the meaning of the constant entirely. The test suite checks the $k$ edge; the $c$ edge is yours to add in the exercises.

**An empty list of rankings.** `fuse([], 3)` returns `[]`, because there are no candidates at all. The subtle case is a list of empty rankings: `fuse([[], []], 3)` also returns `[]`, because no ranking contributes any document. A caller that assumes every query produces at least one candidate will be surprised twice over: first when a retriever returns nothing, then when the fusion faithfully returns nothing.

**A duplicated document inside one ranking.** A retriever that returns the same document twice — at ranks 1 and 2, say — would double-count it if the fusion summed both positions. The code deduplicates with `dict.fromkeys(ids)`, keeping the first occurrence, so the document is scored once at its best rank.

The test suite pins this down: `fuse([['a','a','b'],['b']],2)` returns `['b','a']`, which is only correct if the duplicate `a` is counted once. Without the deduplication, a would score $\frac{1}{61} + \frac{1}{62} \approx 0.03252$ from the first list alone and tie with b, and the ranking would be wrong.

**A document missing from every ranking but one.** This is not an error, but it is the failure that matters most in practice. A document ranked 1st by one retriever and absent from the other scores $\frac{1}{61} \approx 0.01639$ — less than a document ranked 3rd by both, which scores $\frac{2}{63} \approx 0.03175$.

The fusion systematically prefers agreement over excellence, and that preference is a design choice, not a law. When one retriever is much better than the other for a query class, the fusion will drag its best results down toward the weaker retriever's opinion. Section 10 examines when that trade is worth making.

**The silent danger: trusting the fused order as a relevance judgment.** The fused score is a sum of reciprocals, not a probability, not a relevance grade, and not a calibrated confidence. Two documents with scores 0.03252 and 0.03227 differ by less than one percent, and that difference is an artifact of rank positions, not a measurement of quality.

A downstream system that treats the gap as meaningful — that thresholds on it, or reports it as confidence — is reading precision into a number that has none. The fix is to treat the fused ranking as an ordering only, and to measure its quality with recall and nDCG on labelled data, never with the scores themselves.

> **Common mistake.** Assigning an arbitrary score to a document missing from a list. A document absent from the dense ranking contributes zero from that ranking — not the average score, not the last rank's score, not a penalty. Any invented number smuggles an assumption about the missing retriever's opinion into the fusion, and the fusion's robustness comes precisely from refusing to invent one.

<a name="chapter-section-6"></a>

## 6. The hard question: what does the constant do?

So far the fusion constant has been a given: $c = 60$, the standard default. Now it becomes a question, and it is the central question of the chapter: what does changing $c$ actually change? The answer is the shape of the whole fusion, and it is measurable with nothing more than the reciprocal table.

Fix two rankings and vary $c$. Here is what one rank in one list is worth, for the ranks that matter most:

| Rank | $c = 10$ | $c = 60$ | $c = 600$ |
|---:|---:|---:|---:|
| 1 | 0.09091 | 0.01639 | 0.00166 |
| 2 | 0.08333 | 0.01613 | 0.00166 |
| 3 | 0.07692 | 0.01587 | 0.00166 |
| 10 | 0.05000 | 0.01429 | 0.00164 |
| 100 | 0.00909 | 0.00625 | 0.00143 |

Read the table as a story about flattening. With $c = 10$, rank 1 is worth 0.09091 and rank 10 is worth 0.05000 — the top is worth less than twice the tenth. With $c = 60$, rank 1 is worth 0.01639 and rank 10 is worth 0.01429 — the top is worth only 15% more than the tenth.

With $c = 600$, rank 1 is worth 0.00166 and rank 10 is worth 0.00164 — the two are nearly identical. A large $c$ flattens the ranking: every position is worth almost the same, and the fusion counts how many lists a document appears in rather than where it appears in them.

Now the comparison that decides the headline result. A document ranked 2nd by both retrievers against a document ranked 1st by one retriever only:

| $c$ | 2nd twice | 1st once | Winner |
|---:|---:|---:|---|
| 10 | 0.16667 | 0.09091 | 2nd twice |
| 60 | 0.03226 | 0.01639 | 2nd twice |
| 600 | 0.00332 | 0.00166 | 2nd twice |

Second place twice wins at every value of $c$ — and Section 8 proves why: $\frac{1}{c+1}$ is always less than $\frac{2}{c+2}$ for any $c > 0$. The headline result is not a property of $c = 60$. It is a property of the reciprocal itself.

But the margin changes. With $c = 10$, second-twice beats first-once by a factor of $0.16667/0.09091 \approx 1.83$. With $c = 600$, the factor is $0.00332/0.00166 \approx 2.00$. And the contest that does depend on $c$ is rank 1 once against rank 3 twice: $\frac{1}{c+1}$ versus $\frac{2}{c+3}$. At $c = 60$, rank 3 twice wins, $0.03175$ against $0.01639$.

At $c = 10$, rank 3 twice still wins, $0.15385$ against $0.09091$. The crossover is at $c = 1$: below it, a single first place beats two third places; above it, agreement wins. The default $c = 60$ sits far above that crossover, deep in agreement-wins territory.

![Hybrid search and reciprocal rank fusion](../../docs/diagrams/textbook/23-hybrid-pipeline.svg)
**Figure 23.4.** Sparse and dense retrieval run in parallel, reciprocal rank fusion merges them, and a reranker orders the final list.

![Two stars converge on a trophy above the merged list](../../docs/diagrams/textbook/23-agreement-trophy.svg)
**Figure 23.5.** The same document appears as a star in second place on both lists, while a different document is a circle in first place on one list only; both stars converge on a trophy above the merged list, and the lone circle sits below it.

There is no formula that outputs the right $c$, and anyone who sells you one is selling a default, not a derivation. The honest procedure is a sweep on validation data, and the editorial extension for this lesson states it: evaluate lexical-only, dense-only, and RRF on identical held-out data, at a fixed candidate budget and top- $k$, tuning the fusion constant on validation only.

Track unique relevant additions, duplicate candidates, query class — identifier versus synonym — latency, and downstream coverage. A reranker cannot recover documents excluded from both lists. Section 12, Q4 turns this into a concrete design.

<a name="chapter-section-7"></a>

## 7. From code to a formula

Up to now the fused score has been something you observe by running the code. It is useful to step back and write the formula as a whole, because the formula makes the design's two ingredients explicit — and explicit ingredients can be reasoned about separately.

The reciprocal rank fusion score of document $d$ is:

$$RRF(d) = \sum_{i} \frac{1}{c + rank_i(d)}$$

Here $d$ is a candidate document, $i$ ranges over the input rankings, $rank_i(d)$ is the rank of $d$ in ranking $i$ — counting from 1 — and $c$ is the fusion constant, with $c = 60$ as the standard default. The sum runs over the rankings that contain $d$; a ranking that does not contain $d$ contributes nothing to the sum, which is the same as contributing zero.

Work it out for the numbers in this chapter. For the worked example of Section 3, doc A has $rank_1 = 1$ and $rank_2 = 2$, so $RRF(A) = \frac{1}{61} + \frac{1}{62} \approx 0.01639 + 0.01613 = 0.03252$. Doc C has $rank_1 = 3$ and $rank_2 = 1$, so $RRF(C) = \frac{1}{63} + \frac{1}{61} \approx 0.01587 + 0.01639 = 0.03227$.

Doc B appears only in ranking 1 at rank 2, so $RRF(B) = \frac{1}{62} \approx 0.01613$. Doc D appears only in ranking 2 at rank 3, so $RRF(D) = \frac{1}{63} \approx 0.01587$. The fused order is A, C, B, D, matching the code exactly.

The formula has a property that is easy to miss and important to state: it is a sum over rankings, not an average. A document in three rankings can score up to three reciprocals, while a document in one ranking can score only one. Adding a third retriever raises the ceiling for every document it ranks, and it raises the scores of documents that appear in all three lists relative to documents that appear in only one.

The number of rankings is itself a parameter of the fusion, and comparing a two-ranker fusion with a three-ranker fusion is comparing two different scoring functions, not two settings of one.

The code's `dict.fromkeys(ids)` is the formula's hidden assumption made visible: each ranking contributes at most one term per document, at the document's first — best — rank. Without it, a document appearing twice in one list would contribute two reciprocals from the same ranking, and the sum would no longer be a sum over rankings. The deduplication is not a detail; it is what makes the code implement the formula.

Notice what the formula says about scale. The score of a document depends only on its ranks, never on how many documents there are in total, never on the scores behind the ranks, and never on the query. Two corpora of wildly different sizes produce the same fused score for the same rank pattern. That scale-independence is why RRF is robust — and also why it is blind: it cannot tell a rank earned against three competitors from a rank earned against three million.

<a name="chapter-section-8"></a>

## 8. The mathematics of agreement

Section 6 showed that second place twice beats first place once at every value of $c$. Now prove it, because the proof shows that the result is structural — it follows from the shape of the reciprocal, not from the choice of constant.

Compare a document ranked 2nd in two rankings with a document ranked 1st in one ranking. The first scores $\frac{2}{c + 2}$ and the second scores $\frac{1}{c + 1}$. The claim is that $\frac{2}{c + 2} > \frac{1}{c + 1}$ for every $c > 0$. Cross-multiply, which is safe because both denominators are positive: $2(c + 1) > 1(c + 2)$, which simplifies to $2c + 2 > c + 2$, which simplifies to $c > 0$.

The inequality holds exactly when $c > 0$, which is precisely the condition the code enforces by rejecting $c \le 0$. The validation and the theorem agree: the constant must be positive, and whenever it is, agreement beats a lone first place.

> **Key idea.** Agreement is structural. For any positive fusion constant, a document ranked 2nd by two retrievers always outscores a document ranked 1st by one. The constant sets the margin, never the winner.

Now the general case. Compare a document ranked $r$th in two rankings with a document ranked 1st in one ranking. The first scores $\frac{2}{c + r}$ and the second scores $\frac{1}{c + 1}$. The two-rank document wins exactly when $\frac{2}{c + r} > \frac{1}{c + 1}$, which cross-multiplies to $2(c + 1) > c + r$, which simplifies to $c + 2 > r$, or $r < c + 2$.

With $c = 60$, any rank $r < 62$ appearing twice beats a single first place. A document ranked 10th by both retrievers scores $\frac{2}{70} \approx 0.02857$, against $\frac{1}{61} \approx 0.01639$ for a lone first place — and the code confirms it: a document at rank 10 in two lists beats a document at rank 1 in one.

A document ranked 61st by both scores $\frac{2}{121} \approx 0.01653$, still just above $0.01639$. A document ranked 62nd by both scores $\frac{2}{122} \approx 0.01639$ — a tie, to four decimal places. Rank 63 twice loses.

That threshold, $r < c + 2$, is the whole meaning of the constant. It says how deep into the rankings agreement still counts: with $c = 60$, agreement down to rank 61 still beats a single first place. With $c = 10$, the threshold is $r < 12$: only agreement in the top 11 beats a lone first.

With $c = 600$, it is $r < 602$. A large $c$ is a vote for breadth — for counting appearances across lists — and a small $c$ is a vote for depth — for rewarding the very top ranks.

![Scoreboard: 2/70 beats 1/61, threshold r < c + 2 = 62](../../docs/diagrams/textbook/23-threshold.svg)
**Figure 23.6.** A document ranked 10th by both retrievers scores 2/70 and beats a document ranked 1st by one retriever scoring 1/61; the ruler marks the threshold r < c + 2 = 62, where agreement stops winning.

Now the assumptions, because they matter as much as the formula. The derivation assumed the rankings are independent witnesses — that agreement between them is evidence, rather than two retrievers making the same mistake. Real rankers violate this: a lexical ranker and a dense ranker trained on the same corpus can share the same blind spots, and their agreement can be correlated error rather than independent confirmation.

RRF has no way to know. So the inequality is not a prediction that agreement is always right. Treat anyone who quotes it as one with suspicion. It is a teaching model, and its value is what it motivates: measure per-query wins and losses on labelled data, split by query class, and check whether the fused ranking actually beats each ranker alone before deploying it.

<a name="chapter-section-9"></a>

## 9. The cost of running two retrievers

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what hybrid search costs to run, and why the fusion is the cheapest part of it.

Look again at the pipeline. A hybrid query runs two retrievals, each over its own index, then fuses their rankings, then optionally reranks the top $k$. The fusion itself is trivial: it visits each candidate once per ranking it appears in, so its cost is proportional to the total number of candidates, which is at most the sum of the ranking lengths.

For two rankings of 100 documents each, that is at most 200 additions. The retrieval passes dominate the cost by orders of magnitude: a BM25 lookup over an inverted index, a dense lookup over a vector index, each with its own latency, its own memory, and its own failure modes.

The candidate budget is where the cost is decided. Each retriever returns its top $n$ documents, and the fusion sees only those. If $n$ is 10, the fusion sees at most 20 candidates, and a document ranked 11th by both retrievers is invisible — it cannot be fused, reranked, or returned, however relevant it is.

If $n$ is 1,000, the fusion sees up to 2,000 candidates, and the reranker — which reads every candidate fully — pays for all of them. The budget trades recall against latency, and the trade is made before the fusion runs: fusion can only reorder what retrieval returned.

There is a subtler cost in the same design. Two indexes must be built, stored, and kept consistent: the inverted index for BM25 and the vector index for dense retrieval. Every new document must be tokenized for one and embedded for the other; every deleted document must be removed from both; every version change must invalidate both.

The operational cost of hybrid search is roughly twice the cost of either ranker alone, plus the fusion, plus the reranker if one is used. The deep dive for this lesson works through the consistency experiment in detail.

Finally, the latency is the latency of the slower retriever, not the average: the fusion cannot run until both rankings arrive. A dense lookup that takes 200 milliseconds and a BM25 lookup that takes 5 milliseconds produce a hybrid query that takes at least 200 milliseconds, plus fusion. Running the two in parallel hides the faster one's latency but never the slower one's. At scale, the difference between a hybrid query and a single-ranker query is the difference between two services' latencies, and the slower one sets the budget.

<a name="chapter-section-10"></a>

## 10. RRF, score fusion, and reranking

Three ways to combine retrievers, and the choice between them is the first architectural decision in any hybrid system. Each one is right for some deployments and wrong for others, and the failure mode of each is the reason the next one exists.

**Reciprocal rank fusion** combines ranks and ignores scores. It is robust to score scaling — a BM25 score of 12.4 and a cosine similarity of 0.83 are never compared — and it needs no tuning beyond the constant $c$. Its weakness is the one from Section 5: it ignores score magnitude, so a document that wins its ranking by a landslide is treated the same as one that wins by a hair.

It is the right choice when the rankers' scores are incomparable and no labelled data exists to calibrate them — and the wrong choice when the score gaps carry information you need.

**Score fusion** normalizes the scores onto a common scale — min-max scaling, z-scores, or a learned mapping — and adds them. It uses the magnitude information that RRF throws away: a landslide win counts for more than a narrow one. Its weakness is the calibration: the normalization must be fitted on data, it must be refitted when a ranker changes, and a bad normalization is worse than no fusion at all, because it lets one ranker's scale dominate the sum.

Score fusion is the right choice when labelled data exists to fit the normalization and the score gaps are informative — and the wrong choice when they do not.

**Reranking** takes the fused candidates and scores each one with a heavier model — a cross-encoder that reads the query and the document together. It is the most accurate of the three, because it sees the query and the document jointly rather than through separate scores or ranks. Its weakness is cost: it reads every candidate fully, so it can only rerank the top $k$, and it can never recover a document that the fusion excluded.

Reranking is the right choice when the candidate list already contains the right documents in the wrong order — and the wrong choice when the candidates themselves are wrong.

> **Key idea.** Start with the simplest verifiable fusion. Add score fusion only when the score gaps are demonstrably informative. Add a reranker only when the fused list contains the right documents in the wrong order. Each step up costs calibration data, latency, and failure surfaces, and none of them can recover a document that retrieval missed.

The common failure is the reverse: reaching for a learned reranker to solve a problem that RRF handles cleanly. Each additional layer adds cost, latency, and failure surfaces. A support search whose two rankers already agree on the top results does not need a cross-encoder to tell it so. If you find yourself training a reranker before measuring whether RRF beats either ranker alone, stop and measure first.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "Fusion compares the rankers' scores."** No. RRF never sees a score. It combines ranks only, because BM25 scores and cosine similarities live on different scales and cannot be compared honestly. Any fusion that adds raw scores from two rankers is adding metres to kilograms.

> **Misunderstanding 2 — "A document missing from one list should get that list's average score."** No. A missing document contributes exactly zero from that list. Inventing a score smuggles an assumption about the missing retriever's opinion into the fusion, and the fusion's robustness comes precisely from refusing to invent one.

> **Misunderstanding 3 — "A bigger $c$ means the top ranks matter more."** No. A bigger $c$ flattens the differences between ranks: with $c = 600$, rank 1 is worth 0.00166 and rank 10 is worth 0.00164, nearly identical. A smaller $c$ sharpens the top ranks; a larger $c$ counts appearances across lists instead.

> **Misunderstanding 4 — "Fusion can fix a retriever that missed the document."** No. Fusion reorders candidates; it cannot create them. A document ranked by neither retriever is not a candidate, and no fusion formula can bring it back. Candidate recall is decided by the retrievers and their budgets, before fusion runs.

> **Misunderstanding 5 — "The fused score measures relevance."** No. The fused score is a sum of reciprocals, not a probability, not a relevance grade, and not a calibrated confidence. Two documents scoring 0.03252 and 0.03227 differ by less than one percent, and that difference is an artifact of rank positions. Treat the fused ranking as an ordering only, and measure it with recall and nDCG.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing a fusion by hand before trusting the code.

### Q1 · Beginner: compare A and C

**Question.** The lexical ranking is A, B, C and the dense ranking is C, A, D. With $c = 60$, compare A and C.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** A is ranked 1st by the lexical ranker and 2nd by the dense ranker, so $RRF(A) = \frac{1}{61} + \frac{1}{62} \approx 0.01639 + 0.01613 = 0.03252$. C is ranked 3rd by the lexical ranker and 1st by the dense ranker, so $RRF(C) = \frac{1}{63} + \frac{1}{61} \approx 0.01587 + 0.01639 = 0.03227$. A wins by $0.03252 - 0.03227 = 0.00025$.

**Answer.** A $\approx 0.03252$, C $\approx 0.03227$; A wins.

**What this teaches.** Fusion is decided by the second-best rank, not the best one. Both documents have a first place; the winner is the one whose other rank is less low. A missing list contributes zero; do not assign it an arbitrary score. Deterministic ties use stable ids.

</details>

### Q2 · Calculation: second twice versus first once

**Question.** A document ranked 2nd by both retrievers scores $\frac{1}{62} + \frac{1}{62}$. A document ranked 1st by one retriever only scores $\frac{1}{61}$. Which wins, and does the answer depend on $c$?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** At $c = 60$, second-twice scores $\frac{2}{62} \approx 0.03226$ and first-once scores $\frac{1}{61} \approx 0.01639$, so second-twice wins by nearly a factor of two. In general, $\frac{2}{c+2} > \frac{1}{c+1}$ cross-multiplies to $2c + 2 > c + 2$, which is $c > 0$ — true for every legal $c$.

The winner never depends on $c$; only the margin does. More generally, a document ranked $r$th twice beats a lone first place exactly when $r < c + 2$, so with $c = 60$ any rank below 62 appearing twice wins.

**Answer.** Second place twice wins, $\approx 0.03226$ against $\approx 0.01639$, at every positive $c$.

**What this teaches.** Agreement is structural, not tuned. The constant sets how deep agreement still counts, never whether agreement beats a lone first place. If you need a single first place to win, you need a different fusion, not a different constant.

</details>

### Q3 · Coding: implement and test the failure exits

**Question.** Write tests for the deduplication, the deterministic tie-break, and the empty input, and implement `fuse` so they pass.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing deduplication is a list that repeats a document: `fuse([['a','a','b'],['b']],2)` must return `['b','a']`, which is only correct if the duplicate `a` is counted once at rank 1. Without deduplication, a would score $\frac{1}{61} + \frac{1}{62} \approx 0.03252$ from the first list alone and tie with b. For the tie-break, `fuse([['a','b'],['c','b']],3)` must return `['b','a','c']`: b scores $\frac{1}{62} + \frac{1}{62} \approx 0.03226$, while a and c both score $\frac{1}{61} \approx 0.01639$, and `a` sorts before `c`. For the empty input, `fuse([],3)` must return `[]`.

```python
assert fuse([['a', 'b'], ['c', 'b']], 3) == ['b', 'a', 'c']
assert fuse([['a', 'a', 'b'], ['b']], 2) == ['b', 'a']
assert fuse([], 3) == []
with self.assertRaises(ValueError):
    fuse([['a']], 1, c=0)
```

Trace the last assertion by hand. The constant $c = 0$ is rejected before any scoring, because a non-positive constant breaks the reciprocal. The error is `ValueError('policy')`, raised by the same guard that rejects a negative $k$.

**What this teaches.** Boundary tests are the contract. The deduplication test is the one that catches a fusion that sums every position instead of every ranking, and the tie-break test is the one that catches a sort key without a deterministic second element. Both are one-line tests, and both protect a real production failure.

</details>

### Q4 · Intermediate: design the fusion experiment

**Question.** How would you decide whether RRF helps, and how would you choose $c$?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Start from the editorial extension: evaluate lexical-only, dense-only, and RRF on identical held-out data, at a fixed candidate budget and top- $k$, so the comparison measures the fusion rather than the budgets. Tune the fusion constant on validation only — for example $c$ over 10, 60, and 600 — and freeze it before looking at the test set.

Track unique relevant additions, meaning relevant documents the fusion returns that neither ranker returned alone; duplicate candidates, meaning the same document surfaced by both lists; query class, identifier versus synonym, because the two rankers win on different classes; latency; and downstream coverage, meaning whether the final answer improves, not just the ranking.

Report recall@20 and nDCG@10 per query class, not just overall: a fusion that wins overall by helping synonyms while hurting identifiers is a fusion that needs per-class handling, not a victory lap. If the sweep finds that RRF never beats the better single ranker on any class, say so: the honest result is that fusion does not help this corpus, and the simpler system is the right one. A reranker cannot recover documents excluded from both lists, so report candidate recall separately from final ordering.

**What this teaches.** Fusion is an experiment, not a default. The measurements that matter — per-class recall, unique additions, candidate recall, latency — are all computable from two rankings and a labelled corpus, with no model in the loop, and the validation-test split is what keeps the measurement honest.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that a hybrid system improves on either ranker alone, and where would you stop?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a corpus that covers identifier queries, natural-language queries, paraphrases, and queries where the two rankers disagree — the disagreement slice is where fusion earns its keep. For each query, record the relevance judgments and the query class. Run lexical-only, dense-only, and RRF against the same corpus, the same candidate budget, and the same top- $k$. Report recall and nDCG overall and per query class, per-query wins and losses against each single ranker, candidate recall, and query latency.

The per-query win-loss table is the point of the experiment. A fusion that wins on average but loses on every identifier query is a fusion that hurts the users who type exact codes, and the average hides it. Prefer the single ranker when it dominates every class. Prefer RRF when the two rankers win on different classes and the fusion wins on both.

Add a reranker only when the fused candidate list already contains the right documents in the wrong order. Stop adding layers when the next layer's measured gain is smaller than its latency and maintenance cost.

**Limits.** A frozen corpus establishes mechanism behaviour, not live-user quality. A fusion that wins on nDCG can still lose on downstream answer quality if its top documents are harder for the generator to use, and a sweep on one corpus may not transfer to another — especially the constant $c$, which interacts with the ranking depths. Production requires two consistent indexes, query-log monitoring, and online evaluation against user-visible outcomes — none of which a frozen corpus can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Hybrid search runs two retrievers and merges their rankings, because lexical precision and dense semantic recall fail on different queries and each is the other's complement. Reciprocal rank fusion merges ranks instead of scores, $RRF(d) = \sum_i \frac{1}{c + rank_i(d)}$, with ranks starting at 1 and $c = 60$ as the standard default, because the two rankers' scores live on different scales and cannot be compared honestly.

A document ranked 2nd by both retrievers scores $\frac{2}{62} \approx 0.03226$ and beats a document ranked 1st by one at $\frac{1}{61} \approx 0.01639$, and the proof shows this holds for every positive $c$ — the constant sets the margin, never the winner. A document ranked $r$th twice beats a lone first place exactly when $r < c + 2$, so with $c = 60$ agreement down to rank 61 still wins.

A document missing from a ranking contributes exactly zero from it, duplicates inside one ranking count once at their best rank, and ties break deterministically by id. And fusion only reorders candidates: it cannot recover a document that both retrievers missed, its scores are not relevance grades, and its quality must be measured per query class with recall and nDCG, never read off the fused numbers themselves.

**Self-check.** Can you hand-compute the fused ranking of `['A', 'B', 'C']` and `['C', 'A', 'D']` without running the code? Can you prove that second-twice always beats first-once, and derive the threshold $r < c + 2$? Can you write a new deduplication test, add it to the tests, and show it failing on an implementation that sums every position?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 23-hybrid --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into score calibration and the candidate-recall experiment. Lesson 24 turns the fused list into a measured result — the point where ranking meets evaluation.
