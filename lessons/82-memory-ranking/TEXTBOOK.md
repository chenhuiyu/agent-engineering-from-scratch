# Memory ranking: relevance, importance, and decay

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** L3 · **Suggested time:** 90–180 min with the exercises · **Prerequisites:** Lesson 81 (memory TTL), especially expiry and stale reads

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working ranker and a concrete sense of what a score really is. Second pass: Sections 5–9, then replay the experiment in Section 6 yourself and change one variable at a time. The mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the half-life will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a ranking](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the ranker](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: when does newer beat more relevant?](#chapter-section-6)
- [7. From code to geometry](#chapter-section-7)
- [8. The mathematics of exponential decay](#chapter-section-8)
- [9. The cost of ranking everything](#chapter-section-9)
- [10. Recency-only, relevance-only, weighted sum, and hard filters](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a ranking

An old memory matches well; a fresh memory matches less. Can relevance alone pick the best memory?

![Three-panel example: Choose weights — Half relevance, half recency — Importance has weight zero here. / Old memory — Relevance 1.0; recency 0.25 — Score: 0.625. / Fresh memory — Relevance 0.6; recency 1.0 — Score: 0.80, so it wins here.](../../docs/diagrams/textbook/82-mobile-example.svg)
**Figure 82.1.** Score: 0.80, so it wins here.

Imagine your agent has remembered a hundred things about a project: decisions, dates, preferences, corrections, stray remarks. A user asks, "What did we decide about the launch date?" The agent cannot hand over all hundred memories — there is no room, and most of them are irrelevant. It must choose a few. Which few?

The obvious answer is "the most relevant ones", but relevance alone gives the wrong answer here. The most relevant memory might be the decision from three months ago: "launch on March 1". A newer memory says "launch moved to April 15". The newer one is slightly less similar to the question, but it is the one that is true.

The opposite answer is "the newest ones", but recency alone gives the wrong answer too. The newest memory might be a passing remark about lunch. It is fresh and useless. What the agent needs is a way to combine the signals: how relevant a memory is, how important it is, and how old it is — into one number per memory, so that the memories can be sorted and the top few taken. That number is a score, and this chapter is about how to build one honestly.

> **Key idea.** A ranking score is a weighted sum of signals, not a single signal. Relevance says what matches, importance says what matters, and recency says what is still fresh — and the weights say how much each one counts. If you remember one sentence from this chapter, remember that one.

The rest of this chapter is the engineering that makes a weighted score safe: how the decay is defined, how the weights trade off against each other, how you tell a ranking that is working from one that is quietly dominated by a single signal, and what a score must never be allowed to do.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later section will feel mysterious.

### relevance

Relevance, written $r$, is a number in $[0, 1]$ saying how well a memory matches the current query. Here $r = 1$ means a perfect match and $r = 0$ means no match at all. In this chapter relevance is an input, supplied by the caller — a similarity score, a keyword match, a classifier output. The ranker does not compute it; it trusts it.

### importance

Importance, written $i$, is a number in $[0, 1]$ saying how much a memory matters in general, independent of any query. Here $i = 1$ means a fact the agent should almost always keep in mind — a decision, a constraint, a user's stated preference — and $i = 0$ means a passing remark. Importance is stored with the memory, not computed from the query.

### recency and decay

Recency is how fresh a memory is, measured by its age: the time since it was written. Decay turns age into a number in $(0, 1]$ with the formula $2^{-\text{age} / T}$, where $\text{age}$ is the memory's age, $T$ is the half-life from the next definition, and $2^{-x}$ is two raised to the power $-x$. A fresh memory has age 0 and decay $2^0 = 1$. An old memory has a large age and a decay near 0.

### half-life

The half-life, written $T$, is the age at which the decay factor falls to one half. In symbols, when $\text{age} = T$, the decay is $2^{-T/T} = 2^{-1} = 0.5$, where $T$ is the half-life and $0.5$ is one half. Here $T$ is a positive, finite number in the same units as age. A half-life of $T = 10$ means a memory is worth half as much on recency after 10 time units, a quarter as much after 20, and an eighth after 30.

### score and weights

The score of a memory is the weighted sum $S = w_r r + w_i i + w_t 2^{-\text{age}/T}$, where $w_r$, $w_i$, and $w_t$ are the weights for relevance, importance, and recency, $r$ is relevance, $i$ is importance, $\text{age}$ is the memory's age, and $T$ is the half-life. The weights are non-negative numbers, not all zero, and they say how much each signal counts. The ranker sorts memories by score, highest first, and returns their identifiers in that order.

Notice what is missing from these definitions. There is no mention of how relevance is computed, how importance is assigned, or what the weights should be. That is deliberate. This chapter isolates one component — the scoring and sorting — and studies it until it is boring. Relevance computation is retrieval (Lessons 09 and 22), importance assignment is a product decision, and weight tuning is an experiment (Section 12, Q4). The ranker takes all three as inputs and owns only the arithmetic.

One more distinction, because it prevents a common confusion later: **the score is a ranking device, not a truth value.** A high score means "retrieve this first", not "this is true". A revoked fact can score highly if its relevance and recency are high — and Section 10 explains why revocation must be a hard filter, not a low score. Scores order; they do not verify.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us rank two memories by hand. The half-life is $T = 10$ and the weights are $w_r = 1$, $w_i = 1$, $w_t = 1$ — equal weights, so each signal counts the same. Here $T = 10$ is the half-life and $[1, 1, 1]$ is the weight vector. Work through it slowly, because every later section refers back to this trace.

The two memories are `"old"` and `"new"`. Both have relevance $r = 1$ and importance $i = 0.5$. They differ only in age: `"old"` is 10 time units old, `"new"` is 0. The score formula is $S = w_r r + w_i i + w_t 2^{-\text{age}/T}$, where $w_r$, $w_i$, $w_t$ are the weights, $r$ is relevance, $i$ is importance, $\text{age}$ is the age, and $T$ is the half-life.

For `"old"`: the relevance term is $1 \times 1 = 1$. The importance term is $1 \times 0.5 = 0.5$. The recency term is $1 \times 2^{-10/10} = 2^{-1} = 0.5$. The score is $S_{\text{old}} = 1 + 0.5 + 0.5 = 2.0$.

For `"new"`: the relevance term is $1 \times 1 = 1$. The importance term is $1 \times 0.5 = 0.5$. The recency term is $1 \times 2^{-0/10} = 2^0 = 1$. The score is $S_{\text{new}} = 1 + 0.5 + 1 = 2.5$.

The ranker returns `["new", "old"]`: the newer memory wins, 2.5 against 2.0, on recency alone, because the other two signals are tied. The test in [test_lab.py](test_lab.py) checks exactly this — and it also checks that the same order holds with weights $[1, 1, 0]$, where the recency term is switched off entirely.

With $w_t = 0$ both scores are $1 + 0.5 + 0 = 1.5$, a tie, and the tie is broken by identifier: `"new"` comes before `"old"` alphabetically. Section 5 returns to that tie-break, because it is not the rule most people expect.

![Two memory cards: only the age differs](../../docs/diagrams/textbook/82-two-cards.svg)
**Figure 82.2.** Old and new differ only in age: the half-empty recency bar is the whole 0.5-point gap.

| Memory | $r$ | $i$ | age | Decay $2^{-\text{age}/10}$ | Score |
|---|---|---|---|---|---|
| old | 1 | 0.5 | 10 | 0.5 | 2.0 |
| new | 1 | 0.5 | 0 | 1.0 | 2.5 |

Three things in this table deserve attention.

First, **the decay factor is doing all the work**. The two memories are identical on relevance and importance, and the only difference is $2^{-10/10} = 0.5$ against $2^{0} = 1$. That 0.5 gap is the entire margin of victory. If the half-life were longer, the gap would shrink: at $T = 100$ the old memory's decay is $2^{-10/100} \approx 0.933$, and its score is $1 + 0.5 + 0.933 = 2.433$ against 2.5 — still losing, but barely. Section 6 measures exactly where the flip happens.

Second, **the score is a sum, so a strong signal can compensate for a weak one**. A memory with relevance 0.9 and age 10 scores $0.9 + 0.5 + 0.5 = 1.9$ against a memory with relevance 0.7 and age 0 scoring $0.7 + 0.5 + 1 = 2.2$ — the newer, less relevant memory wins. But raise the relevance weight and the order flips: that trade-off is the subject of Section 7, and it is the reason the weights are parameters rather than constants.

Third, **the numbers are small and the arithmetic is exact**. Every term is a product of two numbers you can see, and the sum has three terms. There is no hidden normalization, no learned parameter, no approximation. If a ranking surprises you, recompute it by hand in a minute — and you should, before blaming the data.

Now the harder version of the same run, from the deep dive. An old memory has relevance $r = 0.9$ and age 10; a new memory has relevance $r = 0.7$ and age 0. Both have importance 0.5, the half-life is $T = 10$, and the weights are $[1, 1, 1]$.

The old score is $0.9 + 0.5 + 0.5 = 1.9$. The new score is $0.7 + 0.5 + 1 = 2.2$. The new memory wins by 0.3 — recency overcame a 0.2 relevance gap. The question Section 7 answers is: how much would you have to value recency, relative to relevance, for that to stop being true?

<a name="chapter-section-4"></a>

## 4. Building the ranker

Here is the complete implementation. It is short, and you should read every line of it, because there is nothing else hiding behind it — no index, no cache, no hidden state.

```python
def rank(rows,half_life,weights):
    import math
    if not math.isfinite(half_life) or half_life<=0 or len(weights)!=3 or any(not math.isfinite(w) or w<0 for w in weights) or sum(weights)<=0:
        raise ValueError("invalid ranking settings")
    scored=[]
    for i,r,importance,age in rows:
        if not all(math.isfinite(x) for x in (r,importance,age)) or not 0<=r<=1 or not 0<=importance<=1 or age<0:raise ValueError("invalid signals")
        score=weights[0]*r+weights[1]*importance+weights[2]*2**(-age/half_life)
        scored.append((-score,i))
    return [i for _,i in sorted(scored)]
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause checks the settings before any scoring happens. `half_life` must be finite and positive: a half-life of 0 would divide by zero in the exponent, and a negative half-life would make older memories score higher, which is the opposite of decay. `weights` must have exactly 3 entries — one per signal — each finite and non-negative, and their sum must be positive, so that at least one signal counts. Anything failing these checks raises `ValueError("invalid ranking settings")` before a single row is scored.

The loop scores each row. Each row is a tuple `(i, r, importance, age)`, where `i` is the identifier returned in the output, `r` is relevance, `importance` is importance, and `age` is the age. The per-row guard checks that all three signals are finite, that $r$ and importance lie in $[0, 1]$, and that age is not negative.

Anything failing raises `ValueError("invalid signals")`. The range checks are load-bearing: a relevance of 90 on a 0–100 scale would silently dominate every other signal if it were accepted, and Section 5 shows that failure. The score itself is one line: `weights[0]*r + weights[1]*importance + weights[2]*2**(-age/half_life)`, which is the formula from Section 2 with $w_r$, $w_i$, $w_t$ as `weights[0]`, `weights[1]`, `weights[2]`, and $T$ as `half_life`. The decay uses `2**(-age/half_life)`, the exponential from the definition, computed directly — no table, no approximation.

Then comes the sort, and it deserves a slow reading: `scored.append((-score, i))` stores the negative score together with the identifier, and `sorted(scored)` sorts ascending. Negating the score turns a descending sort by score into an ascending sort by negative score, so the highest score comes first. The second element of the tuple, the identifier, is the tie-break: when two scores are equal, the identifiers decide the order, alphabetically.

That is why `rank([("b", 1, .5, 0), ("a", 1, .5, 0)], 10, [1, 1, 1])` returns `["a", "b"]` — both scores are 2.5, so the identifiers sort first, regardless of input order. The final line returns only the identifiers, in ranked order: `[i for _, i in sorted(scored)]`.

### Trying it with the Section 3 trace

Run the trace from Section 3 through the code and check that the answers match your hand computation:

```python
rows = [("old", 1, .5, 10), ("new", 1, .5, 0)]
assert rank(rows, 10, [1, 1, 1]) == ["new", "old"]
assert rank(rows, 10, [1, 1, 0]) == ["new", "old"]
```

Trace it by hand before you run it. With weights $[1, 1, 1]$ the scores are 2.0 and 2.5, so `"new"` comes first. With weights $[1, 1, 0]$ the recency term is multiplied by zero, both scores are 1.5, and the tie is broken by identifier: `"new"` before `"old"`. These assertions are the contract, written as checks — they are the first test in [test_lab.py](test_lab.py). Run them with `python scripts/check.py 82-memory-ranking --exercise`.

### What this code is not

This is not a retrieval system. Nothing here computes relevance — there is no embedding, no keyword match, no index. This is not a learning system either: the weights are supplied by the caller, not fitted to data, and nothing here tunes them. And this is not a memory store — it does not hold facts, expire them, or version them.

It takes a list of scored signals and returns an order. That spareness is the point. When you later use a real retrieval pipeline, the ranker will be one small function inside it, and its behavior will be easier to understand because you have already seen the eight lines underneath.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A ranker that only works when everything goes right is a demo. The interesting part of the design is the failure modes, because a ranker meets far more confusing inputs in production than clean ones. There are five failure modes in this chapter, and one silent danger outside the code.

**Invalid settings.** A half-life of 0, a negative half-life, a weights list with 2 entries instead of 3, a negative weight, or all-zero weights all raise `ValueError("invalid ranking settings")`. A half-life of 0 would divide by zero; a negative half-life would reward age; two weights cannot cover three signals; all-zero weights would score every memory at 0 and return them in identifier order, which looks like a ranking but is an accident.

The test checks one of these: `rank([], 0, [1, 1, 1])` must raise `ValueError`, because the half-life is 0 even though the rows list is empty — the settings are validated before any row is touched.

**Invalid signals.** A relevance of 1.5, an importance of $-0.2$, a negative age, or a non-finite signal all raise `ValueError("invalid signals")`. The range checks are the defense against the scale trap: if relevance arrived on a 0–100 scale, a value of 90 would be rejected loudly instead of silently dominating the sum. The check is per-row, so one bad row fails the whole ranking rather than being quietly dropped — a ranker that silently drops rows is a ranker that returns a partial answer without saying so.

**The scale trap.** The guard catches a relevance of 90, but it cannot catch the quieter version of the same failure: two signals that are both in $[0, 1]$ but spread differently. Suppose relevance scores cluster tightly between 0.8 and 0.9 — a spread of 0.1 — while importance spans the full range from 0 to 1.

Then importance moves the score ten times further than relevance does, and the ranking is effectively importance-first whatever the weights say. The weights multiply the signals, but the signals' own spreads multiply them first. The fix is normalization: rescale each signal to use its full range before weighting, or measure the spreads and set the weights to compensate.

**The tie-break.** When two scores are equal, the order is decided by identifier, alphabetically — not by input order, not by age, not by insertion. `rank([("b", 1, .5, 0), ("a", 1, .5, 0)], 10, [1, 1, 1])` returns `["a", "b"]` even though `"b"` was listed first. That is deterministic and reproducible, which is good, but it is also arbitrary: the identifier is a name, not a signal, and a ranking that is decided by names is a ranking that changes when you rename a memory.

If ties matter — and they do whenever the weights switch a signal off, as in Section 3 with $w_t = 0$ — say so in the contract, and consider an explicit secondary key, such as age, instead of inheriting one from the sort.

**A revoked fact can win.** Nothing in this code knows whether a fact is still true. A revoked decision with high relevance, high importance, and age 0 scores 2.5 and ranks first — ahead of the correction that revoked it, if the correction scores lower. The score is a ranking device, not a truth value, and no combination of weights can fix a revoked fact: raising the recency weight helps only if the correction is newer, and the correction is not always newer.

Revocation must be a hard filter applied before ranking, or a version policy from Lesson 25 — never a low score.

> **Common mistake.** Tuning the weights to fix a ranking that a hard filter should have fixed. If a revoked fact, a superseded decision, or an out-of-scope memory keeps winning, the problem is eligibility, not scoring. No weight vector makes an ineligible memory ineligible; it only makes it second.

**The silent danger: the weights are a guess about the future.** The weights say how much each signal counts, and they are set by a person, not derived from the data. A weight vector that is right for one workload — current events, where recency matters — is wrong for another — stable preferences, where recency is noise.

The ranker will faithfully apply whatever weights it is given, and it will never tell you they are wrong. Weights must be tuned on labeled data and re-checked when the workload changes, and Section 12, Q4 is about how to do that honestly.

<a name="chapter-section-6"></a>

## 6. The hard question: when does newer beat more relevant?

So far the argument for the weighted score has been a story about one old decision and one new correction. Stories are cheap. The honest question is where the trade-off actually flips — at which half-life, and at which weights, does the newer memory stop winning — and the answer is a number you can compute, not a feeling.

The experiment fixes the hard case from Section 3: an old memory with relevance $r = 0.9$ and age 30, and a new memory with relevance $r = 0.7$ and age 0. Both have importance 0.5, and the weights are $[1, 1, 1]$. The only variable is the half-life $T$. Each number below is a real run of the code, not a prediction.

![Old and new scores cross](../../docs/diagrams/textbook/82-crossing-curves.svg)
**Figure 82.3.** As the half-life grows, the old memory’s score climbs past the new one’s; they cross at a half-life of about 93.

| Half-life $T$ | Old score | New score | Winner |
|---:|---:|---:|---|
| 5 | 1.4156 | 2.2 | new |
| 10 | 1.5250 | 2.2 | new |
| 30 | 1.9000 | 2.2 | new |
| 93 | 2.1996 | 2.2 | new (by 0.0004) |
| 94 | 2.2015 | 2.2 | old (by 0.0015) |
| 100 | 2.2123 | 2.2 | old |

Read the table slowly, because the flip is the whole lesson.

First, **the new memory wins easily at short half-lives, and the margin shrinks as the half-life grows.** At $T = 5$ the old memory's decay is $2^{-30/5} = 2^{-6} = 0.0156$, so its score is $0.9 + 0.5 + 0.0156 = 1.4156$ against 2.2 — a gap of almost 0.8.

At $T = 30$ the decay is $2^{-30/30} = 0.5$, the old score is $0.9 + 0.5 + 0.5 = 1.9$, and the gap is 0.3. The old memory gains on recency as the half-life lengthens, because a longer half-life means age matters less.

Second, **the flip happens at a half-life of about 93 — and the arithmetic says exactly where.** The old memory wins when its score exceeds the new one: $0.9 + 0.5 + 2^{-30/T} > 0.7 + 0.5 + 1$, which simplifies to $2^{-30/T} > 0.8$. Taking logarithms base 2, $-30/T > \log_2 0.8$, and since $\log_2 0.8 \approx -0.3219$, the inequality becomes $T > 30 / 0.3219 \approx 93.2$.

The measured table agrees: at $T = 93$ the old score is 2.1996, still below 2.2 by 0.0004; at $T = 94$ it is 2.2015, above by 0.0015. The crossover is a computed number, not a tuned one, and you can recompute it for any pair of memories by hand.

Third, **the margin near the flip is microscopic, and that is a warning.** At $T = 93$ the new memory wins by 0.0004 — four ten-thousandths of a point. A relevance estimate that is off by 0.001 in either direction flips the order. A ranking decided by a margin smaller than the noise in its inputs is a ranking that is decided by noise.

If your tuned half-life lands near a flip point for the memories that matter, the ranking is fragile, and you should say so rather than reporting the order as a fact.

> **Key idea.** Every pair of memories has a flip point — a half-life, or a weight ratio, at which their order reverses. The flip point is computable from the scores, and the distance from it is a measure of how robust the ranking is. A ranking with wide margins is a decision; a ranking with hairline margins is a coin toss with extra steps.

There is one more number in this experiment that deserves a second look: the decay table for $T = 10$. Age 0 gives a decay of 1.0, age 10 gives 0.5, age 20 gives 0.25, age 30 gives 0.125, and age 60 gives $2^{-6} = 0.0156$. The decay halves every half-life, and after six half-lives it is below 2% — a memory that old contributes almost nothing on recency, whatever its relevance.

That is the sense in which the half-life is a forgetting curve: it does not delete old memories, but it stops letting them win on freshness alone.

<a name="chapter-section-7"></a>

## 7. From code to geometry

Up to now we have talked about the ranker as code. It is useful to step back and describe it as geometry, because the geometry makes the trade-offs visible — and visible trade-offs can be reasoned about.

The score is a weighted sum, and a weighted sum is a plane: for fixed weights, each memory is a point in the three-dimensional space of $(r, i, 2^{-\text{age}/T})$, and the score is the height of that point measured along the weight direction. Two memories compare by the difference of their scores, and that difference is itself a weighted sum of the differences of their signals. For the deep dive's pair — old relevance 0.9, age 10; new relevance 0.7, age 0; equal importance; half-life 10 — the difference is:

$$S_{\text{old}} - S_{\text{new}} = 0.2\, w_r - 0.5\, w_t$$

Here $S_{\text{old}}$ is the old memory's score, $S_{\text{new}}$ is the new memory's score, $w_r$ is the relevance weight, $w_t$ is the recency weight, $0.2$ is the relevance gap ($0.9 - 0.7$), and $0.5$ is the decay gap ($1 - 0.5$). The importance terms cancel, because both memories have importance 0.5.

The new memory wins exactly when this difference is negative, which is when $0.2\, w_r < 0.5\, w_t$, or $w_t > 0.4\, w_r$. Here $w_t$ is the recency weight and $w_r$ is the relevance weight. With equal weights $w_r = w_t = 1$, the inequality holds ($1 > 0.4$), and the new memory wins by $0.5 - 0.2 = 0.3$ — the 2.2 against 1.9 from Section 3.

With $w_t = 0.39$ and $w_r = 1$, the inequality fails, and the old memory wins. With $w_t = 0.41$, the new memory wins again. The flip is at $w_t = 0.4\, w_r$, exactly, and the code confirms it: `rank` with weights $[1, 1, 0.39]$ returns `["old", "new"]`, and with $[1, 1, 0.41]$ returns `["new", "old"]`.

Note the exact-equality case, because it shows a limit of the arithmetic. With weights $[1, 1, 0.4]$, the exact scores are both 1.6 — a tie — but the code returns `["new", "old"]` with floating-point scores of 1.6 and 1.5999999999999999. The tie is broken by a rounding error in the last bit, not by the mathematics. Any weight vector that lands exactly on a flip point should be moved away from it deliberately, not left to the hardware.

Now a four-memory example, to show what weight changes do to a whole ranking rather than a pair. Four memories, half-life 10:

| Memory | $r$ | $i$ | age | Score $[1,1,1]$ | Score $[2,1,1]$ | Score $[1,1,2]$ |
|---|---|---|---|---:|---:|---:|
| m1 | 0.95 | 0.9 | 40 | 1.913 | 2.862 | 1.975 |
| m2 | 0.8 | 0.6 | 2 | 2.271 | 3.071 | 3.141 |
| m3 | 0.6 | 0.95 | 1 | 2.483 | 3.083 | 3.416 |
| m4 | 0.85 | 0.5 | 12 | 1.785 | 2.635 | 2.221 |

With equal weights $[1, 1, 1]$, the order is m3, m2, m1, m4: the most important memory (m3, importance 0.95) wins despite the lowest relevance, because its recency is nearly perfect (age 1, decay $\approx 0.933$). Doubling the relevance weight to $[2, 1, 1]$ changes the scores but not the order — m3 still wins, m2 still second.

Doubling the recency weight to $[1, 1, 2]$ changes the order: m4 (age 12, decay $\approx 0.435$) overtakes m1 (age 40, decay $= 0.0625$), and the order becomes m3, m2, m4, m1. The recency weight is the only one that moves m4 past m1, because their relevance and importance are close and their ages are far apart.

Each weight moves the ranking along one axis, and the table shows which axis matters for which pair.

> **Common mistake.** Reading a score as an absolute judgment. A score of 2.2 means nothing on its own — it is high or low only relative to the other scores in the same ranking, under the same weights. Change the weights and every score changes; add a memory and every rank can change. Scores are comparable within one call to `rank` and meaningless across calls with different settings.

<a name="chapter-section-8"></a>

## 8. The mathematics of exponential decay

Everything so far has been about one ranker and one experiment. Now step back and derive the decay itself, because the derivation shows where each piece comes from — and where the guarantees stop.

Start with the requirement. A decay function must map age 0 to 1 (a fresh memory counts fully), must decrease as age grows (older counts less), and must never reach 0 (an old memory is still a memory, not a deleted one). The exponential $2^{-\text{age}/T}$ satisfies all three, where $\text{age}$ is the memory's age and $T$ is the half-life.

At age 0 it is $2^0 = 1$. As age grows it falls, halving every time the age grows by $T$. And it approaches 0 but never reaches it: $2^{-x} > 0$ for every finite $x$. The half-life is the parameter that sets the speed: it is the age at which the value halves, $2^{-T/T} = 0.5$.

Why exponential rather than linear? A linear decay, $1 - \text{age}/(2T)$, would reach 0 at age $2T$ and go negative after that — an old memory would count against itself, which is nonsense. A linear decay capped at 0 would create a cliff: memories just below the cap count fully, memories just above count nothing, and a one-second difference in age would flip a memory from counted to ignored.

The exponential has no cliff and no zero: it fades smoothly, and the fade is scale-free — the ratio between the decay at age $a$ and the decay at age $a + T$ is always $0.5$, whatever $a$ is. That scale-free property is what makes the half-life a single number that describes the whole curve: knowing the decay at one age tells you the decay at every age, by halving or doubling per half-life.

The sensitivity of the score to age is also computable, and it matters for the flip points in Section 6. The derivative of the recency term with respect to age is:

$$\frac{d}{d\text{age}} w_t 2^{-\text{age}/T} = -w_t \frac{\ln 2}{T} 2^{-\text{age}/T}$$

Here $w_t$ is the recency weight, $T$ is the half-life, $\text{age}$ is the memory's age, and $\ln 2 \approx 0.693$ is the natural logarithm of 2. The minus sign says the term falls as age grows, which is the direction of decay. The factor $2^{-\text{age}/T}$ says the fall is fastest when the memory is fresh and slowest when it is old: at age 0 with $w_t = 1$ and $T = 10$, the slope is $-\frac{0.693}{10} \times 1 \approx -0.069$ per time unit, so one more unit of age costs about 0.069 of score; at age 30 the slope is $-0.069 \times 0.125 \approx -0.0087$, so one more unit costs less than a hundredth.

A fresh memory loses score quickly; an old memory has almost nothing left to lose. That is why the flip in Section 6 happens where it does: the old memory's score is still climbing steeply with the half-life at $T = 30$, and nearly flat by $T = 100$.

![Exponential decay vs a straight line](../../docs/diagrams/textbook/82-decay-halving.svg)
**Figure 82.4.** Exponential decay halves every half-life and never reaches zero; a straight line hits zero at 2T and then goes negative.

The honest summary of the mathematics is one paragraph: the score is the weighted sum $S = w_r r + w_i i + w_t 2^{-\text{age}/T}$, the decay halves every half-life and never reaches zero, the flip between two memories is a computable inequality in the weights or the half-life, and the sensitivity of the score to age is greatest when the memory is fresh. Everything else is engineering around this core, and Section 9 lists the largest gap.

<a name="chapter-section-9"></a>

## 9. The cost of ranking everything

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what ranking costs when there is a lot to rank — and what goes stale while you are ranking it.

Look again at the code. Every call to `rank` scores every row and sorts all of them: scoring is $O(n)$ work for $n$ rows, and sorting is $O(n \log n)$, where $n$ is the number of rows. For a hundred memories that is nothing. For ten thousand it is measurable: ranking 10,000 rows with this code takes about 19.4 milliseconds per call, measured on this machine as the mean of 20 runs, while ranking 100 rows takes about 0.157 milliseconds.

The cost grows faster than the row count, because the sort dominates — and it is paid on every query, even when the top few results barely change between queries.

Now scale that up. An agent that retrieves on every turn, with a memory of 10,000 facts, pays about 19 milliseconds per retrieval just to rank — before any relevance computation, before any model call. The fix is not in this chapter's code — it is an index, a pre-filter, or a top- $k$ selection that avoids the full sort. What this chapter's code guarantees is only that the ranking itself is correct, not that it is cheap at scale.

Second, **the scores go stale while you hold them.** Age is time since the write, and time passes: a ranking computed now is wrong in an hour, because every memory is an hour older and every decay factor has fallen. The order can flip without any new write, purely because the clock moved.

A cached ranking is a snapshot with an expiry date of its own: with $T = 10$, an hour is six half-lives, and every decay factor has fallen below 2%. Cache the ranking, and cache the time it was computed.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-row cost, repeated across many rows, becomes a structural problem. The response is also the same in both cases: do not just try harder. Change the structure — rank less, cache carefully, filter before scoring. That is what retrieval engineering is.

<a name="chapter-section-10"></a>

## 10. Recency-only, relevance-only, weighted sum, and hard filters

Four mechanisms sit on the same spectrum, and choosing between them is easier once you have seen the weighted score working. They differ in one thing: how many signals the order is allowed to use.

**Recency-only** sorts by age, newest first. It is simple, it is the default of every activity feed, and it is correct exactly when freshness is all that matters. Its weakness is the one from Section 1: the newest memory can be a passing remark about lunch, and it will outrank a decision from last week. Use it for timelines and feeds, and nowhere else.

**Relevance-only** sorts by similarity to the query. It is the default of every search box, and it is correct exactly when the query is all that matters. Its weakness is also from Section 1: the most relevant memory can be a superseded decision, and it will outrank the correction that replaced it. The deep dive's example is the case: old relevance 0.9 against new relevance 0.7, and relevance-only returns the old decision. Use it when facts do not change — and never for agent memory, where facts change constantly.

**Weighted sum** combines relevance, importance, and recency into one score, which is this chapter's mechanism. It lets a newer memory overcome a relevance gap — the 0.3 margin in Section 3 — and lets an important memory overcome a relevance gap, as m3 did in Section 7. Its weakness is the one from Section 5: the weights are a guess, the signals' spreads multiply them first, and no weight vector can express "never retrieve this".

Use it when all three signals matter and the weights have been tuned on labeled data, which is most agent retrieval once the memory grows past a handful of facts.

**Hard filters** do not score at all: they remove memories from consideration before ranking — revoked facts, superseded decisions, out-of-scope memories, facts whose TTL has expired. A filter is a yes-or-no decision, and it is the only mechanism that can express "never retrieve this". Its weakness is that it needs a reliable signal to filter on: a revocation flag, a version number, a scope tag. Use it for eligibility — everything Section 5's revoked fact needs — and let the weighted sum order whatever survives.

These four compose: filter first, then rank the survivors with a weighted sum, and use recency-only or relevance-only only inside a filtered set where the other signals are known to be irrelevant. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with a hard filter for eligibility, then a weighted sum for order. Add a signal to the sum only when you have measured that it changes the order for the better. Never tune weights to fix a ranking that a filter should have fixed.

The common failure is the reverse: running relevance-only retrieval on agent memory because the search tutorial used it, and discovering the staleness from a user asking why the agent reported a decision that was reversed three months ago.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real retrieval quality.

> **Misunderstanding 1 — "The highest score is the truest memory."** No. A score says "retrieve this first", not "this is true". A revoked fact with high relevance, high importance, and age 0 scores 2.5 and ranks first. Scores order; they do not verify.

> **Misunderstanding 2 — "A longer half-life is always safer."** No. A longer half-life means age matters less, so old memories keep winning on relevance alone. Section 6 measured the flip at a half-life of about 93: past it, the old memory wins. A half-life is a choice about how fast the past should fade, not a safety margin.

> **Misunderstanding 3 — "Equal weights mean equal influence."** No. The weights multiply the signals, but the signals' own spreads multiply them first. If relevance spans 0.1 and importance spans 1.0, importance moves the score ten times further than relevance does, whatever the weights say. Equal weights are equal only after normalization.

> **Misunderstanding 4 — "A tie is harmless."** No. A tie is decided by identifier, alphabetically — a name, not a signal. The ranking changes when you rename a memory, and with weights $[1, 1, 0]$ the Section 3 pair ties at 1.5 and is ordered by name alone. Ties deserve an explicit secondary key.

> **Misunderstanding 5 — "Ranking is cheap, so rank everything."** No. Ranking 10,000 rows costs about 19.4 milliseconds per call, and the scores go stale as the clock moves. A cached ranking is a snapshot with an expiry date, and a full re-sort on every turn is work spent re-ordering a list that mostly did not change.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing a score by hand before trusting it.

### Q1 · Beginner: compute two scores

**Question.** Half-life $T = 10$, weights $[1, 1, 1]$. Memory `"old"` has relevance 1, importance 0.5, age 10. Memory `"new"` has relevance 1, importance 0.5, age 0. Compute both scores and the ranking. Here $T = 10$ is the half-life and $[1, 1, 1]$ is the weight vector.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The score is $S = w_r r + w_i i + w_t 2^{-\text{age}/T}$. For `"old"`: $1 \times 1 + 1 \times 0.5 + 1 \times 2^{-10/10} = 1 + 0.5 + 0.5 = 2.0$. For `"new"`: $1 \times 1 + 1 \times 0.5 + 1 \times 2^{0} = 1 + 0.5 + 1 = 2.5$. The new memory wins by 0.5, on recency alone.

**Answer.** Old scores 2.0, new scores 2.5, ranking `["new", "old"]`.

**What this teaches.** The decay factor is the only difference between the two memories, and the whole margin comes from it. If you got 2.5 for both, you forgot the decay term; if you got 1.5 for both, you set the recency weight to zero. Recompute term by term before doubting the code.

</details>

### Q2 · Calculation: the crossover weight

**Question.** Old memory: relevance 0.9, age 10. New memory: relevance 0.7, age 0. Both have importance 0.5, half-life 10. For which recency weights does the new memory win, relative to a relevance weight of 1? Here $w_r$ is the relevance weight and $w_t$ is the recency weight.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The score difference is $S_{\text{old}} - S_{\text{new}} = 0.2\, w_r - 0.5\, w_t$, where $0.2$ is the relevance gap ($0.9 - 0.7$) and $0.5$ is the decay gap ($1 - 0.5$). The importance terms cancel. The new memory wins when the difference is negative: $0.2\, w_r < 0.5\, w_t$, or $w_t > 0.4\, w_r$.

With $w_r = 1$, that is $w_t > 0.4$. Verify with code: `rank` with weights $[1, 1, 0.39]$ returns `["old", "new"]`, and with $[1, 1, 0.41]$ returns `["new", "old"]`. At exactly $w_t = 0.4$ the exact scores tie at 1.6, and the code's floating-point scores (1.6 against 1.5999999999999999) break the tie by rounding error — a reminder not to tune weights onto a flip point.

**Answer.** The new memory wins exactly when $w_t > 0.4\, w_r$.

**What this teaches.** The flip point is a computable inequality, not a tuned constant. Derive it from the score difference before running the code.

</details>

### Q3 · Coding: implement and test the guards

**Question.** Implement `rank` in [exercise.py](exercise.py) and add tests for an invalid half-life and an out-of-range relevance.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): validate the settings (half-life positive and finite, exactly 3 non-negative weights summing to more than 0), validate each row (finite signals, relevance and importance in $[0, 1]$, non-negative age), score with the weighted sum, and sort by negative score with the identifier as tie-break. The tests in [test_lab.py](test_lab.py) check the recency order and the zero half-life. Add tests of your own for the two guards:

```python
def test_bad_half_life(self):
    with self.assertRaises(ValueError):
        rank([("a", 1, .5, 0)], -5, [1, 1, 1])

def test_bad_relevance(self):
    with self.assertRaises(ValueError):
        rank([("a", 1.5, .5, 0)], 10, [1, 1, 1])
```

Trace the first: the half-life is negative, so the settings guard raises before any row is scored. Trace the second: the relevance is 1.5, outside $[0, 1]$, so the per-row guard raises. Both tests prove the guard runs before the operation — a guard that runs after scoring has already let a bad value into the sum.

**What this teaches.** Negative tests — tests that something must fail — are how you prove the guard works. A test that only checks correct rankings cannot catch an implementation that silently accepts a relevance of 90 on a 0–100 scale.

</details>

### Q4 · Intermediate: tune the half-life on labeled data

**Question.** You have labeled retrieval queries: some need current facts, some need historical facts, some need stable preferences. How do you choose the half-life and the weights, and how do you know the choice is not overfit?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Split the labeled queries into a dev set and a frozen test set before touching any number. On the dev set, sweep the half-life over a grid — 5, 10, 30, 100, for example — and sweep the weights, and for each setting measure top- $k$ recall separately for the three query types: current, historical, and stable-preference.

A half-life that is right for current facts (short, so old facts fade) is wrong for historical facts (long, so old facts survive), and the per-type numbers will show that directly: the current-fact recall rises as the half-life shortens, while the historical-fact recall falls. Choose the setting that balances the three, not the one that maximizes the average — an average hides a type that is failing.

Then evaluate the chosen setting once on the frozen test set and report those numbers. If the test numbers are much worse than the dev numbers, the setting was overfit to the dev set, and you should say so rather than reporting the dev numbers as results.

**Reference design.** Ablate each signal: set each weight to zero in turn and measure the change per query type. A signal whose removal changes nothing is a signal the ranking does not need. Include future timestamps and incomparable score scales (relevance on 0–100 must be normalized before it reaches the ranker). Report the sweep grid, the per-type recall, and the chosen setting together, so that the choice is reproducible.

**What this teaches.** Weights and half-lives are fitted, not derived, and a fitted number without a frozen test set is a guess with extra steps. The per-type breakdown is the diagnostic: it shows which query type each setting sacrifices.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that weighted ranking actually helps, rather than merely changing the order?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a labeled retrieval set: queries that need current facts, historical facts, and stable preferences, with the correct memories marked. Run three rankers against the same set, the same relevance scores, and the same half-life: relevance-only ($w = [1, 0, 0]$), recency-only ($w = [0, 0, 1]$), and the weighted sum ($w = [1, 1, 1]$).

Report top- $k$ recall separately for each query type, plus the stale retrieval rate — how often the top result is a superseded fact — and the downstream use: whether the agent's answer actually used the retrieved memory correctly. The weighted sum should beat relevance-only on current-fact queries and beat recency-only on stable-preference queries; if it does not, the weights are not doing the job you think they are doing, and you should say so in the report rather than assuming the textbook is right.

**Limits.** A frozen labeled set establishes mechanism behavior, not production performance. It has no changing relevance scores, no new memories arriving between queries, no user feedback, and no real cost for a wrong retrieval. A real agent memory has all four, and any of them can dominate the effect of the weights. State these limits in the report, alongside the results, and do not present labeled-set numbers as evidence about a deployed system.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A ranking score is a weighted sum of signals, not a single signal: relevance says what matches, importance says what matters, and recency — the decay $2^{-\text{age}/T}$ — says what is still fresh. The decay halves every half-life and never reaches zero, so old memories fade smoothly instead of falling off a cliff.

Every pair of memories has a computable flip point — a half-life of about 93 in Section 6, a weight ratio of $w_t > 0.4\, w_r$ in Section 7 — and the distance from it measures how robust the ranking is. Scores order; they do not verify: a revoked fact can score 2.5 and rank first, so eligibility must be a hard filter before ranking.

And ranking costs $O(n \log n)$ per query — about 19.4 milliseconds for 10,000 rows — while the scores themselves go stale as the clock moves, so a cached ranking is a snapshot with an expiry date of its own.

**Self-check.** Can you explain the score $S = w_r r + w_i i + w_t 2^{-\text{age}/T}$ without naming the code? Can you compute the flip half-life for an old memory with relevance 0.9 and age 30 against a new memory with relevance 0.7 and age 0, and say what changes if the weights move? Can you write a new assertion, add it to the tests, and show it failing on an incorrect implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 82-memory-ranking --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into multi-signal retrieval and temporal decay. Lesson 83 turns from ranking memories to covering evidence — the point where ordering stops being enough.
