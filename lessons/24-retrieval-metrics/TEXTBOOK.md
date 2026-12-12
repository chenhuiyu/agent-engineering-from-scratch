# Retrieval metrics: how to tell a good ranking from a lucky one

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** L3 · **Suggested time:** 60–120 minutes with the exercises · **Prerequisites:** Lesson 09, especially retrieval

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have computed recall, reciprocal rank, and nDCG by hand and in code, and you will know exactly which of the three catches which failure. Second pass: Sections 5–9, then read the [deep dive](DEEP_DIVE.md) and change one variable at a time.

The mathematics in Sections 6 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the discount will feel earned rather than arbitrary.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a score](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the metrics](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why this discount, and why this gain?](#chapter-section-6)
- [7. From one query to a system: averaging](#chapter-section-7)
- [8. The mathematics of the ideal ranking](#chapter-section-8)
- [9. The cost of measuring](#chapter-section-9)
- [10. Recall, precision, reciprocal rank, and nDCG](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a score

Two result lists both cover evidence A and B, but one puts the stronger item later. Which metric sees the difference?

![Three-panel example: Grade both items — A = 3; B = 1 — Both are relevant, but A helps more. / Check coverage first — Both lists have recall 1 — Both first results are relevant too. / Then check rank order — nDCG is higher for (A,B) — Reward putting stronger evidence first.](../../docs/diagrams/textbook/24-mobile-example.svg)
**Figure 24.1.** Reward putting stronger evidence first.

Imagine you build a help chatbot for a small company. A customer asks how to reset the office router. Your retrieval step returns three documents, in this order: a page about resetting the office printer, a page about resetting the router, and a page about the office holiday schedule. The router page is there, in second place. Is that a good retrieval?

Your first instinct might be to say yes: the right page was found. But now imagine a second system. It returns the router page first, then the printer page, then the holiday page. Same three documents, same set, different order. Any honest judge would say the second system is better, because the user sees the answer first instead of scrolling past a wrong page. A score that only counts whether the right page was found cannot tell these two systems apart. That is the problem this chapter solves.

Now imagine a third system. It returns the router page first, and nothing else. A fourth system returns ten documents, including the router page buried in eighth place, plus nine irrelevant ones. Which of the two is better? It depends on what you care about: finding everything relevant, or finding one good answer fast, or ranking the best answers at the top. There is no single number that captures all three goals at once. That is why retrieval evaluation uses three numbers, not one.

> **Key idea.** One ranking, three questions. Recall asks how much of the relevant material was found. Reciprocal rank asks how quickly the first relevant document appears. nDCG asks how well the whole ranking orders graded relevance. If you remember one sentence from this chapter, remember that one.

The three metrics disagree on purpose. Each one is blind to something the others see, and that blindness is the point: when all three agree, you can trust the verdict; when they disagree, the disagreement itself tells you what kind of failure you have. A system with high recall and low reciprocal rank finds things but buries them.

A system with high reciprocal rank and low recall finds one good answer and misses the rest. A system with high nDCG and low recall ranks the few things it found beautifully and misses the rest entirely. Learning to read the three numbers together is the skill this chapter teaches.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later formula will look like alphabet soup.

### relevant set

The relevant set is the set of documents that answer the query, decided by a human judge before the system runs. A document is either in the set or outside it. In symbols, the relevant set is usually written $R$, and its size is $|R|$, the number of documents in it. Here $R$ is the relevant set and $|R|$ counts its members.

### relevance grade

A relevance grade is a nonnegative integer saying how relevant one document is. A grade of $0$ means irrelevant. A grade of $1$ means relevant. A grade of $2$ means highly relevant. A grade of $3$ means exactly the answer. Here the grade is written $rel$, and $rel = 0$ means the document does not help at all. Binary relevance uses only the grades $0$ and $1$. Graded relevance uses higher grades too.

### rank

The rank of a document is its position in the returned list, counting from $1$. The first document returned has rank $1$, the second has rank $2$, and so on. Here the rank is written $i$, and $i = 1$ means the top of the list. Everything in this chapter is about what happens at each rank.

### cutoff $k$

The cutoff $k$ is how many returned documents you score. Only the first $k$ documents count. A document at rank $k + 1$ might as well not exist, as far as the metric is concerned. Here $k$ is a positive integer, and $k = 3$ means only the top three documents are scored.

### qrels

Qrels, short for query relevance judgments, are the stored table of relevance grades for each query. One row per query, one grade per document. Here qrels are the ground truth the metrics compare against. A metric never judges relevance itself; it only compares a ranking against the qrels.

![A small qrels table with grades 0 to 3, compared against a ranked list](../../docs/diagrams/textbook/24-qrels-table.svg)

**Figure 24.2.** A small qrels table lists, per query, which documents are relevant and how relevant, grades 0–3; an arrow leads to a ranked list, and the metric only compares the ranking against the table.

Notice what is missing from these definitions. There is no mention of embeddings, vector search, or any particular retriever. That is deliberate. These metrics are retriever-agnostic: they score any ranking, from keyword search to a neural retriever, by the same rules. That is what makes them a fair yardstick for comparing systems.

One more distinction, because it prevents a common confusion later: **judged** and **relevant** are different things. A document is judged when a human has graded it. A document is relevant when its grade is above $0$. An unjudged document is neither relevant nor irrelevant; its grade is unknown. This chapter's lab treats unjudged documents as grade $0$, which is a teaching convention, and Section 5 explains why production systems must declare that choice explicitly instead of hiding it.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us score one ranking by hand, slowly, because every later section refers back to these numbers. Fix the query and the ground truth first.

- Query: how to reset the office router.
- Relevant documents: $b$ with grade $1$, and $c$ with grade $1$. Here $b$ and $c$ are document IDs, and the relevant set is $R = \{b, c\}$, so $|R| = 2$.
- Returned ranking, cutoff $k = 2$: $[a, b]$. Here $a$ is an irrelevant document with grade $0$, and $b$ is relevant with grade $1$.

**Recall.** Recall at $k$, written $\text{Recall}@k$, is the fraction of the relevant set that appears in the top $k$:

$$\text{Recall}@k = \frac{|\text{retrieved}_k \cap R|}{|R|}$$

Here $\text{retrieved}_k$ is the set of the first $k$ returned documents, $\cap$ is set intersection, $|\text{retrieved}_k \cap R|$ counts the relevant documents among the top $k$, and $|R|$ is the total number of relevant documents. For our ranking, the top $2$ documents are $\{a, b\}$, the intersection with $R = \{b, c\}$ is $\{b\}$, which has $1$ member, and $|R| = 2$. So $\text{Recall}@2 = \frac{1}{2} = 0.5$. Half the relevant material was found.

**Reciprocal rank.** The reciprocal rank, written $\text{RR}$, is $1$ divided by the rank of the first relevant document:

$$\text{RR} = \frac{1}{\text{rank of first relevant document}}$$

Here the rank counts from $1$, so a relevant document at the top gives $\text{RR} = \frac{1}{1} = 1$, and one in second place gives $\text{RR} = \frac{1}{2} = 0.5$. For our ranking, the first relevant document is $b$ at rank $2$, so $\text{RR} = \frac{1}{2} = 0.5$. If no relevant document appears in the top $k$, this chapter's convention sets $\text{RR} = 0$.

**Precision.** Precision at $k$, written $\text{Precision}@k$, is the fraction of the top $k$ that is relevant:

$$\text{Precision}@k = \frac{|\text{retrieved}_k \cap R|}{k}$$

Here $k$ is the cutoff, and the numerator is the same count as in recall. For our ranking, $1$ of the top $2$ documents is relevant, so $\text{Precision}@2 = \frac{1}{2} = 0.5$. Recall and precision share a numerator; they differ only in the denominator. Recall divides by how much relevant material exists. Precision divides by how much was returned.

**nDCG.** The normalized discounted cumulative gain, written $\text{nDCG}@k$, is the one that needs the most unpacking, so take it in two steps. First the discounted cumulative gain, $\text{DCG}@k$:

$$\text{DCG}@k = \sum_{i=1}^{k} \frac{2^{rel_i} - 1}{\log_2(i + 1)}$$

Here $i$ is the rank, $rel_i$ is the relevance grade of the document at rank $i$, $2^{rel_i} - 1$ is the gain from that grade, and $\log_2(i + 1)$ is the discount for being at rank $i$. The sum runs over the top $k$ ranks. Two ingredients deserve attention before we compute.

The gain $2^{rel} - 1$ grows exponentially with the grade: grade $0$ gives a gain of $0$, grade $1$ gives $1$, grade $2$ gives $3$, grade $3$ gives $7$. A perfect answer is worth far more than a merely relevant page. The discount $\frac{1}{\log_2(i + 1)}$ shrinks slowly with rank: rank $1$ gives a discount of $\frac{1}{\log_2 2} = 1$, rank $2$ gives $\frac{1}{\log_2 3} \approx 0.6309$, rank $3$ gives $\frac{1}{\log_2 4} = 0.5$. Being one place lower costs something, but not everything.

For our ranking $[a, b]$ with grades $[0, 1]$:

- Rank $1$: grade $0$, gain $2^{0} - 1 = 0$, discount $1$, contribution $0$.
- Rank $2$: grade $1$, gain $2^{1} - 1 = 1$, discount $\frac{1}{\log_2 3} \approx 0.6309$, contribution $1 \times 0.6309 = 0.6309$.

So $\text{DCG}@2 = 0 + 0.6309 = 0.6309$. Second, the ideal DCG, written $\text{IDCG}@k$, is the DCG of the best possible ranking: the relevant documents sorted by grade, highest first. The ideal ranking here is $[b, c]$ with grades $[1, 1]$:

- Rank $1$: grade $1$, contribution $1 \times 1 = 1$.
- Rank $2$: grade $1$, contribution $1 \times 0.6309 = 0.6309$.

So $\text{IDCG}@2 = 1 + 0.6309 = 1.6309$. Finally:

$$\text{nDCG}@k = \frac{\text{DCG}@k}{\text{IDCG}@k}$$

Here $\text{DCG}@k$ is the score of the actual ranking and $\text{IDCG}@k$ is the score of the best possible ranking. For our ranking, $\text{nDCG}@2 = \frac{0.6309}{1.6309} \approx 0.3869$. The ranking earns about $39\%$ of the best possible score.

| Metric | Value | What it says |
|---|---|---|
| $\text{Recall}@2$ | $0.5$ | Half the relevant material was found |
| $\text{RR}$ | $0.5$ | The first relevant document is in second place |
| $\text{Precision}@2$ | $0.5$ | Half of what was returned is relevant |
| $\text{nDCG}@2$ | $0.3869$ | About $39\%$ of the best possible ranking score |

Three things in this table deserve attention.

First, **recall and reciprocal rank agree here by coincidence, not by design**. Both are $0.5$, but for different reasons: recall is $0.5$ because $1$ of $2$ relevant documents was found, and reciprocal rank is $0.5$ because the first hit is at rank $2$. Change the ranking to $[b, a]$ and recall stays $0.5$ while reciprocal rank jumps to $1$. The two numbers measure different things, and they will diverge as soon as the ranking changes.

Second, **nDCG is the lowest number, and that is informative**. It is low because the ideal ranking puts a relevant document at rank $1$ with a full discount of $1$, while our ranking wastes rank $1$ on an irrelevant document. nDCG punishes a bad top of the list more than recall does, because recall does not care about order at all within the top $k$.

Third, notice what the numbers do not say. None of them says whether the answer the chatbot eventually gives is correct. A perfect nDCG means the evidence was ranked well. It does not mean the model used the evidence correctly. Retrieval quality and answer quality are different measurements, and Section 10 returns to that gap.

<a name="chapter-section-4"></a>

## 4. Building the metrics

Here is the complete teaching implementation. It is short, and you should read every line of it, because there is nothing else hiding behind it — no index, no model, no hidden state.

```python
import math
def metrics(ids,relevant,k):
    if k<=0 or any(type(v) is not int or v<0 for v in relevant.values()): raise ValueError('labels')
    positives={i for i,v in relevant.items() if v>0}
    if not positives: raise ValueError('empty ground truth')
    ids=list(dict.fromkeys(ids))[:k]; gains=[relevant.get(i,0) for i in ids]
    dcg=lambda g:sum((2**v-1)/math.log2(j+2) for j,v in enumerate(g))
    return {'recall':len(set(ids)&positives)/len(positives),'rr':next((1/(j+1) for j,v in enumerate(gains) if v),0),'ndcg':dcg(gains)/dcg(sorted(relevant.values(),reverse=True)[:k])}
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause checks the inputs before any arithmetic happens. `if k<=0` rejects a cutoff that scores nothing: here $k$ is the cutoff, and $k \leq 0$ means there is no top- $k$ list to score at all. `any(type(v) is not int or v<0 for v in relevant.values())` rejects relevance grades that are not nonnegative integers: here each $v$ is one grade, `type(v) is not int` rejects floats and booleans alike, and $v < 0$ rejects negative grades, because a negative relevance has no meaning in the gain formula. Anything failing these checks raises `ValueError('labels')` before a number is ever returned.

The next two lines build the ground truth. `positives={i for i,v in relevant.items() if v>0}` collects the relevant set: here $i$ is a document ID, $v$ is its grade, and only documents with $v > 0$ count as relevant. `if not positives: raise ValueError('empty ground truth')` refuses to score a query with no relevant documents at all: here the recall denominator $|R|$ would be $0$, the ideal DCG would be $0$, and both divisions would be meaningless. Refusing loudly is a design decision, not an oversight, and Section 5 explains why.

The next line prepares the ranking. `ids=list(dict.fromkeys(ids))[:k]` deduplicates the returned IDs, keeping the first occurrence of each, and then truncates to the top $k$. Here `dict.fromkeys(ids)` builds a dictionary whose keys are the IDs in first-seen order, which removes duplicates without reordering, and `[:k]` keeps only the first $k$. Deduplication matters: without it, a system could return the same relevant document five times and claim five hits. `gains=[relevant.get(i,0) for i in ids]` looks up the grade of each returned document: here `relevant.get(i,0)` returns grade $0$ for any unjudged or unknown ID, which is the teaching convention from Section 2.

The next line defines the DCG helper. `dcg=lambda g:sum((2**v-1)/math.log2(j+2) for j,v in enumerate(g))` computes $\sum \frac{2^{rel} - 1}{\log_2(i + 1)}$ over a list of grades: here $j$ is the zero-based position, so $j + 2$ is $i + 1$ in the one-based formula, $v$ is the grade at that position, $2^{v} - 1$ is the gain, and $\log_2(j + 2)$ is the discount. The helper is called twice: once on the actual gains, once on the ideal gains.

The last line returns all three metrics. Recall is `len(set(ids)&positives)/len(positives)`: here `set(ids)&positives` is the intersection of the returned top- $k$ IDs with the relevant set, and `len(positives)` is $|R|$. Reciprocal rank is `next((1/(j+1) for j,v in enumerate(gains) if v),0)`: here the generator walks the gains in order, yields $\frac{1}{j+1}$ at the first position with a nonzero grade, and `next(...,0)` returns $0$ when no position has a nonzero grade. nDCG is `dcg(gains)/dcg(sorted(relevant.values(),reverse=True)[:k])`: here the ideal gains are the grades sorted in descending order and truncated to $k$, which is exactly the best possible ranking, because the largest grades get the smallest discounts.

### Trying it with the worked example

Run the Section 3 ranking through the function and check that the answers match your hand computation:

```python
assert metrics(['a','b'],{'b':1,'c':1},2) == {'recall': 0.5, 'rr': 0.5, 'ndcg': 0.38685280723454163}
assert metrics(['b','a'],{'b':1,'c':1},2)['rr'] == 1.0
assert metrics(['b','b','c'],{'b':2,'c':1},2)['ndcg'] == 1
```

The first assertion is the worked example from Section 3, with nDCG carried to full floating-point precision: $\frac{0.6309}{1.6309} = 0.38685280723454163$. The second shows that moving $b$ to rank $1$ lifts reciprocal rank to $1$ while recall stays $0.5$. The third shows a perfect graded ranking: the duplicate $b$ is removed, the gains are $[2, 1]$, the DCG is $3 + \frac{1}{\log_2 3} = 3.6309$, the ideal DCG is the same, and nDCG is exactly $1$. These assertions are the contract, written as checks. Run them with `python scripts/check.py 24-retrieval-metrics --exercise`.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A metric that only works when the inputs are clean is a demo. The interesting part of the design is the failure modes, because a real evaluation meets far more confusing inputs than clean ones. There are five failure modes in this chapter, and one silent danger outside the code.

**Empty ground truth.** A query with no relevant documents makes recall divide by zero and ideal DCG equal zero. The lab raises `ValueError('empty ground truth')`. That is a policy, and it must be declared: some benchmarks instead score such queries as $1$ if nothing is returned and $0$ otherwise, and others drop the query from the average.

All three policies are defensible. What is not defensible is letting the choice stay implicit, because then two teams can report different numbers for the same system and both be right under their own hidden rule. State the policy in the report, next to the number.

**Invalid labels.** A negative grade, a float grade such as $1.5$, or a boolean grade all raise `ValueError('labels')`. Here a float grade would make the gain $2^{1.5} - 1$ computable but meaningless, because the grade scale is defined on integers, and a boolean `True` is an integer $1$ in Python but a data error in a qrels file. The guard clause exists so that a broken qrels file fails loudly at the metric, instead of quietly producing a number nobody can reproduce.

**Duplicates.** A ranking that repeats a document ID would inflate recall if counted twice. The lab deduplicates before scoring, keeping the first occurrence. That is the standard choice, but note what it implies: a duplicate at rank $1$ and rank $3$ counts once, at rank $1$. If your system emits duplicates, the metric will not punish the wasted slots beyond the opportunity cost of the rank they occupy. Deduplication is a scoring rule, not a fix for the retriever.

**Short rankings.** A system may return fewer than $k$ documents. The lab scores what is there: recall divides by $|R|$ regardless, so a short list can still earn full recall if it contains everything relevant. The honest way to report a short ranking is to say how many documents were returned, alongside the metric.

**Unjudged documents.** The lab treats an unjudged document as grade $0$. That is the simplest convention, and it is also the most punitive: a system that retrieves a genuinely relevant document nobody judged gets no credit for it. Benchmarks handle this differently — some exclude unjudged documents from scoring, some sample them for judging, some report judgment coverage alongside the metric. The teaching point is that the convention changes the number, so it belongs in the report, not in a footnote nobody reads.

> **Common mistake.** Reporting a single metric as "retrieval quality". A system can score recall $1.0$ by returning everything, and it can score reciprocal rank $1.0$ by returning one lucky document first. Either number alone is a story about one goal. Report all three, per query, and say which goal each number serves. Section 10 makes this precise.

**The silent danger: the qrels are the metric.** Nothing in this chapter's code checks whether the human judgments are right. If the qrels label the wrong documents as relevant — because the query was ambiguous, the judge misunderstood it, or the collection drifted — then all three metrics will faithfully reward the wrong ranking.

A metric measures agreement with the qrels. It does not measure truth. That is why Section 12 asks you to look at the queries where two systems disagree, not just at the averages: the disagreement is where the qrels themselves are most likely to be wrong.

<a name="chapter-section-6"></a>

## 6. The hard question: why this discount, and why this gain?

So far we have used the formulas. Now let us derive the behavior from them, because the derivation is where the two most surprising choices — the logarithm and the exponential — stop looking arbitrary.

Start with the discount. A ranking metric must penalize putting a relevant document lower, but how steeply? Consider three candidate discounts for rank $i$: no discount at all, a discount of $\frac{1}{i}$, and the logarithm's discount of $\frac{1}{\log_2(i + 1)}$. Here $i$ is the rank counting from $1$.

- With no discount, rank $1$ and rank $10$ are worth the same. The metric becomes a set measure: it counts what was found and ignores order entirely. That is recall, not a ranking metric.
- With a discount of $\frac{1}{i}$, rank $2$ is worth half of rank $1$, rank $3$ is worth a third, rank $10$ is worth a tenth. The penalty is steep, and it is steepest exactly where users look least: the difference between rank $9$ and rank $10$ is tiny in user attention but the formula still cuts the value by a tenth. A metric with this discount is dominated by the very top of the list and nearly blind to the rest.
- With a discount of $\frac{1}{\log_2(i + 1)}$, rank $1$ is worth $1$, rank $2$ is worth about $0.6309$, rank $3$ is worth $0.5$, rank $7$ is worth $\frac{1}{\log_2 8} = \frac{1}{3} \approx 0.3333$, and rank $15$ is worth $\frac{1}{\log_2 16} = 0.25$. The penalty is real but gentle, and it flattens out: the gap between rank $7$ and rank $15$ costs about $0.0833$, while the gap between rank $1$ and rank $2$ costs about $0.3691$. The logarithm encodes a model of attention in which the first few positions matter most and later positions matter less and less, but never nothing.

The logarithm base is a convention, not a law. Using $\log_2$ instead of the natural logarithm rescales every discount by the same constant factor, because $\log_2 x = \frac{\ln x}{\ln 2}$, and that constant cancels in the ratio $\frac{\text{DCG}}{\text{IDCG}}$. So the choice of base changes the DCG but not the nDCG. What matters is the shape — slow decay — not the base. State the base in the report anyway, because the DCG alone is meaningless without it.

Now the gain. Why $2^{rel} - 1$ instead of the grade itself? Compare the two on grades $0$, $1$, $2$, $3$:

| Grade $rel$ | Linear gain $rel$ | Exponential gain $2^{rel} - 1$ |
|---|---|---|
| $0$ | $0$ | $0$ |
| $1$ | $1$ | $1$ |
| $2$ | $2$ | $3$ |
| $3$ | $3$ | $7$ |

With the linear gain, a perfect answer at rank $2$ is worth $3 \times 0.6309 \approx 1.8928$, and three merely relevant documents at ranks $1$, $2$, $3$ are worth $1 + 0.6309 + 0.5 = 2.1309$. Three mediocre documents beat one perfect answer. With the exponential gain, the perfect answer at rank $2$ is worth $7 \times 0.6309 \approx 4.4166$, and the three mediocre documents are worth the same $2.1309$ as before.

One perfect answer beats three mediocre ones. The exponential gain encodes a judgment: a document that exactly answers the query is worth much more than several that merely touch on it. That judgment is a choice, and different benchmarks make it differently — some use the linear gain, some use $2^{rel} - 1$. The nDCG number is meaningless without saying which gain was used, so say it.

Put both halves together and the formula reads as a story: each rank contributes a gain that grows fast with relevance and shrinks slowly with position, and the sum is divided by the best achievable sum. The normalization is what makes nDCG comparable across queries with different numbers of relevant documents: a query with two relevant documents and a query with twenty can both score $1.0$, because each is divided by its own ideal.

> **Key idea.** The discount models attention: steep at the top, flat further down. The gain models value: a perfect answer is worth far more than a mediocre one. The normalization models fairness: every query is scored against its own best possible ranking. If you remember one paragraph from this chapter, remember that one.

![A staircase of three steps: the tall top step holds a gold star for a perfect answer with gain 7, the middle step is half as tall for a highly relevant page with gain 3, the bottom step is small for a merely relevant page with gain 1; a curved arrow swoops down showing discounts 1.0, 0.63, 0.5](../../docs/diagrams/textbook/24-dcg-stairs.svg)

**Figure 24.3.** nDCG as a staircase: the perfect answer at rank 1 has gain 7 and discount 1.0, a highly relevant page gain 3 and discount 0.63, a merely relevant page gain 1 and discount 0.5. Exponential gain makes one perfect answer beat three mediocre ones.

<a name="chapter-section-7"></a>

## 7. From one query to a system: averaging

A single query's numbers are anecdotes. A system's numbers are averages, and the averaging rule changes the verdict. There are two rules, and they answer different questions.

**Macro-averaging** computes the metric for each query separately, then averages the per-query scores with equal weight. Here each query counts the same, whether it has $2$ relevant documents or $200$. A system that does well on many small queries and badly on one huge query still looks good under macro-averaging. Macro-averaging answers the question: how good is the system on a typical query?

**Micro-averaging** pools the counts across queries before dividing. For recall, micro-recall is the total number of relevant documents found across all queries divided by the total number of relevant documents across all queries. Here a query with $200$ relevant documents counts a hundred times as much as a query with $2$. Micro-averaging answers the question: how much of all the relevant material in the collection was found?

Work both rules on two queries, by hand:

- Query 1: relevant set size $2$, system finds both. Recall $= \frac{2}{2} = 1$.
- Query 2: relevant set size $10$, system finds $5$. Recall $= \frac{5}{10} = 0.5$.

Macro-recall is the average of the two per-query recalls: $\frac{1 + 0.5}{2} = 0.75$. Micro-recall pools the counts: $\frac{2 + 5}{2 + 10} = \frac{7}{12} \approx 0.5833$. Same system, same two queries, two different numbers — $0.75$ against $0.5833$ — and the gap is entirely the weighting. The macro number says the typical query is handled well. The micro number says a large share of the collection's relevant material is still missed. Both are true. Report both, or say which one you are reporting and why.

The same distinction applies to the mean reciprocal rank. **MRR**, the mean reciprocal rank, is the macro-average of reciprocal rank across queries:

$$\text{MRR} = \frac{1}{|Q|} \sum_{q \in Q} \text{RR}_q$$

Here $Q$ is the set of queries, $|Q|$ is the number of queries, $q$ is one query, and $\text{RR}_q$ is that query's reciprocal rank, with $\text{RR}_q = 0$ when the query has no relevant document in the top $k$. Take three queries with reciprocal ranks $1$, $0.5$, and $0$: the first hit is at rank $1$, the second at rank $2$, the third never appears.

Then $\text{MRR} = \frac{1 + 0.5 + 0}{3} = 0.5$. The name says "mean" because it is a mean, and it says "reciprocal rank" because each term is one query's reciprocal rank. There is no micro version of MRR in common use, because reciprocal rank has no counts to pool — it is already a per-query score.

Two reporting rules follow from this section, and they are worth memorizing:

- **Report per-query scores, not just the average.** An average of $0.8$ can hide five queries at $1.0$ and five at $0.6$, or nine at $0.89$ and one at $0.0$. The distribution is the diagnosis; the average is the headline. Slice the scores by query type — short queries, long queries, rare terms, frequent terms — and the weak slice will tell you what to fix next.

<a name="chapter-section-8"></a>

## 8. The mathematics of the ideal ranking

Everything so far has been about computing the metrics. Now step back and prove the two properties that make nDCG trustworthy: it always lies between $0$ and $1$, and it equals $1$ exactly for the best possible ranking.

Start with the range. The DCG is a sum of nonnegative terms, because every gain $2^{rel} - 1$ is nonnegative for $rel \geq 0$ and every discount $\frac{1}{\log_2(i + 1)}$ is positive. So $\text{DCG}@k \geq 0$. The ideal DCG is the DCG of the grades sorted in descending order, truncated to $k$.

Here is the key step: for any list of gains, the sum $\sum \frac{g_i}{d_i}$ with decreasing discounts $d_1 \geq d_2 \geq \cdots$ is maximized by pairing the largest gains with the largest discounts — that is, by sorting the gains in descending order. This is the rearrangement intuition: if a larger gain sat at a lower rank than a smaller gain, swapping the two would increase the sum, because the larger gain would then enjoy the larger discount.

So no ranking can beat the sorted one, which means $\text{DCG}@k \leq \text{IDCG}@k$ for every ranking. Dividing both sides by the positive number $\text{IDCG}@k$ gives $0 \leq \text{nDCG}@k \leq 1$. The argument uses only that the discounts decrease with rank and the gains are nonnegative — no assumption about the retriever, the query, or the collection.

Now the equality case. nDCG equals $1$ exactly when $\text{DCG}@k = \text{IDCG}@k$, which happens when the ranking's grades, in order, match the sorted grades — possibly with ties permuted, since equal grades contribute equally wherever they sit. A ranking that puts all the grade- $3$ documents first, then the grade- $2$ documents, then the grade- $1$ documents, scores $1$.

Any ranking that puts a lower grade above a higher grade scores strictly less than $1$, because the swap argument above shows the sum is strictly smaller. So nDCG $= 1$ is not an approximate compliment. It is a precise statement: the ranking is an optimal ordering of the judged grades.

Check the equality case on numbers you can feel. Relevant grades $\{b: 2, c: 1\}$, ranking $[b, c]$, $k = 2$:

- $\text{DCG}@2 = \frac{3}{\log_2 2} + \frac{1}{\log_2 3} = 3 + 0.6309 = 3.6309$.
- $\text{IDCG}@2 = 3.6309$, the same, because the ranking is already sorted.
- $\text{nDCG}@2 = \frac{3.6309}{3.6309} = 1$.

Now swap the ranking to $[c, b]$:

- $\text{DCG}@2 = \frac{1}{\log_2 2} + \frac{3}{\log_2 3} = 1 + 3 \times 0.6309 = 1 + 1.8928 = 2.8928$.
- $\text{nDCG}@2 = \frac{2.8928}{3.6309} \approx 0.7967$.

The swap costs about $0.2033$ of nDCG. Both rankings have recall $1.0$ and reciprocal rank $1.0$ — the same set, the same first hit — and only nDCG sees the difference. That is the metric earning its keep: it is the only one of the three that cares about the order of the second document.

One more property, because it prevents a common error: nDCG is **not** comparable across different gain functions or different $k$. A system scored with the linear gain cannot be compared against a system scored with the exponential gain, and an $\text{nDCG}@5$ cannot be compared against an $\text{nDCG}@10$, because the ideal DCG changes with $k$. When you compare two systems, fix the gain, fix the $k$, fix the qrels, and fix the averaging rule. Change one of those and you are comparing two different measurements that happen to share a name.

<a name="chapter-section-9"></a>

## 9. The cost of measuring

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what evaluation itself costs, and what it cannot tell you.

Computing the three metrics for one query costs time proportional to $k$: one pass over the top $k$ grades to accumulate the DCG, one pass to find the first hit, one set intersection for recall. In symbols, the cost is $O(k)$ per query, where $k$ is the cutoff and $O(k)$ means the work grows linearly with $k$.

For $1{,}000$ queries at $k = 10$, that is about $10{,}000$ elementary steps — negligible next to the cost of running the retriever itself. Evaluation is cheap. What is expensive is the qrels: every grade in the table was decided by a human, and a collection with $1{,}000$ queries and $100$ judged documents per query needs $100{,}000$ judgments.

That is the real budget of retrieval evaluation, and it is why benchmarks reuse frozen qrels instead of judging every new system from scratch.

The frozen-qrels budget creates a trap. A new system retrieves documents nobody judged, and the lab scores them as grade $0$. The system might be better than the old one — it found relevant documents the judges never saw — and the metric will say it is worse. This is the **pooling bias**: the qrels only contain documents that some earlier system retrieved, so new systems are judged against the blind spots of old ones.

The standard defenses are to judge the new system's top results before scoring it, to report judgment coverage alongside the metric, and to distrust small differences between systems when coverage is low. A difference of $0.01$ in nDCG means nothing if half the top results are unjudged.

Averages have a second trap: they hide uncertainty. Two systems can differ by $0.02$ in MRR on $100$ queries, and that difference can easily be noise — a handful of queries where one system got lucky. The honest way to compare two systems is a paired comparison: score both systems on the same queries, look at the per-query differences, and ask whether the difference survives resampling.

The usual tool is the bootstrap: resample the queries with replacement, recompute the difference each time, and report the spread. This chapter does not implement the bootstrap — it is a statistics tool, not a retrieval tool — but every comparison you report should name its uncertainty, even if only as the number of queries and the size of the difference.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a number that looks like a fact — nDCG $0.7967$, MRR $0.9$ — turns out to depend on choices — the gain, the cutoff, the qrels, the averaging rule, the coverage — and the choices must be declared alongside the number. That is what retrieval evaluation is: the metric gives you a score, and the report gives you the conditions under which the score means something.

<a name="chapter-section-10"></a>

## 10. Recall, precision, reciprocal rank, and nDCG

Four numbers sit on the same spectrum, and choosing between them is easier once you have seen all of them working. They differ in one thing: what they punish.

**Recall** punishes missing relevant documents and nothing else. It does not care about order, about how many irrelevant documents were returned, or about grades. A system that returns the whole collection scores recall $1.0$. Use recall when missing something is the expensive failure: a legal search that must find every relevant case, a medical search that must find every relevant study, a RAG pipeline whose answer needs several distinct facts.

Recall's weakness is that it is trivially gamed by returning more, which is why it is always reported at a fixed $k$.

**Precision** punishes returning irrelevant documents and nothing else. It does not care about what was missed, about order, or about grades. A system that returns one relevant document and stops scores precision $1.0$. Use precision when a false positive is the expensive failure: a short answer box with room for three documents, a notification that interrupts the user. Precision's weakness is the mirror image of recall's: it is trivially gamed by returning less. Report them together, or report the trade-off explicitly.

**Reciprocal rank** punishes a late first hit and nothing else. It does not care how many relevant documents exist, what happens after the first hit, or what the grades are. A system that returns one relevant document first and garbage after scores reciprocal rank $1.0$. Use reciprocal rank when the user needs exactly one good answer fast: a factoid question, a "did we already answer this" check.

Its weakness is that it is blind to everything after the first hit, which is why it is a poor metric for multi-hop questions that need several pieces of evidence.

**nDCG** punishes bad ordering of graded relevance and nothing else. It does not care how many relevant documents were missed beyond the effect on the ideal, and it is the only one of the four that uses grades. Use nDCG when some documents are much better than others and the order of the whole list matters: a search results page, a ranked reading list.

Its weakness is that it depends on the most choices — the gain, the discount, the cutoff — and each choice must be declared for the number to mean anything.

![Four panels: recall misses a relevant doc, precision lets junk in, reciprocal rank buries the first hit, nDCG puts the perfect doc at the bottom](../../docs/diagrams/textbook/24-four-punishments.svg)

**Figure 24.4.** Four metrics side by side, each punishing one sin: recall misses a relevant doc outside the returned set, precision lets junk in, reciprocal rank buries the first hit at rank 4, and nDCG puts the perfect doc at the bottom of the stairs.

| Metric | Punishes | Blind to | Best when |
|---|---|---|---|
| $\text{Recall}@k$ | Missing relevant documents | Order, false positives, grades | Missing something is expensive |
| $\text{Precision}@k$ | Irrelevant documents returned | Missed documents, order, grades | A false positive is expensive |
| $\text{RR}$ | A late first hit | Everything after the first hit | One good answer, fast |
| $\text{nDCG}@k$ | Bad ordering of graded relevance | Missed documents beyond the ideal | Order and grades both matter |

These four compose in a report, not in a single number: report recall and nDCG together for a RAG retriever, add reciprocal rank when the first answer matters, and add precision when the list is short. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Pick the metric that punishes the failure you cannot afford. Then report the other three anyway, because the failure you can afford today is the failure you will ship tomorrow.

The common failure is the reverse: optimizing the metric that is easiest to raise. Recall is raised by returning more documents. Reciprocal rank is raised by putting one safe document first. nDCG is raised by ordering the judged documents well and ignoring the unjudged ones. Each of these optimizations makes the number better and the system worse.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real evaluation effort.

> **Misunderstanding 1 — "A higher nDCG means a better system."** No. A higher nDCG means a better ranking against these qrels, with this gain, at this $k$, under this averaging rule. Change any of those and the comparison is void. A system can also raise its nDCG by retrieving documents the judges already liked, while missing relevant documents nobody judged. The number is conditional, and the conditions belong next to it.

> **Misunderstanding 2 — "Recall 1.0 means nothing was missed."** No. Recall $1.0$ means everything in the qrels was found. It says nothing about relevant documents that were never judged. A collection with thin judgments can give every system recall $1.0$ while all of them miss the same unjudged material. Recall measures agreement with the qrels, not completeness against the world.

> **Misunderstanding 3 — "Reciprocal rank 1.0 means the system is good."** No. Reciprocal rank $1.0$ means the first document was relevant. It says nothing about the second document, the tenth, or the documents that were never returned. A multi-hop question needs several pieces of evidence, and reciprocal rank cannot see past the first one.

> **Misunderstanding 4 — "nDCG is comparable across benchmarks."** No. Different benchmarks use different gains, different cutoffs, different qrels, and different averaging rules. An $\text{nDCG}@10$ of $0.7$ on one benchmark and $0.6$ on another says nothing about which system is better, because the two numbers measure different things that happen to share a name.

> **Misunderstanding 5 — "A good retrieval score means a good answer."** No. A good retrieval score means the evidence was ranked well. The answer is produced by a different component — the generator — and it can ignore good evidence, hallucinate over it, or combine it wrongly. Retrieval metrics and answer accuracy must be reported separately, and a RAG evaluation that reports only one of them is half an evaluation.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing a metric by hand before trusting code.

### Q1 · Beginner: recall, precision, and reciprocal rank

**Question.** The relevant set is $\{A, C\}$, the retrieved ranking is $[X, A, B]$, and the cutoff is $k = 3$. Here $A$ and $C$ are document IDs, $X$ and $B$ are irrelevant documents, and $k = 3$ means only the top three count. Compute recall, precision, and reciprocal rank.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** One of the top three documents is relevant: $A$ at rank $2$. The relevant set has $2$ members, so recall is $\frac{1}{2} = 0.5$. The top three contain $1$ relevant document out of $3$ returned, so precision is $\frac{1}{3} \approx 0.3333$. The first relevant document is at rank $2$, so reciprocal rank is $\frac{1}{2} = 0.5$.

**Answer.** Recall $0.5$, precision $\frac{1}{3} \approx 0.3333$, reciprocal rank $0.5$.

**What this teaches.** The three numbers share one fact — one hit at rank $2$ — and divide it three different ways. If you got precision wrong, you probably divided by the size of the relevant set instead of by $k$. The denominators are the whole difference between recall and precision.

</details>

### Q2 · Calculation: graded nDCG and the swap test

**Question.** The relevance grades are $b: 2$ and $c: 1$. Compute $\text{nDCG}@2$ for the ranking $[b, c]$ and for the ranking $[c, b]$. Here $b$ and $c$ are document IDs, and the grades are $2$ for $b$ and $1$ for $c$.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The gains are $2^{2} - 1 = 3$ for $b$ and $2^{1} - 1 = 1$ for $c$. For $[b, c]$: $\text{DCG}@2 = \frac{3}{\log_2 2} + \frac{1}{\log_2 3} = 3 + 0.6309 = 3.6309$. The ideal ranking is $[b, c]$ itself, so $\text{IDCG}@2 = 3.6309$ and $\text{nDCG}@2 = 1$. For $[c, b]$: $\text{DCG}@2 = \frac{1}{\log_2 2} + \frac{3}{\log_2 3} = 1 + 3 \times 0.6309 = 1 + 1.8928 = 2.8928$. The ideal is unchanged, so $\text{nDCG}@2 = \frac{2.8928}{3.6309} \approx 0.7967$.

**Answer.** $[b, c]$ scores $1$. $[c, b]$ scores about $0.7967$.

**What this teaches.** Both rankings have recall $1.0$ and reciprocal rank $1.0$. Only nDCG sees the swap, because only nDCG weighs the second position. If you got $1$ for both rankings, you probably forgot that the discount applies to the grade at each rank, not to the document's identity.

</details>

### Q3 · Coding: implement and test the metrics

**Question.** Implement `metrics(ids, relevant, k)` and add tests for the worked example plus one invalid input.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): validate the labels, collect the positive set, refuse an empty ground truth, deduplicate and truncate the ranking, look up the gains, and return recall, reciprocal rank, and nDCG. The tests in [test_lab.py](test_lab.py) check the worked example — `metrics(['a','b'],{'b':1,'c':1},2)` gives recall $0.5$, reciprocal rank $0.5$, and nDCG strictly between $0$ and $1$ — plus the perfect graded case and one invalid input: `metrics([],{},2)` must raise `ValueError`, because the ground truth is empty. Add a second invalid-input test of your own:

```python
def test_negative_grade(self):
    with self.assertRaises(ValueError):
        metrics(['a'], {'a': -1}, 1)
```

**What this teaches.** The guard clause is part of the contract, not decoration. A test that only checks correct values cannot catch an implementation that silently accepts a negative grade or divides by zero on an empty ground truth. Negative tests — tests that something *must* fail — are how you prove the guard works.

</details>

### Q4 · Intermediate: macro-average against micro-average

**Question.** Query 1 has $2$ relevant documents and the system finds both. Query 2 has $10$ relevant documents and the system finds $5$. Compute macro-recall and micro-recall, and explain which query each rule favors.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Per-query recalls are $\frac{2}{2} = 1$ and $\frac{5}{10} = 0.5$. Macro-recall averages them with equal weight: $\frac{1 + 0.5}{2} = 0.75$. Micro-recall pools the counts first: $\frac{2 + 5}{2 + 10} = \frac{7}{12} \approx 0.5833$. Verify with code by calling the lab function per query and combining the counts by hand — the lab returns per-query numbers, and the averaging is your job, not the function's.

**Answer.** Macro-recall $0.75$, micro-recall about $0.5833$.

**What this teaches.** Macro-averaging favors the small query: Query 1 contributes half the average despite having a fifth of the relevant documents. Micro-averaging favors the large query: Query 2 contributes ten of the twelve relevant documents in the pooled count. Neither is wrong; they answer different questions, and the report must say which one it is answering.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that a new retriever actually improves on the old one, rather than merely changing the numbers?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a labeled query set with qrels, a fixed cutoff $k$, a fixed gain function, and a declared empty-ground-truth policy. Run both retrievers on the same queries and compute recall, reciprocal rank, and nDCG per query, then macro-average each. Report the per-query differences, not just the averages, and slice them by query type — short queries, long queries, rare terms.

Compare the averages with a paired bootstrap over queries and report the spread of the difference, so that a difference of $0.02$ on $100$ queries is not mistaken for evidence. Separately, measure answer accuracy on the same queries with the generator fixed, because a retrieval gain that does not move answer accuracy is a ranking gain, not a system gain.

Check judgment coverage on the new system's top results: if many are unjudged, judge a sample before believing the comparison.

**Limits.** Frozen qrels establish agreement with past judgments, not truth about the collection, and pooling bias means a new system can be punished for finding relevant documents nobody judged. A toy query set establishes mechanism behavior, not production performance: latency, index size, and drift over time are all outside this experiment. State these limits in the report, alongside the results, and do not present offline numbers as evidence about a live system.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Recall asks how much relevant material was found, reciprocal rank asks how quickly the first relevant document appears, and nDCG asks how well the whole ranking orders graded relevance — and each one is blind to something the others see. The discount models attention, steep at the top and flat further down; the gain models value, with a perfect answer worth far more than a mediocre one; and the normalization models fairness, scoring every query against its own best possible ranking.

The lab deduplicates before scoring, refuses an empty ground truth, and treats unjudged documents as grade $0$ — three policies that must be declared in any report that quotes the numbers. Averages need a rule, macro or micro, and a query count, because the same two queries can give macro-recall $0.75$ and micro-recall $0.5833$.

A retrieval score is not an answer score, and a metric measures agreement with the qrels, not truth. And the defense against every one of these traps is the same: report all three metrics, per query, with the policies and the coverage stated next to them.

**Self-check.** Can you compute recall, reciprocal rank, and nDCG for a new ranking by hand, without looking at the code? Can you explain why swapping two documents changes nDCG but not recall, and why macro-recall and micro-recall disagree on the two-query example? Can you write a new test — a duplicate ID, a short ranking, a negative grade — and show it failing on an incorrect implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 24-retrieval-metrics --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into metric derivations, macro and micro averaging, and a worked counterexample where recall is $0.5$, reciprocal rank is $0.5$, and nDCG is about $0.387$.
