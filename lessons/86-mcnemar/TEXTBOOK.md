# Paired binary testing: exact McNemar

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 33, paired evals, especially the idea that the same cases judged twice carry more information than two separate samples

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have built a paired table by hand and in code, and you will know exactly which cells the test reads and which it ignores. Second pass: Sections 5–9, then re-run the worked example with your own tables and change one cell at a time.

The mathematics in Section 8 is the reason the engineering in Sections 6 and 7 exists. Read them in that order and the formulas will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs the same cases twice](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the test](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: same delta, different evidence](#chapter-section-6)
- [7. From a p-value to a decision](#chapter-section-7)
- [8. The mathematics of the exact test](#chapter-section-8)
- [9. The cost of counting exactly](#chapter-section-9)
- [10. Paired, unpaired, bootstrap](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs the same cases twice

On 20 shared cases, the new model gets four more right. Is that enough to rule out chance?

![Three-panel example: Set aside agreements — 14 paired outcomes agree — Both correct or wrong tells no difference. / Count only flips — Old only: 1; new only: 5 — Test a fair split among these six pairs. / Run the exact test — Two-sided p ≈ 0.219 — Not significant at the 0.05 threshold.](../../docs/diagrams/textbook/86-mobile-example.svg)
**Figure 86.1.** Not significant at the 0.05 threshold.

Imagine you ship a new version of your support agent. The old version answered 90 out of 100 test questions correctly. The new version answers 96 out of 100. Six points better — is that real, or is it luck? Your first instinct might be to treat the two scores as two separate samples and run a two-proportion test. That instinct is wrong, and the reason is the structure of the data: the two versions answered the *same* hundred questions.

When the same cases are judged twice, the two scores are not independent. Most questions are easy for both versions or hard for both; only a few are decided differently. Those few — the questions where the versions disagree — are the entire evidence about which version is better. The ninety questions they both got right and the two they both got wrong say nothing about the difference, because they are the same on both sides.

A test that ignores the pairing throws away the structure and answers a different question from the one you asked.

The fix is not a bigger test set. The fix is a test that reads the pairing: count the disagreements in each direction, and ask whether the split between them looks like a fair coin. That is what this chapter builds, in eight lines of code and one worked table you can check by hand.

> **Key idea.** When two systems are judged on the same cases, only the disagreements carry evidence about the difference. The agreements cancel out. A paired test conditions on the disagreements and asks whether they split evenly.

That is the whole idea. The rest of this chapter is the measurement that makes it checkable: how to build the paired table, how to compute the exact p-value from it, and how to tell a real improvement from a difference that the disagreements cannot support.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, any code, or any p-value, there are five words. Learn them properly and the rest of the chapter is variations on a theme. Rush past them and every later section will feel mysterious.

### paired outcomes

Paired outcomes are two binary results on the same case: the old system's answer and the new system's answer to the same question. Here each case contributes one pair $(x, y)$, where $x$ is whether the old system was correct and $y$ is whether the new system was correct.

### contingency cells

The four cells of the paired table count the four possible pairs: $a$ counts cases both systems got right, $b$ counts cases only the old system got right, $c$ counts cases only the new system got right, and $d$ counts cases both got wrong. The total is $N = a + b + c + d$.

### discordant pairs

Discordant pairs are the cases where the systems disagree: the $b$ old-only successes plus the $c$ new-only successes, $n = b + c$. These are the only cases the paired test reads. The concordant pairs, $a$ and $d$, never enter the computation.

### marginal difference

The marginal difference, or delta, is the difference in overall success rates: $\delta = (c - b)/N$, where $c$ is the new-only count, $b$ is the old-only count, and $N$ is the total number of cases. It is the effect size — how much better the new system is, in proportion of cases.

### exact two-sided p-value

The exact two-sided p-value is the probability, under the null hypothesis that the two systems are equally good, of a disagreement split at least as lopsided as the one observed. Here "at least as lopsided" means a smaller count on the losing side, and the probability comes from the binomial distribution, not from a normal approximation.

Notice what is missing from these definitions. There is no mention of a particular model, a particular dataset, or a particular training procedure. That is deliberate. A paired test is a property of a table of pairs, not of a model architecture. You can compute all of it with a hundred pairs and a pocket calculator. That is exactly what this chapter does.

Two distinctions prevent the most common confusions later. First, **the effect and the evidence are different numbers**. The delta $\delta = (c - b)/N$ says how much better the new system is. The p-value says how strongly the disagreements support that the difference is real. A large delta with few disagreements is weak evidence; a small delta with many disagreements can be strong evidence.

Second, **"not significant" is not "equal."** A p-value of 1.0 with zero disagreements means the data contain no information about a difference at all — not that the systems are proven equal. Absence of evidence is not evidence of absence, and this chapter's code returns exactly 1.0 in that case, which is the honest answer to the wrong question.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a single tiny table go through the whole test. One hundred questions, judged by both versions:

| | New correct | New incorrect | Row total |
|---|---|---|---:|
| **Old correct** | $a = 88$ | $b = 2$ | 90 |
| **Old incorrect** | $c = 8$ | $d = 2$ | 10 |
| **Column total** | 96 | 4 | $N = 100$ |

Read the table slowly, because every later section refers back to it. The old system got 90 right: the 88 both got right plus the 2 only it got right. The new system got 96 right: the same 88 plus the 8 only it got right. The marginal difference is $\delta = (8 - 2)/100 = 0.06$ — six points better, the headline number from Section 1.

Now the disagreements: $b = 2$ old-only successes and $c = 8$ new-only successes, $n = b + c = 10$ discordant pairs. The other ninety cases — the 88 both right and the 2 both wrong — drop out of the test entirely. Run the code and it returns exactly what the hand computation gives:

```python
from solution import mcnemar
old = [True]*88 + [True]*2 + [False]*8 + [False]*2
new = [True]*88 + [False]*2 + [True]*8 + [False]*2
mcnemar(old, new)
# (2, 8, 0.109375)
```

The return value is the triple $(b, c, p)$: 2 old-only, 8 new-only, and an exact two-sided p-value of 0.109375. At the conventional 0.05 threshold, that is not significant. Six points better, on a hundred questions, with only ten disagreements — and the disagreements cannot rule out luck. Section 8 derives the 0.109375 from the binomial distribution; for now, hold the shape of the result: the delta is 0.06, the evidence is weak, and the two facts live side by side without contradicting each other.

Three things in this table deserve attention.

First, **the concordant cells never matter**. Change $a$ from 88 to 8 and $d$ from 2 to 82 — keeping $b = 2$ and $c = 8$ — and the p-value is still 0.109375, because the test conditions on $n = 10$ and reads only the split within it. The delta changes, since $N$ is still 100 but the marginals move, yet the p-value does not.

That is the signature of a conditional test, and it is the first thing to check when you suspect a test is reading the wrong cells.

Second, **the test is symmetric in the wrong way to be fooled by direction**. If the split were reversed — $b = 8$, $c = 2$ — the p-value would be identical, 0.109375, because the test asks about lopsidedness, not about which side won. The direction lives in the delta and in the sign of $c - b$, never in the p-value alone. A p-value without a delta is a verdict without a direction.

Third, **zero disagreements is p-value 1.0, and it means nothing**. The test in [test_lab.py](test_lab.py) asserts `mcnemar([True], [True]) == (0, 0, 1.0)`: one case, both right, no disagreements, p-value exactly 1.0. That 1.0 does not prove the systems are equal. It says the data contain no disagreements to judge by. If your dashboard reports "p = 1.0, systems equivalent," it is lying to its operators. Section 5 returns to why that distinction matters in production.

![2x2 paired table: the test reads only the off-diagonal cells](../../docs/diagrams/textbook/86-paired-table.svg)

**Figure 86.2.** Only the disagreements count: the test reads the off-diagonal cells (b = 2, c = 8) and ignores the diagonal (88 both right, 2 both wrong).

<a name="chapter-section-4"></a>

## 4. Building the test

Here is the complete test. It is eight lines long, and you should read every one of them, because there is nothing else hiding behind it — no framework, no hidden state, no magic.

```python
def mcnemar(old,new):
    import math
    if not old or len(old)!=len(new) or any(type(x) is not bool for x in [*old,*new]):raise ValueError("invalid paired outcomes")
    b=sum(x and not y for x,y in zip(old,new));c=sum(y and not x for x,y in zip(old,new));n=b+c
    if n>10000:raise ValueError("teaching limit")
    if not n:return b,c,1.
    tail=sum(math.comb(n,i) for i in range(min(b,c)+1))
    return b,c,min(1.,(2*tail)/(2**n))
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause, `if not old or len(old)!=len(new) or any(type(x) is not bool for x in [*old,*new])`, rejects three things at once: an empty input, two lists of different lengths, and any element that is not a boolean. The pairing is the point of the chapter, so a length mismatch is not a minor error — it means the pairs do not exist.

And the strict boolean check matters for the same reason as in Lesson 45: in Python, `1 == True`, so a plain truthiness check would accept the integer 1 as an outcome. This check does not. A paired test that accepts integers as booleans will silently score mislabeled data, and the p-value will look like evidence.

`b=sum(x and not y for x,y in zip(old,new));c=sum(y and not x for x,y in zip(old,new));n=b+c` counts the two discordant cells. Here `x and not y` is `True` exactly for old-only successes, and `y and not x` exactly for new-only successes; summing booleans counts them. The concordant cells $a$ and $d$ are never counted at all — there is no variable for them, no line that reads them.

The code embodies the Section 2 definition: the test reads only the disagreements. `n = b + c` is the number of discordant pairs, the only sample size the test knows.

`if n>10000:raise ValueError("teaching limit")` is a deliberate teaching boundary. The exact computation sums binomial coefficients, and beyond ten thousand discordant pairs the numbers become enormous — $2^{10000}$ has over three thousand digits — and slow. Production code would switch to a normal approximation or a log-scale computation past that point.

This chapter refuses to do that silently: it raises, so that a caller who needs a large- $n$ answer knows the teaching implementation is not the tool for it. A limit that raises is honest; a limit that silently approximates is a different test wearing the same name.

`if not n:return b,c,1.` handles the zero-disagreement case. When $b = c = 0$, the function returns a p-value of exactly 1.0 — not an exception, not a missing value. The reasoning is the Section 3 point: with no disagreements, the data contain no evidence against the null, so the p-value is 1. Read it as "no information," never as "proven equal."

`tail=sum(math.comb(n,i) for i in range(min(b,c)+1))` is the heart of the exact test. Under the null hypothesis, each discordant pair is equally likely to favor the old system or the new one — a fair coin — so the count on the smaller side follows a binomial distribution with $n$ trials and probability 0.5.

The tail sums the probabilities of the outcomes at least as extreme as the one observed: all the counts from 0 up to $\min(b, c)$. For the worked example, $\min(b, c) = 2$ and $n = 10$, so the tail is $\binom{10}{0} + \binom{10}{1} + \binom{10}{2} = 1 + 10 + 45 = 56$.

Each term is a binomial coefficient, counted by `math.comb`, which computes exact integers — no floating-point approximation anywhere in the tail.

The return line, `return b,c,min(1.,(2*tail)/(2**n))`, doubles the one-sided tail and caps it at 1. The doubling is what makes the test two-sided: a split as lopsided as 2-versus-8 could have gone either way, so the p-value counts both tails. The cap matters at the boundary: when the smaller side is exactly half the discordant pairs, the doubled tail can exceed 1, and a p-value above 1 is meaningless. For the worked example: $2 \times 56 / 2^{10} = 112/1024 = 0.109375$, exactly the value the code returns.

### Trying it with the test cases

Run the function on the three cases from [test_lab.py](test_lab.py) and check every number against the hand computation:

```python
from solution import mcnemar
assert mcnemar([False]*4, [True]*4) == (0, 4, .125)
assert mcnemar([True], [True]) == (0, 0, 1.)
assert mcnemar([True, False], [False, True]) == (1, 1, 1.)
```

Trace the first assertion by hand before you run it. Four pairs, all old-incorrect and new-correct: $b = 0$, $c = 4$, $n = 4$. The tail is $\binom{4}{0} = 1$, so the p-value is $2 \times 1 / 2^4 = 2/16 = 0.125$. Four disagreements, all in one direction, and the p-value is still 0.125 — above 0.05.

That is the smallest possible p-value with four discordant pairs, and it is not significant. Section 8 shows that six discordant pairs, all in one direction, is the minimum that can reach significance at 0.05. The third assertion is the perfectly balanced case: $b = 1$, $c = 1$, the tail is $\binom{2}{0} + \binom{2}{1} = 3$, and $2 \times 3 / 4 = 1.5$, capped to 1.0.

A perfectly even split is the least surprising outcome possible, and the cap turns an impossible 1.5 into the honest 1.0.

The assertions are not decoration. They are the contract, written as checks. Run them with `python scripts/check.py 86-mcnemar --exercise` after implementing [exercise.py](exercise.py).

### What this code is not

This is not a test of practical importance. Nothing here asks whether a delta of 0.06 matters for the product; the p-value answers a question about luck, not about usefulness, and Section 7 says how to ask the usefulness question separately. This is not a cluster-aware test either; it assumes the pairs are independent, and clustered cases — many questions from one user, one conversation, one document — violate that assumption.

And this is not a large-sample implementation — the teaching limit at $n > 10000$ says so explicitly, and the right response to hitting it is a different computation, not a quieter one.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A test that only works when everything goes right is a demo. The interesting part of the design is the failure exits, because an evaluation meets far more confusing inputs in production than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**Invalid inputs.** An empty input, two lists of different lengths, a non-boolean element — all raise `ValueError` before any counting. The test in [test_lab.py](test_lab.py) checks the empty case: `mcnemar([], [])` raises. The guard clause exists so that a broken caller fails loudly at the test, instead of quietly reporting a p-value computed from unpaired data.

**Zero discordant pairs.** When $n = 0$, the function returns a p-value of 1.0. The silent danger is what a caller does with that 1.0. If a dashboard reads it as "systems equivalent," then a comparison with no disagreements — perhaps because the test set was too small, or because both systems failed identically — is reported as proven equality.

Any code that consumes this function must report "no disagreements, no information" alongside the 1.0, or the number will be misread. If your report cannot express "no information," that is a reporting bug, not a reason to substitute a conclusion.

**An unpaired test on paired data.** The most expensive mistake in this chapter is not a code error but a choice error: running an unpaired two-proportion test on paired outcomes. Section 6 works out a case where the two tests disagree — the paired exact p-value is about 0.041 while the unpaired z-test gives about 0.155 — and the unpaired number is the wrong one, because it treats the two scores as independent samples and dilutes the evidence with the concordant pairs. Choosing the test is part of the analysis, and no function can choose it for you.

**Clustered pairs.** The exact test assumes the pairs are independent. If many pairs come from one user, one conversation, or one document, they share whatever makes that cluster easy or hard, and the effective sample size is smaller than $n$. The p-value will be too small — too confident — because it counts correlated evidence as if it were independent. The deep dive's layered experiment adds user clusters and shows why a cluster-aware test is required; the fix is a different test, not a larger $n$.

> **Common mistake.** Reading the p-value as the probability that the null hypothesis is true. A p-value of 0.109 does not mean "there is a 10.9% chance the systems are equal." It means: if the systems were equal, a split at least this lopsided would occur about 10.9% of the time. The p-value is a probability about the data under an assumption, not a probability about the assumption. Confusing the two is the single most common statistical error in evaluation reports, and it survives because the wrong reading sounds so natural.

**The silent danger: the delta is never reported.** Nothing in this chapter's code computes $\delta = (c - b)/N$ — the function returns $b$, $c$, and $p$, and the caller must derive the effect size. If a report quotes the p-value without the delta, the reader knows whether the difference cleared a threshold and nothing about how large it was.

A p-value of 0.001 on a delta of 0.001 is a precisely measured irrelevance. Always report the delta, the discordant counts, and a confidence interval alongside the p-value. Section 7 gives the interval.

<a name="chapter-section-6"></a>

## 6. The hard question: same delta, different evidence

So far the delta and the p-value have moved together in the examples. Now let us separate them, because the separation is the whole point of the paired test: the same effect size can carry very different amounts of evidence, depending on how many disagreements support it.

Take the worked example's delta, 0.06, and hold it fixed while changing the discordance. With $b = 2$ and $c = 8$ on $N = 100$, the exact p-value is 0.109375 — not significant. Now take $b = 20$ and $c = 26$ on the same $N = 100$: the delta is still $(26 - 20)/100 = 0.06$, exactly the same effect, but there are 46 discordant pairs instead of 10. Run the code:

```python
old2 = [True]*54 + [True]*20 + [False]*26
new2 = [True]*54 + [False]*20 + [True]*26
mcnemar(old2, new2)
# (20, 26, 0.4613911821367651)
```

The p-value is about 0.461 — much weaker evidence, for the identical delta. More disagreements, and the split between them is closer to even: 20 against 26 is a far more ordinary outcome for a fair coin than 2 against 8. The intuition that "more data means stronger evidence" is true only when the additional data supports the same conclusion.

Here the additional disagreements mostly agree with each other in the wrong proportions, and the evidence dilutes. The delta is the effect. The p-value is the evidence. They are different numbers, and this is the pair of tables that proves it.

Now the reverse direction, and the more practically important one. Take a table with $a = 45$, $b = 5$, $c = 15$, $d = 35$ on $N = 100$: the delta is $(15 - 5)/100 = 0.10$, and the paired exact p-value is:

```python
old3 = [True]*45 + [True]*5 + [False]*15 + [False]*35
new3 = [True]*45 + [False]*5 + [True]*15 + [False]*35
mcnemar(old3, new3)
# (5, 15, 0.04138946533203125)
```

About 0.041 — significant at 0.05. Now run the unpaired two-proportion z-test on the same marginals: the old system scored 50/100, the new one 60/100, the pooled proportion is 0.55, the standard error is $\sqrt{0.55 \times 0.45 \times 2/100} \approx 0.0704$, the z-statistic is $0.10/0.0704 \approx 1.42$, and the two-sided p-value is about 0.155 — not significant.

Same data, same delta, two different verdicts. The unpaired test is wrong here, because it treats the two scores as independent samples: it lets the 80 concordant pairs dilute the evidence, as if the 45 questions both got right and the 35 both got wrong were fresh information about the difference.

They are not. They cancel out, and only the 20 disagreements speak. When the pairing is real, the paired test is the one that hears them.

> **Key idea.** The delta measures the effect; the p-value measures the evidence; the pairing decides which cases count. A large delta with few disagreements is weak evidence, and an unpaired test on paired data is not a conservative choice — it is the wrong test, and it can miss a real improvement that the paired test catches.

This is why the chapter insists on reporting $b$, $c$, and $N$ alongside the p-value. A reader who sees "p = 0.041" without the discordant counts cannot tell whether the evidence came from 20 disagreements or 200, and cannot tell whether the delta was 0.10 or 0.01. The counts are the diagnosis; the p-value is only the summary.

![Two balance scales: 2 vs 8 and 20 vs 26](../../docs/diagrams/textbook/86-equal-delta.svg)

**Figure 86.3.** Both scales tip by the same proportion — delta 0.06 in each — but 10 disagreements give p = 0.109 while 46 give p = 0.461: equal effect, unequal evidence.

<a name="chapter-section-7"></a>

## 7. From a p-value to a decision

You have a delta, a p-value, and two counts. How do you actually decide whether to ship the new system — and how do you report the result honestly? There are four steps, and the order matters.

**Step 1: predefine the minimum meaningful effect.** Before looking at any p-value, write down the smallest delta that would matter for the product: 0.02, 0.05, 0.10. If the observed delta is smaller than that, the result is not useful no matter how small the p-value is. A p-value of 0.001 on a delta of 0.001 is a precisely measured irrelevance, and shipping on it is a decision made by a threshold rather than by a judgment.

**Step 2: report the delta with an interval, not just the p-value.** The p-value says whether the split is surprising under the null. The interval says how large the difference plausibly is. For the worked example, $b = 2$, $c = 8$, $N = 100$, the standard error of the delta is $\sqrt{(b + c) - (c - b)^2/N}/N = \sqrt{10 - 36/100}/100 = \sqrt{9.64}/100 \approx 0.0310$, so an approximate 95% interval is $0.06 \pm 1.96 \times 0.0310$, or about $(-0.001, 0.121)$.

The interval crosses zero, which agrees with the p-value of 0.109: the data are consistent with no difference at all, and also consistent with an improvement as large as twelve points. Both readings are in the interval, and a report that quotes only the p-value hides the second one.

**Step 3: check the assumption before trusting the number.** The exact test assumes the pairs are independent. Ask where the pairs came from: are many questions from one user, one conversation, one document? If so, the effective sample size is smaller than $n$, the p-value is too small, and the fix is a cluster-aware test — a paired bootstrap by cluster, or a mixed model — not a larger $n$. Record the clustering structure with the result, so a reader can judge whether the independence assumption was plausible.

**Step 4: decide on the delta and the costs, not on the threshold.** Ship when the delta exceeds the minimum meaningful effect, the interval excludes values below it, and the cost of being wrong is acceptable — not when the p-value crosses 0.05. The 0.05 line is a convention, not a law of nature, and a system that ships at p = 0.049 and refuses at p = 0.051 is a system that lets a rounding error make its decisions.

One more discipline, because it is the easiest to skip: **report the full table, not just the headline.** A reported comparison should include $a$, $b$, $c$, $d$, $N$, the delta, the interval, and the p-value. Four numbers and a verdict are enough for any reader to recompute the test, to spot a clustered sample, and to judge whether the effect matters. A p-value without its table is a verdict without its evidence.

<a name="chapter-section-8"></a>

## 8. The mathematics of the exact test

Everything so far has been procedure. Now the question underneath it: why does the binomial give the p-value, and what does "exact" mean? Both questions have precise answers, and both are worth deriving, because they decide when the exact test is the right tool and when an approximation will do.

Start with the null hypothesis: the two systems are equally good. Consider one discordant pair — a case where they disagreed. Under the null, the disagreement is equally likely to favor the old system or the new one: the pair is a fair coin, heads for old-only, tails for new-only. Now take all $n = b + c$ discordant pairs. Under the null, and assuming the pairs are independent, the count $C$ of new-only successes follows a binomial distribution:

$$C \sim \text{Binomial}(n, 0.5)$$

Here $C$ is the number of discordant pairs favoring the new system, $n$ is the total number of discordant pairs, $0.5$ is the probability under the null, and $\sim$ reads as "is distributed as." The concordant pairs do not appear in this statement at all — the test conditions on $n$, which is why $a$ and $d$ never enter the computation.

The p-value is the probability of a result at least as extreme as the one observed. "At least as extreme" means a smaller count on the losing side: if $\min(b, c) = m$, then the one-sided tail is the probability that $C \leq m$ or, symmetrically, that $C \geq n - m$. By the symmetry of the fair coin, those two probabilities are equal, and each is:

$$P(C \leq m) = \sum_{i=0}^{m} \binom{n}{i} \left(\frac{1}{2}\right)^n$$

Here $\binom{n}{i}$ is the binomial coefficient — the number of ways to choose $i$ successes out of $n$ pairs — and $(1/2)^n$ is the probability of any single sequence of $n$ coin flips. The two-sided p-value doubles the one-sided tail and caps it at 1:

$$p = \min\left(1, \frac{2 \sum_{i=0}^{m} \binom{n}{i}}{2^n}\right)$$

Here $m = \min(b, c)$ is the smaller discordant count, $n = b + c$ is the total, and the $\min(1, \cdot)$ cap handles the case where the split is exactly even and the doubled tail would exceed 1.

Work it out for the chapter's numbers. For $b = 2$, $c = 8$: $n = 10$, $m = 2$, and the tail is $\binom{10}{0} + \binom{10}{1} + \binom{10}{2} = 1 + 10 + 45 = 56$. The p-value is $2 \times 56 / 2^{10} = 112/1024 = 0.109375$. For the contrast table, $b = 5$, $c = 15$: $n = 20$, $m = 5$, and the tail is $1 + 20 + 190 + 1140 + 4845 + 15504 = 21700$.

The p-value is $2 \times 21700 / 2^{20} = 43400/1048576 \approx 0.0414$. For the test case $b = 0$, $c = 4$: $n = 4$, $m = 0$, the tail is $\binom{4}{0} = 1$, and the p-value is $2/16 = 0.125$. Three tables, one formula, and every number in this chapter comes out of it.

![Ten coins: two heads, eight tails](../../docs/diagrams/textbook/86-coin-split.svg)

**Figure 86.4.** A fair coin lands 2 vs 8 (or more lopsided) 10.9% of the time: p = 0.109, not significant at 0.05.

The word "exact" deserves a precise meaning, because it is often misread. The test is exact in the sense that its p-value is computed from the binomial distribution itself, with no normal approximation and no continuity correction. It is not exact in the sense of being assumption-free: it assumes the pairs are independent and the null coin is fair, and if either assumption fails, the exactness is exactness about the wrong model.

The classical large-sample alternative, the chi-square approximation $(c - b)^2/(b + c)$, makes the same assumptions and adds an approximation on top. For the worked example it gives $36/10 = 3.6$ on one degree of freedom, about $p \approx 0.058$ — noticeably smaller than the exact 0.109, and anti-conservative precisely where the discordant count is small.

That gap is the reason this chapter computes the exact value: with $n = 10$, the approximation is not good enough to trust.

There is also a useful boundary worth memorizing. With $n$ discordant pairs, the smallest possible two-sided p-value is $2/2^n$, achieved when all disagreements go one way. For that to fall below 0.05, you need $2^n > 40$, which means $n \geq 6$: six disagreements, all in one direction, give $2/64 = 0.03125$.

With five or fewer discordant pairs, no outcome whatsoever can reach significance at 0.05 — the test cannot reject, whatever the data say. That is not a flaw in the test. It is the honest statement that five disagreements carry too little information to rule out luck, and any evaluation with fewer than six discordant pairs should report the delta and stop, rather than quoting a p-value as if it could decide anything.

Now the assumptions, because they matter as much as the derivation. The binomial argument assumed the pairs are independent and the null coin is fair. Real pairs share users, conversations, and documents, so their disagreements are correlated rather than independent; and the null is a modeling choice, not a fact about the world.

So the exact p-value is not a verdict on a real system. Treat anyone who quotes it as one with suspicion. It is a teaching model, and its value is what it motivates: condition on the disagreements, report the delta with an interval, check the clustering, and never let a threshold make a decision that belongs to a judgment.

<a name="chapter-section-9"></a>

## 9. The cost of counting exactly

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the exact computation costs — and what it costs to insist on it when the sample is large.

The tail sum has $\min(b, c) + 1$ terms, each a binomial coefficient computed exactly by `math.comb`. The work grows linearly in the smaller discordant count, which is at most $n/2$, so the computation is $O(n)$ time and $O(1)$ extra memory. For the tables in this chapter — $n = 10$, $n = 20$, $n = 46$ — that is microseconds.

But the numbers themselves grow fast: $2^{10000}$ has over three thousand digits, and the binomial coefficients at that scale are integers with thousands of digits too. Python handles them exactly, but slowly, and the slowness is the reason for the teaching limit at $n > 10000$. Past that point, production code switches to a log-scale computation or to the chi-square approximation — and, crucially, says so.

An approximation used knowingly is a tool. An approximation used silently is a different test wearing the same name.

There is also a cost that has nothing to do with arithmetic. The exact test's power is limited by the discordant count, not by $N$. A thousand cases with only four disagreements cannot reach significance, however large the delta, because the evidence lives in the disagreements and there are only four of them.

If your evaluation produces few disagreements, the fix is not a bigger test set of the same kind — it is a harder test set, one where the systems actually differ. A thousand easy questions both systems answer correctly are a thousand concordant pairs, and they contribute exactly nothing to the comparison. Design the evaluation to produce disagreements, or accept that it cannot decide between the systems.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-pair quantity, aggregated over a table, becomes a structural decision. The response is also the same in both cases: do not just try harder. Change the structure — condition on the disagreements, report the delta with an interval, design for disagreements, and check the clustering. That is what paired evaluation engineering is.

![A huge pile of coins with a tiny handful lifted out](../../docs/diagrams/textbook/86-tiny-evidence.svg)

**Figure 86.5.** A thousand cases hold only 4 disagreements, and all the evidence lives in those four: the concordant pile contributes nothing.

<a name="chapter-section-10"></a>

## 10. Paired, unpaired, bootstrap

Three ways of comparing two systems deserve a fuller treatment now that you have seen them working, because choosing between them is the first design decision in any comparison, and it is easy to get wrong.

A **paired exact test** — this chapter's McNemar — conditions on the discordant pairs and computes the p-value from the binomial distribution. It is the right choice when the same cases were judged twice and the outcomes are binary. Its weakness is its assumption: the pairs must be independent, and it says nothing about practical importance.

An **unpaired two-proportion test** treats the two scores as independent samples. It is the right choice when the two systems were judged on different cases — two separate samples, no shared questions. Its weakness on paired data is the one from Section 6: it dilutes the evidence with the concordant pairs and can miss a real improvement, reporting 0.155 where the paired test reports 0.041.

A **paired bootstrap** resamples the pairs with replacement and builds an interval for the delta directly. It is the right choice when you want an interval rather than a p-value, when the outcome is not binary, or when the pairs are clustered and you resample whole clusters. Its weakness is that it is an approximation: it needs enough pairs to resample meaningfully, and a bootstrap on ten discordant pairs is a bootstrap on almost nothing.

These three compose, and the rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Same cases, binary outcomes: use the paired exact test. Different cases: use the unpaired test. An interval, a non-binary outcome, or clustered pairs: use the paired bootstrap, resampling whole clusters. And whatever test you use, report the delta, the counts, and the interval alongside it.

The common failure is the reverse: reaching for the unpaired test because it is the one in the tutorial, and reporting its p-value as if the pairing did not exist. A test that ignores the structure of the data does not measure the difference. It measures something else, and reports it as if it were the difference.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "The new system is six points better, so it is better."** No. Six points is the delta; whether it is real is a separate question, and with only ten disagreements the exact p-value is 0.109 — the data are consistent with luck. Report the delta and the evidence together, or the headline is a claim without its support.

> **Misunderstanding 2 — "p = 1.0 proves the systems are equal."** No. A p-value of 1.0 with zero disagreements means the data contain no information about a difference. It is the absence of evidence, not evidence of absence. Equivalence needs its own test, with its own predeclared margin — not a p-value that failed to reject.

> **Misunderstanding 3 — "More cases always means stronger evidence."** No. Evidence lives in the discordant pairs, not in $N$. A thousand cases with four disagreements cannot reach significance at 0.05, however large the delta. And more disagreements can weaken the evidence, as Section 6 showed: the same delta of 0.06 gave p = 0.109 with ten disagreements and $p \approx 0.461$ with forty-six.

> **Misunderstanding 4 — "The unpaired test is the safe, conservative choice."** No. On paired data the unpaired test is not conservative; it is wrong. It treats the two scores as independent samples and lets the concordant pairs dilute the evidence. In the Section 6 table it reported 0.155 where the paired test reported 0.041 — it missed a real improvement that the paired test caught.

> **Misunderstanding 5 — "The p-value is the probability that the null hypothesis is true."** No. The p-value is the probability of data at least this lopsided assuming the null is true. It is a probability about the data under an assumption, not a probability about the assumption. A p-value of 0.109 does not mean there is a 10.9% chance the systems are equal.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of building the paired table by hand before trusting a p-value.

### Q1 · Beginner: build the table

**Question.** Four pairs: old incorrect and new correct on all four. What are $b$, $c$, and the exact two-sided p-value?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Every pair is a new-only success: $b = 0$, $c = 4$, $n = 4$. The smaller count is $m = 0$, so the tail is $\binom{4}{0} = 1$. The p-value is $2 \times 1 / 2^4 = 2/16 = 0.125$.

**Answer.** $(b, c, p) = (0, 4, 0.125)$ — exactly what `mcnemar([False]*4, [True]*4)` returns, and exactly what the test in [test_lab.py](test_lab.py) asserts.

**What this teaches.** Four disagreements, all in one direction, and the p-value is still 0.125 — above 0.05. The smallest possible p-value with four discordant pairs is not significant. Count the disagreements before you ask the test anything, because the count sets the ceiling on what the test can say.

</details>

### Q2 · Calculation: the worked table

**Question.** The paired table has $a = 88$, $b = 2$, $c = 8$, $d = 2$ on $N = 100$. What are the delta and the exact two-sided p-value, and is the improvement significant at 0.05?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The delta is $(c - b)/N = (8 - 2)/100 = 0.06$. The discordant count is $n = 10$ and the smaller side is $m = 2$, so the tail is $\binom{10}{0} + \binom{10}{1} + \binom{10}{2} = 1 + 10 + 45 = 56$. The p-value is $2 \times 56 / 2^{10} = 112/1024 = 0.109375$. That is above 0.05, so the improvement is not significant: six points better, on ten disagreements, is consistent with luck.

**Answer.** Delta 0.06, p-value 0.109375, not significant at 0.05.

**What this teaches.** The delta and the p-value answer different questions, and this table is the cleanest example of why both must be reported. The effect is six points. The evidence is weak. Neither number alone tells the story, and a report that quotes one without the other is incomplete in exactly the way that misleads.

</details>

### Q3 · Coding: implement and test the exact test

**Question.** Implement `mcnemar(old, new)` and add tests for the zero-disagreement case and for invalid inputs.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing "this must be exactly 1.0" is to assert the exact float the contract promises: `mcnemar([True], [True]) == (0, 0, 1.)`. For the balanced case, the doubled tail exceeds 1 — $2 \times 3/4 = 1.5$ for $b = c = 1$ — so the cap must be tested too: `mcnemar([True, False], [False, True]) == (1, 1, 1.)`.

For invalid inputs, use `assertRaises`: empty lists and mismatched lengths must both raise `ValueError`. The length case is the subtle one: two lists of different lengths have no pairing at all, and a test that silently truncated them would report a p-value for pairs that never existed.

```python
def mcnemar(old, new):
    import math
    if not old or len(old) != len(new) or any(type(x) is not bool for x in [*old, *new]):
        raise ValueError("invalid paired outcomes")
    b = sum(x and not y for x, y in zip(old, new))
    c = sum(y and not x for x, y in zip(old, new))
    n = b + c
    if n > 10000:
        raise ValueError("teaching limit")
    if not n:
        return b, c, 1.
    tail = sum(math.comb(n, i) for i in range(min(b, c) + 1))
    return b, c, min(1., (2 * tail) / (2 ** n))
```

Trace the cap: for $b = c = 1$, $n = 2$, the tail is $\binom{2}{0} + \binom{2}{1} = 1 + 2 = 3$, and $2 \times 3 / 4 = 1.5$, so `min(1., 1.5)` returns 1.0. Without the cap the function would return a p-value above 1, which is meaningless. The tests for all of this are in [test_lab.py](test_lab.py); run them with `python scripts/check.py 86-mcnemar --exercise`.

**What this teaches.** Negative tests are as important as positive ones, and a cap is a contract: a p-value must live in $[0, 1]$, and every path that could leave that interval must be closed. Notice the strict boolean check on the outcomes — a test that accepts integers as booleans will silently score mislabeled pairs, and the p-value will look like evidence.

</details>

### Q4 · Intermediate: same delta, different evidence

**Question.** Two tables both have delta 0.06 on $N = 100$: one with $b = 2$, $c = 8$, and one with $b = 20$, $c = 26$. Compute both p-values and explain why they differ. Then explain the unpaired test's verdict on the table with $a = 45$, $b = 5$, $c = 15$, $d = 35$.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** For $b = 2$, $c = 8$: $n = 10$, tail $= 56$, p-value $= 112/1024 = 0.109375$. For $b = 20$, $c = 26$: $n = 46$, the smaller side is 20, and the code returns a p-value of about 0.461. Same delta, much weaker evidence — because 20 against 26 is a far more ordinary split for a fair coin than 2 against 8.

More disagreements diluted the evidence instead of strengthening it. For the second table, the paired exact p-value is about 0.041 — the tail is $21700$ and $2 \times 21700/2^{20} \approx 0.0414$ — while the unpaired z-test on the marginals 50/100 versus 60/100 gives $z \approx 1.42$ and $p \approx 0.155$.

The unpaired test is wrong here: it lets the 80 concordant pairs dilute the evidence, and it misses an improvement the paired test catches.

**Limits.** The p-value of about 0.461 for the $b = 20$, $c = 26$ table is a real run of the code, not a hand computation — the tail sum has 21 terms, and the code's exact integer arithmetic is the authority for it. The unpaired z-test values are hand computations with a normal approximation, stated to three decimals; they are a teaching contrast, not a second exact result.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that the new system is genuinely better than the old one, rather than luckier on one test set?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a task suite that covers easy cases, hard cases, cases where the systems are known to differ, and cases from several users or clusters. Run both systems on the same cases and build the paired table: report $a$, $b$, $c$, $d$, $N$, the delta, the exact p-value, and the approximate 95% interval for the delta.

Predefine the minimum meaningful effect before looking at the results, and decide on the delta and its interval rather than on the 0.05 line. Repeat the comparison on a second, held-out task suite with the same procedure, and require the delta to hold there too. For clustered cases, resample whole clusters in a paired bootstrap and report the cluster-aware interval alongside the exact p-value, so a reader can see whether the pairing assumption was load-bearing.

For stochastic systems, record model versions and seeds, and use paired comparisons on the same cases, so the comparison measures the system rather than the luck of a particular sample. Prefer the paired exact test when the outcomes are binary and the pairs are plausibly independent; prefer the cluster bootstrap when they are not.

**Limits.** This design is a reference experiment, not a claim that it was run. The numbers in this chapter come from hand-checked tables and the code in [solution.py](solution.py), not from a live model evaluation. A paired test that is exact on a frozen suite can still mislead on live traffic if the pairs are clustered, if the task mix shifts, or if the new system was selected because it looked good on this very suite.

Production requires online comparison against service-level objectives — none of which a frozen suite can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

When two systems are judged on the same cases, only the disagreements carry evidence about the difference: the $b$ old-only and $c$ new-only successes, with the concordant pairs cancelling out. The marginal difference $\delta = (c - b)/N$ is the effect — 0.06 on the worked table — and the exact two-sided p-value is the evidence, computed from the binomial tail as $2\sum_{i=0}^{m}\binom{n}{i}/2^n$, which gives 0.109375 for $b = 2$, $c = 8$.

The same delta can carry very different evidence: 0.06 gives p = 0.109 with ten disagreements and $p \approx 0.461$ with forty-six, because a 20-against-26 split is more ordinary for a fair coin than 2 against 8. An unpaired test on paired data is the wrong test, reporting 0.155 where the paired test reports 0.041 on the same table.

Zero disagreements returns a p-value of exactly 1.0, which means no information, never proven equality. And with five or fewer discordant pairs, no outcome whatsoever can reach significance at 0.05, so an evaluation that produces few disagreements should report the delta and stop, rather than quoting a p-value as if it could decide anything.

**Self-check.** Can you build the paired table for a hundred cases by hand, and compute the delta and the exact p-value without looking at the code? Can you explain why the concordant cells never enter the computation, and why the p-value is capped at 1.0? Can you say when the paired test is the right test, when the unpaired test is, and what to do when the pairs are clustered?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 86-mcnemar --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into paired intervals, clustered pairs, and a layered research experiment. Lesson 87 turns from comparing two systems to watching one system against its budget — the point where a p-value stops being the question and a burn rate becomes it.
