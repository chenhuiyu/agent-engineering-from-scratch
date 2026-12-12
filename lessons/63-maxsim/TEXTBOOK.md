# MaxSim: keep every token's best match

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** L3 · **Suggested time:** 90–180 minutes with the exercises · **Prerequisites:** Lesson 09, especially retrieval

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have computed a MaxSim score by hand and in code, and you will know exactly where the maximum and the sum each do their work. Second pass: Sections 5–9, then read the [deep dive](DEEP_DIVE.md) and change one variable at a time.

The mathematics in Sections 6 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the two operations will feel earned rather than arbitrary.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs two clues](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the score](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why max, then sum?](#chapter-section-6)
- [7. From code to geometry](#chapter-section-7)
- [8. The mathematics of the score](#chapter-section-8)
- [9. The cost of keeping every token](#chapter-section-9)
- [10. MaxSim, pooling, and the single dot product](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs two clues

A query asks about battery and water resistance. What happens when MaxSim scores each clue against its best document token?

![Three-panel example: Query token 1 — Battery: best match 0.9 — Take the max over document tokens / Query token 2 — Water resistance: best 0.2 — This clue finds its own best evidence / Sum the scores — 0.9 + 0.2 = 1.1 — Two matches of 0.7 each score 1.4](../../docs/diagrams/textbook/63-mobile-example.svg)
**Figure 63.1.** Two matches of 0.7 each score 1.4.

Imagine you build a help chatbot for a small company. A customer asks: "How do I reset the office router, and what is the default password after the reset?" That question contains two clues. One lives in a paragraph about the reset button. The other lives in a paragraph about default passwords, three pages later in the same manual. A good retriever must find a document that contains both clues, in different places.

Now imagine the standard approach. Each document is compressed into a single vector — one arrow summarizing the whole document — and the query is compressed into a single vector too. The two arrows are compared with one dot product. What happens to the two clues? The reset clue and the password clue are averaged together into one direction, and the document's three pages of unrelated material are averaged in as well.

The average of "reset button" and "default password" and "office holiday schedule" points somewhere in between all three, which is to say it points nowhere in particular. The document might still score well, but the score can no longer tell you whether both clues are present. One strong clue can compensate for a missing one, because the average hides which parts matched.

Late interaction refuses that compression. It keeps every token's vector — one arrow per word, roughly — for the query and for the document, and it compares them token by token. Each query token finds its own best-matching document token, and the score adds up those best matches. If the reset clue is present, some query token finds it.

If the password clue is present, a different query token finds it. If either clue is missing, its query token finds nothing good, and the score shows it. The mechanism is called MaxSim, short for maximum similarity, and this chapter is about exactly what it computes, what it costs, and where it breaks.

> **Key idea.** Pooling averages the clues away; MaxSim keeps them separate. Each query token takes its best match, and the score is the sum of those best matches. If you remember one sentence from this chapter, remember that one.

The idea is small — a maximum, then a sum — and the consequences are not. Keeping every token costs storage and scoring time, the sum makes the score grow with query length, and the maximum lets several query tokens reuse the same document token. Each of those consequences is a section of this chapter, and each one has a number attached to it.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the maximum and the sum will look interchangeable, which they are not.

### token vector

A token vector is a list of numbers representing one token — roughly one word or word piece — of a query or a document. Here a token vector is written $\mathbf{q}_i$ for the $i$-th query token and $\mathbf{d}_j$ for the $j$-th document token. The dimension $d$ is the length of the list: every token vector in one computation has the same dimension.

### dot product

The dot product of two token vectors is the sum of their elementwise products. In symbols, $\mathbf{q}_i \cdot \mathbf{d}_j = \sum_{t=1}^{d} q_{it} d_{jt}$, where $d$ is the dimension, $q_{it}$ is the $t$-th number of the $i$-th query vector, and $d_{jt}$ is the $t$-th number of the $j$-th document vector. Here the dot product is the similarity between two tokens: large and positive when they point the same way, near zero when they are unrelated, negative when they point in opposite directions.

### similarity matrix

The similarity matrix is the table of all dot products between query tokens and document tokens. Its rows are query tokens, its columns are document tokens, and the entry in row $i$ and column $j$ is $\mathbf{q}_i \cdot \mathbf{d}_j$. Here the matrix has $m$ rows and $n$ columns, where $m$ is the number of query tokens and $n$ is the number of document tokens.

### MaxSim

MaxSim is the score obtained by taking, for each query token, the largest dot product in its row of the similarity matrix, and then adding those maxima together. In symbols, $\text{MaxSim}(Q, D) = \sum_{i=1}^{m} \max_{j} (\mathbf{q}_i \cdot \mathbf{d}_j)$, where $Q$ is the set of $m$ query token vectors, $D$ is the set of $n$ document token vectors, $i$ ranges over query tokens, and $j$ ranges over document tokens. Here the $\max_j$ picks the best document token for each query token, and the $\sum_{i=1}^{m}$ adds the $m$ best matches.

### late interaction

Late interaction is the design that keeps token vectors separate until scoring time, and only then lets query tokens and document tokens interact. Here "late" means the interaction happens at scoring time, not at encoding time. The opposite design is pooling, which compresses each side into one vector before any comparison happens. MaxSim is one scoring rule for late interaction; pooling uses a single dot product instead.

![Two towers of token vectors kept apart, arrows crossing only at scoring time, next to a pooling funnel crushing each side into one vector first](../../docs/diagrams/textbook/63-two-towers.svg)
**Figure 63.2.** Two towers of token vectors kept apart, arrows crossing only at scoring time, next to a pooling funnel crushing each side into one vector first.

Notice what is missing from these definitions. There is no mention of how the token vectors are produced — no encoder, no training, no particular model. That is deliberate. MaxSim is a scoring kernel: it takes vectors as given and returns a number. Where the vectors come from is a separate chapter, and the kernel's properties do not depend on the answer.

One more distinction, because it prevents a common confusion later: **the maximum is over document tokens, and the sum is over query tokens**. The two operations are not symmetric. Swapping them — taking the best query token for each document token and summing over document tokens — would score how well the document is covered by the query, which is a different question, and one this chapter's lab does not ask.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us compute a MaxSim score by hand, slowly, because every later section refers back to these numbers. Fix the vectors first. The query has two tokens, and the document has three:

- Query tokens: $\mathbf{q}_1 = [1, 0]$ and $\mathbf{q}_2 = [0, 1]$. Here $m = 2$, the number of query tokens, and $d = 2$, the dimension.
- Document tokens: $\mathbf{d}_1 = [1, 0]$, $\mathbf{d}_2 = [0, 1]$, and $\mathbf{d}_3 = [-1, 0]$. Here $n = 3$, the number of document tokens.

**Step 1 — build the similarity matrix.** Each entry is a dot product. Compute all six, one at a time:

- $\mathbf{q}_1 \cdot \mathbf{d}_1 = 1 \times 1 + 0 \times 0 = 1$.
- $\mathbf{q}_1 \cdot \mathbf{d}_2 = 1 \times 0 + 0 \times 1 = 0$.
- $\mathbf{q}_1 \cdot \mathbf{d}_3 = 1 \times (-1) + 0 \times 0 = -1$.
- $\mathbf{q}_2 \cdot \mathbf{d}_1 = 0 \times 1 + 1 \times 0 = 0$.
- $\mathbf{q}_2 \cdot \mathbf{d}_2 = 0 \times 0 + 1 \times 1 = 1$.
- $\mathbf{q}_2 \cdot \mathbf{d}_3 = 0 \times (-1) + 1 \times 0 = 0$.

The matrix, with rows for query tokens and columns for document tokens, is:

|  | $\mathbf{d}_1$ | $\mathbf{d}_2$ | $\mathbf{d}_3$ |
|---|---|---|---|
| $\mathbf{q}_1$ | $1$ | $0$ | $-1$ |
| $\mathbf{q}_2$ | $0$ | $1$ | $0$ |

**Step 2 — take the maximum of each row.** For $\mathbf{q}_1$, the row is $[1, 0, -1]$, and its maximum is $1$, achieved at $\mathbf{d}_1$. For $\mathbf{q}_2$, the row is $[0, 1, 0]$, and its maximum is $1$, achieved at $\mathbf{d}_2$. Notice that each query token found a different document token: the two clues matched two different places in the document. That is the behavior the mechanism is built for.

**Step 3 — sum the maxima.** The score is $1 + 1 = 2$. In symbols, $\text{MaxSim}(Q, D) = \sum_{i=1}^{2} \max_j (\mathbf{q}_i \cdot \mathbf{d}_j) = 1 + 1 = 2$. The perfect score for two unit query tokens is $2$: each token matched perfectly, and the sum counts both matches.

Now change the document and watch the score change. Remove $\mathbf{d}_2$, so the document is only $[[1, 0]]$. The rows become $[1]$ and $[0]$. The maxima are $1$ and $0$, and the score is $1 + 0 = 1$. The second clue has no match, and the score drops by exactly $1$ — the full value of one perfect match. That is the sense in which MaxSim "preserves" the two clues: a missing clue costs exactly one token's worth of score, neither more nor less.

Now a second worked example, with decimal similarities instead of clean integers. The similarity matrix is:

|  | $\mathbf{d}_1$ | $\mathbf{d}_2$ |
|---|---|---|
| $\mathbf{q}_1$ | $0.9$ | $0.2$ |
| $\mathbf{q}_2$ | $0.3$ | $0.8$ |

The row maxima are $0.9$ and $0.8$, and the score is $0.9 + 0.8 = 1.7$. Remove the second document token, so the matrix has one column: the rows are $[0.9]$ and $[0.3]$, the maxima are $0.9$ and $0.3$, and the score is $0.9 + 0.3 = 1.2$. The removal cost $0.5$ of score — the difference between the second token's best match ($0.8$) and its fallback ($0.3$). The arithmetic is the same as before; only the numbers are messier, which is how real similarities look.

Three things in these examples deserve attention.

First, **the score is a sum, so it grows with the number of query tokens**. Two perfectly matched tokens score $2$; three would score $3$. A longer query earns a larger score for the same quality of matching, which means MaxSim scores are not comparable across queries of different lengths unless they are normalized. Section 8 makes this precise.

Second, **the maximum is forgiving about where the match lives**. It does not matter whether the matching document token is first or last in the document; the maximum finds it either way. Position does not enter the score at all. That is a strength when the clues are scattered, and a weakness when position matters — Section 5 returns to it.

Third, **the negative entry never mattered**. The $-1$ in the first row lost the maximum to $1$, and the score is the same as if $\mathbf{d}_3$ had not existed. But a negative maximum matters: if every document token opposed a query token, the row maximum would be negative, and the score would fall. The lab's test checks exactly that case, and Section 4 walks through it.

<a name="chapter-section-4"></a>

## 4. Building the score

Here is the complete teaching implementation. It is short, and you should read every line of it, because there is nothing else hiding behind it — no index, no encoder, no hidden state.

```python
def maxsim(query,doc):
    import math
    if not query or not doc or not query[0]:
        raise ValueError("empty vectors")
    dim=len(query[0])
    if any(len(v)!=dim or not all(math.isfinite(x) for x in v) for v in [*query,*doc]):
        raise ValueError("invalid dimensions")
    return sum(max(sum(a*b for a,b in zip(q,d)) for d in doc) for q in query)
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause checks the inputs before any arithmetic happens. `if not query or not doc or not query[0]` rejects empty inputs: here `not query` means the query has no tokens at all, `not doc` means the document has none, and `not query[0]` means the first query token is an empty list, so the dimension would be undefined.

Anything failing these checks raises `ValueError("empty vectors")` before a number is ever returned. Note what is not checked here: an empty document token, `doc[0] == []`, is caught by the dimension check on the next line, because its length differs from `dim`.

The next line fixes the dimension. `dim=len(query[0])` takes the length of the first query token as the expected dimension: here `dim` is $d$, the dimension of every token vector in the computation. Every other vector is measured against this one.

The next check enforces that measurement. `if any(len(v)!=dim or not all(math.isfinite(x) for x in v) for v in [*query,*doc])` walks every token vector on both sides: here `len(v)!=dim` rejects any vector of the wrong length, and `not all(math.isfinite(x) for x in v)` rejects any vector containing an infinity or a `NaN`, because a single non-finite number would silently poison every dot product it touches.

Anything failing raises `ValueError("invalid dimensions")`. The check is deliberately strict: a mismatched dimension is a caller error, not a rounding issue, and failing loudly at the kernel is better than returning a score nobody can reproduce.

The last line is the whole computation, inside out. `sum(a*b for a,b in zip(q,d))` is the dot product $\mathbf{q} \cdot \mathbf{d}$: here `zip(q,d)` pairs the numbers of the two vectors position by position, `a*b` multiplies each pair, and `sum` adds the $d$ products. `max(... for d in doc)` takes the largest dot product over the document tokens: here the maximum is over $j$, the document-token index, for one fixed query token. `sum(... for q in query)` adds those maxima over the query tokens: here the sum is over $i$, the query-token index.

Read from the outside in, the line is exactly the definition from Section 2: $\sum_{i=1}^{m} \max_{j} (\mathbf{q}_i \cdot \mathbf{d}_j)$.

### Trying it with the worked examples

Run the Section 3 examples through the function and check that the answers match your hand computation:

```python
assert maxsim([[1,0],[0,1]],[[1,0],[0,1],[-1,0]]) == 2
assert maxsim([[1]], [[-1],[-2]]) == -1
assert maxsim([[1,0],[0,1]],[[1,0]]) == 1
```

The first assertion is the worked example from Section 3: two perfect matches, score $2$. The second is the negative case: the only query token's dot products are $-1$ and $-2$, the maximum is $-1$, and the score is $-1$. A maximum can be negative, and when it is, the score says so honestly instead of flooring at zero.

The third is the missing-clue case: with only $\mathbf{d}_1$ present, the second query token's best match is $0$, and the score is $1 + 0 = 1$. These assertions are the contract, written as checks. Run them with `python scripts/check.py 63-maxsim --exercise`.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A kernel that only works when the inputs are clean is a demo. The interesting part of the design is the failure modes, because a real retriever meets far more confusing inputs than clean ones. There are five failure modes in this chapter, and one silent danger outside the code.

**Empty inputs.** An empty query, an empty document, or an empty first query token all raise `ValueError("empty vectors")`. Here an empty query has no maxima to sum, so the score would be a sum over nothing — which Python would happily evaluate as $0$, a plausible-looking number for a meaningless input. Refusing loudly is a design decision: a score of $0$ for an empty query would be indistinguishable from a query whose tokens all matched nothing, and the two situations demand different responses.

**Dimension mismatch.** A document token of the wrong length raises `ValueError("invalid dimensions")`. Here the dot product `zip(q,d)` would silently truncate to the shorter vector if the check were absent, computing a dot product over fewer dimensions and returning a number that looks normal. That is the worst kind of bug: a wrong answer in the shape of a right one. The test in [test_lab.py](test_lab.py) checks exactly this: `maxsim([[1,0]],[[1]])` must raise `ValueError`, because the document token has dimension $1$ while the query token has dimension $2$.

**Non-finite values.** An infinity or a `NaN` in any token vector raises `ValueError("invalid dimensions")`. Here a single `NaN` would make its dot products `NaN`, the maximum over a row containing `NaN` would be `NaN` in some orderings and a number in others, and the sum would be unpredictable. The guard clause exists so that a broken encoder fails loudly at the kernel, instead of quietly producing a score that changes with the order of the document tokens.

**Padding tokens.** Real queries are batched to a fixed length by appending padding tokens — vectors that carry no meaning. If a padding token is left in the query, it contributes its own row maximum to the sum, inflating the score by the best match of a token that means nothing.

If a padding token is left in the document, it can only raise row maxima, never lower them. Padding must be masked out before scoring: the query sum must run over real tokens only, and the document maximum must run over real tokens only. The lab does not implement masking — its inputs are already clean lists — but any production use that forgets it will report scores that grow with the padding length.

**Position blindness and reuse.** The maximum does not care where in the document the match lives, and it lets several query tokens reuse the same document token. Both properties are failures in disguise. A document that mentions one clue five times can satisfy five query tokens with the same token, if those tokens are similar enough — the worked example in Section 7 shows two query tokens scoring $1.9$ from a single document token.

And a document whose matching tokens appear in an order that contradicts the query — the cause before the effect, the answer before the question — scores exactly the same as one in the right order. MaxSim measures which tokens match, not whether they match in a coherent arrangement. That is a real limitation, and Section 10 says which designs address it.

> **Common mistake.** Comparing MaxSim scores across queries of different lengths. A three-token query that matches perfectly scores $3$; a two-token query that matches perfectly scores $2$. The three-token query is not better matched — it is longer. Compare scores only within one query, across documents, or divide by the query length first. Section 8 derives the normalized version.

**The silent danger: the vectors are the score.** Nothing in this chapter's code checks whether the token vectors mean anything. If the encoder is broken — if it maps every token to the same vector, or to noise — then MaxSim will faithfully report high scores for meaningless matches, and the maximum will hide the problem by always finding something.

A kernel measures agreement between vectors. It does not measure whether the vectors are any good. That is why Section 12 asks you to test the kernel against a pooled baseline on the same vectors: the comparison is where a broken encoder shows up.

<a name="chapter-section-6"></a>

## 6. The hard question: why max, then sum?

So far we have used the formula. Now let us derive the behavior from it, because the derivation is where the two operations stop looking interchangeable. There are four plausible ways to combine a similarity matrix into one number, and MaxSim is only one of them. Compare them on the same matrix, and the choice becomes visible.

Take the matrix from Section 3:

|  | $\mathbf{d}_1$ | $\mathbf{d}_2$ | $\mathbf{d}_3$ |
|---|---|---|---|
| $\mathbf{q}_1$ | $1$ | $0$ | $-1$ |
| $\mathbf{q}_2$ | $0$ | $1$ | $0$ |

**MaxSim: max over document tokens, then sum over query tokens.** Row maxima $1$ and $1$, sum $2$. Each query token contributes its best match, and every query token counts. A missing clue costs exactly one token's worth of score.

**Mean pooling, then one dot product.** Average the query tokens into one vector, average the document tokens into one vector, and take their dot product. The query mean is $[0.5, 0.5]$. The document mean is $[0, \frac{1}{3}]$. Their dot product is $0.5 \times 0 + 0.5 \times \frac{1}{3} = \frac{1}{6} \approx 0.1667$.

The two perfect matches have been diluted by the irrelevant token $\mathbf{d}_3$ and by the averaging itself: the score no longer says whether both clues are present, because the average of "both present" and "one present" can look the same. Section 7 builds the case where pooling cannot tell them apart at all.

**Sum of all pairs.** Add every entry of the matrix: $1 + 0 + (-1) + 0 + 1 + 0 = 1$. Now a document is rewarded for every token that matches anything, and punished for every token that matches nothing — including tokens that are irrelevant to the query.

A long document with many mediocre tokens can outscore a short document with two perfect matches, because the sum counts matches the query never asked for. The maximum avoids this by letting each query token pick one match and ignore the rest.

**Min over document tokens, then sum.** Row minima $-1$ and $0$, sum $-1$. Now each query token is scored by its worst document token, so a single irrelevant document token can veto an otherwise perfect match. That is the opposite failure: the score measures the worst thing in the document, not the best evidence for the query.

The pattern across the four is one sentence: the maximum asks "is there a good match for this clue?", the sum asks "how many clues have one?", and the other combinations ask different questions. MaxSim's question is the right one when the query is a list of things to find and the document is a place to find them. It is the wrong question when the query is a single idea to compare, which is when pooling is the better tool — Section 10 makes that choice explicit.

> **Key idea.** The maximum is existential: it asks whether a match exists. The sum is additive: it counts how many clues found one. Together they score a checklist, not a direction. If you remember one paragraph from this chapter, remember that one.

![Two query tokens as magnifying glasses pointing to their best-matching document tokens, with a third token crossed out](../../docs/diagrams/textbook/63-maxsim-hunt.svg)
**Figure 63.3.** Each query token finds its own best-matching document token; the third document token is ignored by both. The maximum asks whether a match exists; the sum counts how many clues found one.

<a name="chapter-section-7"></a>

## 7. From code to geometry

The formula from Section 2 is a shape, and the shape is worth seeing. The cleanest view comes from unit vectors — vectors whose length is $1$ — because for unit vectors the dot product is the cosine of the angle between them, and the score has hard bounds.

Start with the bound. If every token vector is a unit vector, then every dot product $\mathbf{q}_i \cdot \mathbf{d}_j$ is a cosine, so it lies between $-1$ and $1$. Each row maximum therefore lies between $-1$ and $1$, and the sum of $m$ row maxima lies between $-m$ and $m$.

In symbols, $-m \leq \text{MaxSim}(Q, D) \leq m$, where $m$ is the number of query tokens. A score of $m$ means every query token matched some document token perfectly, at angle $0$. A score of $-m$ means every query token's best match still pointed the opposite way. The bound is tight: Section 3 achieves $2$ with $m = 2$, and the negative test achieves $-1$ with $m = 1$.

Now the comparison that motivates the whole chapter. Take the query tokens $\mathbf{q}_1 = [1, 0]$ and $\mathbf{q}_2 = [0, 1]$, and two documents:

- Document A: tokens $[1, 0]$ and $[0, 1]$. Both clues are present, in different tokens.
- Document B: tokens $[0.7071, 0.7071]$ and $[0.7071, 0.7071]$. One direction, repeated twice, halfway between the two clues.

MaxSim on document A is $1 + 1 = 2$. MaxSim on document B: each query token's dot products are both $0.7071$, so each row maximum is $0.7071$, and the score is $0.7071 + 0.7071 = 1.4142$. MaxSim prefers A by $2 - 1.4142 = 0.5858$. It can tell that A contains two distinct clues and B contains one blurred direction twice.

Pooled cosine cannot tell them apart. Pool document A by averaging: the mean is $[0.5, 0.5]$, and normalizing gives $[0.7071, 0.7071]$. Pool document B by averaging: the mean is already $[0.7071, 0.7071]$. The query pooled the same way is $[0.7071, 0.7071]$. The pooled cosine of the query with either document is $0.7071 \times 0.7071 + 0.7071 \times 0.7071 = 0.5 + 0.5 = 1.0$.

Both documents score $1.0$ under pooling, and the distinction between "two clues" and "one blurred direction" is gone. That is the experiment to run yourself: same vectors, two scorers, one distinction that only MaxSim sees.

Now the reuse failure, with numbers. Take query tokens $\mathbf{q}_1 = [1, 0]$ and $\mathbf{q}_2 = [0.9, 0.4359]$, where $\mathbf{q}_2$ is very nearly a unit vector — $0.9^2 + 0.4359^2 \approx 1.0$ — pointing almost the same way as $\mathbf{q}_1$. Take a document with a single token $\mathbf{d}_1 = [1, 0]$.

The dot products are $\mathbf{q}_1 \cdot \mathbf{d}_1 = 1$ and $\mathbf{q}_2 \cdot \mathbf{d}_1 = 0.9$. The row maxima are $1$ and $0.9$, and the score is $1 + 0.9 = 1.9$. One document token satisfied two query tokens, and the score is nearly perfect — $1.9$ out of a maximum of $2$ — for a document that contains only one clue.

The maximum has no memory: it does not know that $\mathbf{d}_1$ was already used. If your queries contain near-duplicate tokens, MaxSim will double-count their shared match, and the score will overstate how much of the query the document covers.

Two geometric facts follow from this section, and they are worth memorizing:

- **With unit vectors, MaxSim is a sum of cosines.** Each row maximum is the cosine of the smallest angle between that query token and any document token, and the score adds those cosines. A score near $m$ means every query token found a document token pointing almost the same way.
- **Without unit vectors, the dot product mixes direction and length.** A long document token can win a row maximum by being long, not by pointing the right way. Section 8 shows the size of that effect.

<a name="chapter-section-8"></a>

## 8. The mathematics of the score

Everything so far has been about one query and one document. Now step back and derive the score's properties from the definition, because the derivation shows where the guarantees stop.

Start with the definition, written with the index ranges explicit:

$$\text{MaxSim}(Q, D) = \sum_{i=1}^{m} \max_{j \in \{1, \ldots, n\}} (\mathbf{q}_i \cdot \mathbf{d}_j)$$

Here $Q = \{\mathbf{q}_1, \ldots, \mathbf{q}_m\}$ is the set of $m$ query token vectors, $D = \{\mathbf{d}_1, \ldots, \mathbf{d}_n\}$ is the set of $n$ document token vectors, $i$ ranges over query tokens, $j$ ranges over document tokens, and $\mathbf{q}_i \cdot \mathbf{d}_j$ is the dot product of the two vectors. The formula has three parameters that change the score's meaning: $m$, the query length; $n$, the document length; and $d$, the dimension.

**Query length.** The score is a sum over $m$ terms, so it scales with the query length. A query with twice as many tokens can score twice as much for the same quality of matching. The normalized version divides by the query length:

$$\text{MaxSim}_{\text{mean}}(Q, D) = \frac{1}{m} \sum_{i=1}^{m} \max_{j} (\mathbf{q}_i \cdot \mathbf{d}_j)$$

Here $m$ is the number of query tokens, and dividing by $m$ turns the sum into an average best match per query token. With unit vectors, the mean version lies between $-1$ and $1$, and a perfect match scores $1$ regardless of query length. The lab implements the sum, not the mean — that is the ColBERT convention — so when you compare scores across queries, divide by $m$ yourself.

The two versions rank documents identically within one query, because dividing by a constant does not change the order, and they differ only when queries are compared against each other.

**Document length.** The score grows with the document length too, but for a different reason: each row maximum is taken over $n$ candidates, and a larger $n$ means more chances for a large dot product. A document with $1{,}000$ tokens has $1{,}000$ chances per query token; a document with $10$ tokens has $10$.

Even if the extra tokens are random, the maximum over more candidates is larger on average. This is the document-length bias: MaxSim favors long documents, all else equal. The bias is not a bug in the implementation — it is a property of the maximum — and the defenses are to cap the document length, to penalize length explicitly, or to compare documents of similar length. State which defense you use, because the raw score will not tell you it was needed.

![A short document with 10 tokens and a long one with 1000 tokens; each query token's arrow picks its best match, and the long document's best-match bar is taller](../../docs/diagrams/textbook/63-doc-length.svg)
**Figure 63.4.** A short document with 10 tokens and a long one with 1000: each query token's arrow picks its best match, and the long document's best-match bar is taller — more chances, higher maximum.

**Scale.** Without normalization, the dot product $\mathbf{q}_i \cdot \mathbf{d}_j$ grows with the lengths of both vectors. Take the unnormalized query tokens $[2, 0]$ and $[0, 3]$ against the identical document tokens: the dot products are $2 \times 2 + 0 \times 0 = 4$ and $0 \times 0 + 3 \times 3 = 9$, and the score is $4 + 9 = 13$.

The same directions with unit vectors would score $1 + 1 = 2$. The factor of $6.5$ between the two scores is pure length: the vectors point the same way, but the unnormalized ones are longer. If the encoder's vector lengths carry meaning — if a confident token gets a longer vector — then the unnormalized score uses that information, and normalizing would throw it away.

If the lengths are noise, then the unnormalized score is noise-amplified. Which case you are in depends on the encoder, and the kernel cannot tell you. Report whether the vectors were normalized before scoring, next to every number.

**Complexity.** Computing the score needs one dot product per query-document token pair, and each dot product needs $d$ multiplications. In symbols, the cost is $O(mnd)$ multiplications, where $m$ is the number of query tokens, $n$ is the number of document tokens, $d$ is the dimension, and $O(mnd)$ means the work grows with the product of the three.

The similarity matrix itself has $mn$ entries. For $m = 32$ query tokens, $n = 128$ document tokens, and $d = 128$ dimensions, that is $32 \times 128 = 4{,}096$ dot products and $4{,}096 \times 128 = 524{,}288$ multiplications for one query-document pair. A retriever that scores thousands of candidates pays that cost thousands of times, which is why production systems prune candidates with a cheap scorer first and apply MaxSim only to the survivors.

The lab's cost is one pair; the production cost is the pair cost times the candidate count.

<a name="chapter-section-9"></a>

## 9. The cost of keeping every token

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what late interaction costs to store, and what that cost forces you to do.

A pooled retriever stores one vector per document: $d$ numbers. A late-interaction retriever stores one vector per token: $n \times d$ numbers, where $n$ is the number of document tokens and $d$ is the dimension. In symbols, the storage is $O(nd)$ per document, where $O(nd)$ means the storage grows with the product of the token count and the dimension.

For $n = 128$ tokens, $d = 128$ dimensions, and $4$ bytes per number, one document costs $128 \times 128 \times 4 = 65{,}536$ bytes, about $64$ KiB. A pooled retriever would store $128 \times 4 = 512$ bytes for the same document. Late interaction costs $128$ times the storage in this example — the token count — and that factor is the whole trade-off: finer evidence costs proportionally more room.

Scale it up. A collection of $1{,}000{,}000$ documents at $65{,}536$ bytes each needs $65{,}536 \times 1{,}000{,}000 = 65{,}536{,}000{,}000$ bytes, about $65.5$ GB, before any index overhead. The same collection pooled needs about $0.5$ GB. The $65$ GB figure is arithmetic, not a measurement of any real system — it assumes every document has exactly $128$ tokens and every number is a $4$-byte float — but the ratio is the point: late interaction multiplies the storage by the token count, and a collection that fits comfortably in memory pooled may not fit at all late-interacted.

Production systems answer with two tools, and each one trades accuracy for room:

- **Candidate pruning.** Score every document with a cheap pooled dot product, keep the top few hundred, and apply MaxSim only to those. The expensive kernel runs on hundreds of documents instead of millions, and the pruning step decides the recall ceiling: a document the cheap scorer drops can never be recovered by MaxSim.
- **Token pruning.** Keep only the most informative tokens of each document, and drop the rest. The storage falls with the token count, and the maximum has fewer candidates, which also reduces the document-length bias from Section 8. The risk is dropping the token that carried the one clue a future query needs.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a mechanism that looks like a pure win — keep every token, take the best match — turns out to have a cost that grows with the very thing it keeps, and the cost is managed by measurement rather than by faith. That is what late-interaction engineering is: the kernel gives you finer evidence, and the system around it decides how much of that evidence you can afford.

<a name="chapter-section-10"></a>

## 10. MaxSim, pooling, and the single dot product

Three scorers sit on the same spectrum, and choosing between them is easier once you have seen MaxSim working. They differ in one thing: when the tokens are allowed to meet.

**Pooled cosine** compresses each side into one vector before comparing, and takes a single dot product of the two averages. It is cheap: one vector per document, one dot product per pair. It is the right tool when the query is a single idea and the document is a single idea, and the question is whether the two ideas point the same way.

Its weakness is the one from Section 1: averaging blends the clues together, so a document with one strong clue and one missing clue can score the same as a document with both clues present. Section 7 proved that with numbers: two documents with pooled cosine $1.0$ each, and MaxSim scores of $2$ and $1.4142$.

**MaxSim** keeps every token and scores the checklist: each query token takes its best document token, and the score adds the best matches. It is the right tool when the query is a list of things to find — a question with two facts, a request with several requirements — and the document is a place where those things live in different spots.

Its weakness is the one from Sections 8 and 9: it costs $O(mnd)$ to score and $O(nd)$ to store per document, it favors long documents, and it lets query tokens reuse one document token.

**Single-vector dot product without pooling or normalization** is the third option, and it is the one most likely to surprise you. Take the raw dot product of two single vectors — a query vector and a document vector, each produced by an encoder that did not normalize. The score mixes direction and length: a long document vector scores higher for pointing roughly the right way than a short one scores for pointing exactly the right way.

That is a feature when the encoder was trained to put confidence into length, and a bug when it was not. The choice between a dot product and a cosine is a choice about whether length means anything, and the answer lives in the encoder's training, not in the scorer. Lesson 68 is entirely about that choice.

| Scorer | What it keeps | Cost per pair | Best when |
|---|---|---|---|
| Pooled cosine | One vector per side | $O(d)$ | The query is one idea |
| MaxSim | Every token per side | $O(mnd)$ | The query is a checklist |
| Raw dot product | One vector, with length | $O(d)$ | Length carries meaning |

These three compose in a pipeline, not in a single number: prune with a cheap scorer, rerank the survivors with MaxSim, and report both stages. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with the cheapest scorer that can see the distinction you care about. Add late interaction only when a pooled score provably cannot see it — when two documents tie under pooling and differ in the clues they contain.

The common failure is the reverse: reaching for MaxSim because it is more expressive, and paying $128$ times the storage for a query that is a single idea. Expressiveness that the query does not need is cost without benefit. The defense is the Section 7 experiment: build the two documents that tie under pooling, and check whether your queries actually need the distinction. If they do not, pooling is the right answer, and the extra storage buys nothing.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real storage or real ranking quality.

> **Misunderstanding 1 — "MaxSim understands the document."** No. MaxSim counts token matches. It does not know whether the matching tokens form a coherent statement, whether they appear in a sensible order, or whether the document actually answers the question. A document can score $2$ with its two clues in contradictory sentences. Matching tokens is evidence, not understanding.

> **Misunderstanding 2 — "A higher MaxSim score means a better document."** No. A higher score means a better match for this query, at this query length, against documents of whatever lengths they happen to have. A three-token query scores higher than a two-token query for the same quality of matching, and a long document scores higher than a short one for the same clues. Compare scores only within one query, or normalize first.

> **Misunderstanding 3 — "The maximum means every clue was found in a different place."** No. The maximum has no memory. Several query tokens can reuse the same document token, and Section 7 showed two tokens scoring $1.9$ from one token alone. If your queries contain near-duplicate tokens, the score overstates how much of the query the document covers.

> **Misunderstanding 4 — "Late interaction is strictly better than pooling."** No. It is better at distinguishing documents that pooling ties, and worse at everything else: storage, scoring cost, length bias, and score comparability. For a single-idea query, pooling is the right answer, and MaxSim is $128$ times the storage for no benefit.

> **Misunderstanding 5 — "MaxSim proves the answer follows from the document."** No. MaxSim proves that tokens similar to the query's tokens appear in the document. It does not prove that the document states the answer, that the statements are true, or that they combine into the conclusion the query asks for. Token similarity is not logical entailment, and no token score can certify a claim.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing a score by hand before trusting code.

### Q1 · Beginner: read the matrix

**Question.** The similarity matrix has query-token rows $[[0.9, 0.2], [0.3, 0.8]]$. Here the rows are query tokens, the columns are document tokens, and each entry is a dot product. Compute the MaxSim score. Then remove the second document token and compute the score again.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The row maxima are $0.9$ and $0.8$, so the score is $0.9 + 0.8 = 1.7$. Removing the second document token leaves one column: the rows are $[0.9]$ and $[0.3]$, the maxima are $0.9$ and $0.3$, and the score is $0.9 + 0.3 = 1.2$. The removal cost $0.5$ of score.

**Answer.** $1.7$ before removal, $1.2$ after.

**What this teaches.** The score is a sum of row maxima, so removing a column can only lower or keep each row's maximum, never raise it. If you got $1.7$ for both, you probably took the maximum over the whole matrix instead of per row. The per-row maximum is the whole mechanism.

</details>

### Q2 · Calculation: scale changes the score

**Question.** The query tokens are $[2, 0]$ and $[0, 3]$, and the document tokens are the identical vectors $[2, 0]$ and $[0, 3]$. Here the vectors are unnormalized: their lengths are $2$ and $3$. Compute the MaxSim score, then compute it again after normalizing every vector to unit length, and explain the difference.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Unnormalized: the dot products are $2 \times 2 + 0 \times 0 = 4$ for the first token and $0 \times 0 + 3 \times 3 = 9$ for the second. Each row's maximum is its matching token — the cross dot products are $0$ — so the score is $4 + 9 = 13$.

Normalized: the vectors become $[1, 0]$ and $[0, 1]$ on both sides, the dot products are $1$ and $1$, and the score is $1 + 1 = 2$. Verify with code: `maxsim([[2,0],[0,3]],[[2,0],[0,3]])` returns $13$.

**Answer.** $13$ unnormalized, $2$ normalized.

**What this teaches.** The dot product mixes direction and length, so the unnormalized score is $6.5$ times the normalized one for identical directions. If the lengths are meaningful — the encoder put confidence into them — the $13$ uses real information. If the lengths are noise, the $13$ is noise-amplified. The kernel cannot tell you which case you are in; the encoder's training can.

</details>

### Q3 · Coding: implement and test MaxSim

**Question.** Implement `maxsim(query, doc)` and add tests for the worked example plus one invalid input.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): reject empty inputs, fix the dimension from the first query token, reject mismatched or non-finite vectors, then return the sum over query tokens of the maximum dot product over document tokens. The tests in [test_lab.py](test_lab.py) check the worked example — `maxsim([[1,0],[0,1]],[[1,0],[0,1],[-1,0]])` equals $2$ — plus the negative case and one invalid input: `maxsim([[1,0]],[[1]])` must raise `ValueError`, because the document token has dimension $1$ while the query token has dimension $2$. Add a second invalid-input test of your own:

```python
def test_empty_query(self):
    with self.assertRaises(ValueError):
        maxsim([], [[1, 0]])
```

**What this teaches.** The guard clause is part of the contract, not decoration. A test that only checks correct values cannot catch an implementation that silently truncates a mismatched dot product with `zip` or returns $0$ for an empty query. Negative tests — tests that something *must* fail — are how you prove the guard works.

</details>

### Q4 · Intermediate: the case pooling cannot see

**Question.** The query tokens are $[1, 0]$ and $[0, 1]$. Document A has tokens $[1, 0]$ and $[0, 1]$. Document B has tokens $[0.7071, 0.7071]$ and $[0.7071, 0.7071]$. Here $0.7071$ is approximately $\frac{1}{\sqrt{2}}$. Compute the MaxSim score for each document, compute the pooled cosine for each, and explain which scorer sees the difference.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** MaxSim on A: row maxima $1$ and $1$, score $2$. MaxSim on B: each query token's dot products are both $0.7071$, so each row maximum is $0.7071$, and the score is $0.7071 + 0.7071 = 1.4142$. Pooled cosine: document A's mean is $[0.5, 0.5]$, normalizing gives $[0.7071, 0.7071]$; document B's mean is already $[0.7071, 0.7071]$; the query pooled the same way is $[0.7071, 0.7071]$.

The pooled cosine of the query with either document is $0.7071 \times 0.7071 + 0.7071 \times 0.7071 = 0.5 + 0.5 = 1.0$. Both documents tie at $1.0$ under pooling.

**Answer.** MaxSim: A scores $2$, B scores $1.4142$. Pooled cosine: both score $1.0$.

**What this teaches.** Pooling averages the two distinct clues of A into the same direction as B's single blurred direction, so the pooled score cannot distinguish them. MaxSim keeps the tokens separate, so it can. If your queries never need that distinction, pooling is the cheaper correct answer; if they do, this is the experiment that proves it.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that MaxSim actually improves retrieval on your queries, rather than merely changing the numbers?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze one set of token vectors and one candidate set, so the comparison measures the scorer and not the encoder. Build queries that require distinct local facts — the Section 7 pair, where pooling ties and MaxSim separates, is the template — and add distractor documents that contain one clue repeated, to test the reuse failure.

Score the same candidates with pooled cosine and with MaxSim, and report recall and nDCG from Lesson 24 on the same qrels for both, so the comparison is in retrieval quality and not in raw score size. Separately report the costs: the index size in bytes, the scoring time per query, and the candidate count each scorer needs.

Test the edges: empty token lists, padding tokens left unmasked, mismatched dimensions, and tied scores. Include negative dot products and repeated query tokens in the test set, because those are the cases where the maximum behaves least like an average.

**Limits.** A frozen vector set establishes mechanism behavior, not production performance: a different encoder, a different tokenization, or a drifted collection can change every number. The experiment shows that MaxSim can distinguish the constructed cases; it does not show that real queries need the distinction, and it does not prove that any claim in a retrieved document follows logically. State these limits in the report, alongside the results, and do not present offline numbers as evidence about a live system.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

MaxSim scores a checklist, not a direction: each query token takes its best-matching document token, and the score adds those best matches, so a missing clue costs exactly one token's worth of score. Pooling averages the clues away, which is why two documents can tie at a pooled cosine of $1.0$ while MaxSim scores them $2$ and $1.4142$.

The score is a sum, so it grows with query length and must be divided by $m$ before scores are compared across queries; the maximum is over more candidates in longer documents, so it favors long documents as well. Without normalization the dot product mixes direction and length — the same directions score $13$ unnormalized and $2$ normalized — and the kernel cannot tell you whether the lengths mean anything.

Keeping every token costs $O(nd)$ storage per document and $O(mnd)$ scoring per pair, which is why production prunes candidates first and applies MaxSim only to the survivors. And the maximum has no memory: it lets several query tokens reuse one document token, so a single clue can score $1.9$ out of $2$, and token similarity is never a proof that the document answers the question.

**Self-check.** Can you compute a MaxSim score from a similarity matrix by hand, without looking at the code? Can you explain why removing a document token can only lower the score, why the score grows with query length, and why pooled cosine ties the two documents in Q4? Can you write a new test — an empty query, a padding token, a dimension mismatch — and show it failing on an incorrect implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 63-maxsim --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into late interaction against pooled embeddings, a worked counterexample where MaxSim scores $2$ and the pooled alternative blurs the distinction, and the cost of candidate pruning and compression. Lesson 68 turns to the geometry underneath the dot product itself — the point where direction, length, and normalization decide what any of these scores mean.
