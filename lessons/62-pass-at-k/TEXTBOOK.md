# pass@k: the chance that one of k tries is right

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 45–46, especially grouped evaluation splits (Lesson 46)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have computed pass@k by hand and in code, and you will know why the naive formula gives the wrong answer. Second pass: Sections 5–9, then read the [deep dive](DEEP_DIVE.md) and change one variable at a time.

The mathematics in Sections 6 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the product formula will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs counting](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the estimator](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why without replacement?](#chapter-section-6)
- [7. From code to the hypergeometric distribution](#chapter-section-7)
- [8. The mathematics of unbiasedness](#chapter-section-8)
- [9. The cost of more tries](#chapter-section-9)
- [10. pass@k, majority vote, and best-of-N](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs counting

Exactly one of six candidates is correct. What are the odds of finding it in four draws without replacement?

![Three-panel example: Take one — pass@1 = 1/6 — Each candidate is equally likely / Take four — pass@4 = 4/6 — The one correct item must be in the subset / Take all six — pass@6 = 1 — Guaranteed only if a correct item exists](../../docs/diagrams/textbook/62-mobile-example.svg)
**Figure 62.1.** Guaranteed only if a correct item exists.

Imagine you ask a model to write a function that sorts a list of dates. You do not ask once. You ask five times, with a little randomness each time, and you get five different programs. You run the tests. Two of the five pass. Three fail.

Now someone asks you a simple question: "How good is this model?" You could answer "two out of five", which is 40 percent. That is pass@1, the chance that a single random try is correct. But that is not the question anyone actually wants answered. The real question is: "If I let the model try twice and keep the best result, how often do I get a working program?" Or three times. Or ten times.

That question matters because it is how these systems are actually used. Nobody ships the first sample. You generate several candidates, test them, and keep one that works. The metric that measures that workflow is pass@k: the probability that at least one of $k$ samples is correct. Here $k$ is the number of tries you are allowed to keep, and "at least one correct" is the whole game — you only need one working program, not five.

The obvious way to compute it is wrong. The tempting formula is $1 - (1 - c/n)^k$, where $n$ is the number of samples you drew, $c$ is how many were correct, and $k$ is the number of tries. Here $n = 5$ is the samples drawn, $c = 2$ is the correct ones, and $k = 2$ is the tries kept.

Plug the numbers in: $1 - (1 - 2/5)^2 = 1 - 0.36 = 0.64$. That looks reasonable. It is also wrong. The correct answer is $0.7$, and the gap between $0.64$ and $0.7$ is not rounding. It is a different experiment.

> **Key idea.** pass@k draws $k$ samples without replacement from the $n$ you already have. The naive formula draws with replacement, as if a failed sample could be drawn again. You cannot draw the same failed program twice from a fixed list of five. If you remember one sentence from this chapter, remember that one.

The difference is small when $n$ is large and $k$ is small, and it is large exactly when $n$ is small — which is when you are estimating from a handful of samples and the number matters most. This chapter is about getting the counting right, and about what the number does and does not mean once you have it.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the estimator will look like a typo.

### sample

A sample is one completion drawn from the model for one problem. In this chapter a sample is either correct or incorrect, with nothing in between. Here "correct" means it passes all the tests for that problem, and "incorrect" means it fails at least one.

### candidate pool

The candidate pool is the $n$ samples you actually drew for one problem, of which $c$ are correct. Here $n$ is the pool size, $c$ is the number of correct samples in the pool, and $n - c$ is the number of incorrect ones. The pool is fixed once you have drawn it. You do not get to draw more.

### k-subset

A $k$-subset is a choice of $k$ samples out of the $n$ in the pool, with each sample chosen at most once. Here $k$ is the size of the subset, and $k$ must satisfy $1 \leq k \leq n$: you cannot keep more tries than you drew, and you must keep at least one. Every $k$-subset is equally likely to be the one you end up with.

### pass@k

pass@k is the probability that a random $k$-subset contains at least one correct sample. In symbols, $\text{pass@k} = 1 - \frac{\binom{n-c}{k}}{\binom{n}{k}}$, where $\binom{n}{k}$ is the number of ways to choose $k$ samples from $n$, $\binom{n-c}{k}$ is the number of ways to choose $k$ samples from the $n - c$ incorrect ones, and the ratio is the probability that the subset contains no correct sample at all. The estimator subtracts that failure probability from 1.

### unbiased estimator

An estimator is unbiased when its expected value equals the quantity it estimates, over the randomness in the data. Here the randomness is which $k$-subset you draw: the estimator $\text{pass@k} = 1 - \frac{\binom{n-c}{k}}{\binom{n}{k}}$ is unbiased for the probability that $k$ fresh independent draws contain a correct sample, under the assumption that the $n$ samples are exchangeable. Section 8 proves this. "Unbiased" does not mean "always right". It means "right on average".

Notice what is missing from these definitions. There is no model, no temperature, no prompt, no verifier. That is deliberate. pass@k is a counting idea, not a modeling idea. You can understand all of it with five slips of paper in a hat, two marked correct and three marked wrong. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: pass@k measures **availability**, not **selection**. It asks whether a correct sample exists among $k$ tries. It does not ask whether you can find it. Finding it is the verifier's job, and that is Lesson 76. A pass@k of $0.7$ does not mean you will ship a working program 70 percent of the time.

It means a working program is in the pile 70 percent of the time. The gap between those two sentences is the whole subject of the next two chapters.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us compute pass@k by hand for the pool from Section 1: $n = 5$ samples, $c = 2$ correct, $k = 2$ tries. Here $n = 5$ is the pool size, $c = 2$ is the correct count, and $k = 2$ is the number of tries kept.

Label the samples A, B, C, D, E. Suppose A and B are correct, and C, D, E are incorrect. A 2-subset is a pair of samples. There are $\binom{5}{2} = 10$ pairs in total. Write them all out:

- Pairs with at least one correct sample: AB, AC, AD, AE, BC, BD, BE — seven pairs.
- Pairs with no correct sample: CD, CE, DE — three pairs.

Seven out of ten pairs contain a correct sample, so the probability is $7/10 = 0.7$. That is the answer, counted directly, with no formula at all.

Now compute the same answer with the formula. The number of all-wrong pairs is $\binom{n-c}{k} = \binom{3}{2} = 3$, and the number of all pairs is $\binom{n}{k} = \binom{5}{2} = 10$. So $\text{pass@2} = 1 - 3/10 = 0.7$. The formula agrees with the enumeration, as it must — the formula is just the enumeration written compactly.

The product form gives the same answer a third way, and it is the form the code uses. The probability that the first draw is incorrect is $3/5$, because 3 of the 5 samples are wrong. After drawing one wrong sample, 2 wrong samples remain out of 4, so the probability that the second draw is also incorrect is $2/4$. Multiply: $\frac{3}{5} \times \frac{2}{4} = \frac{6}{20} = 0.3$. So the probability of no correct sample is $0.3$, and $\text{pass@2} = 1 - 0.3 = 0.7$.

![Five slips A to E with A and B correct, and ten pairs of which seven hold a correct slip](../../docs/diagrams/textbook/62-counting-pairs.svg)
**Figure 62.2.** A and B are correct, C, D, E are not. Of the ten pairs, seven hold at least one correct slip and three hold two crosses: pass@2 = 7/10 = 0.7.

Now vary $k$ and watch the estimate grow. Same pool, $n = 5$, $c = 2$:

| $k$ | All-wrong probability | pass@k |
|---|---|---|
| 1 | $\frac{3}{5} = 0.6$ | 0.4 |
| 2 | $\frac{3}{5} \times \frac{2}{4} = 0.3$ | 0.7 |
| 3 | $\frac{3}{5} \times \frac{2}{4} \times \frac{1}{3} = 0.1$ | 0.9 |
| 4 | $0$ (only 3 wrong samples exist) | 1.0 |
| 5 | $0$ | 1.0 |

Three things in this table deserve attention.

First, **pass@1 is the plain accuracy** $c/n = 2/5 = 0.4$. The new metric contains the old one as a special case. Everything above $k = 1$ is the gain from being allowed to keep more than one try.

Second, **the gain is largest early**. Going from $k = 1$ to $k = 2$ buys $0.3$. Going from $k = 2$ to $k = 3$ buys $0.2$. Going from $k = 3$ to $k = 4$ buys $0.1$. Each extra try helps less than the one before it. That diminishing return is the shape of the whole metric, and Section 9 measures it on a larger pool.

Third, **pass@k hits $1.0$ as soon as $k$ exceeds the number of wrong samples**. With $k = 4$ you must draw at least one correct sample, because only 3 wrong samples exist. The estimator knows this: when $n - c < k$, the all-wrong count $\binom{n-c}{k}$ is zero, and the estimate is exactly $1.0$. That is not optimism. It is arithmetic. If you keep four tries from a pool with only three failures, a success is guaranteed.

Now compare with the naive formula, $1 - (1 - c/n)^k$, on the same pool:

| $k$ | Unbiased pass@k | Naive $1 - (1 - c/n)^k$ |
|---|---|---|
| 1 | 0.4 | 0.4 |
| 2 | 0.7 | 0.64 |
| 3 | 0.9 | 0.784 |
| 4 | 1.0 | 0.8704 |
| 5 | 1.0 | 0.92224 |

The two formulas agree at $k = 1$ and drift apart as $k$ grows. The naive formula never reaches $1.0$, because drawing with replacement can always draw the same wrong sample again. The unbiased formula reaches $1.0$ at $k = 4$, because the pool runs out of wrong samples. The naive formula underestimates the value of extra tries, and the underestimate grows with $k$. At $k = 5$ it says $0.92224$ where the truth is $1.0$ — a gap of almost $0.08$ on a five-sample pool.

<a name="chapter-section-4"></a>

## 4. Building the estimator

Here is the complete reference implementation. It is seven lines long, and you should read every one of them, because there is nothing else hiding behind it — no model, no sampling loop, no hidden state.

```python
def pass_at_k(n,c,k):
    if any(type(x) is not int for x in (n,c,k)) or not 0<=c<=n or not 1<=k<=n:
        raise ValueError("invalid sample counts")
    if n-c<k:return 1.
    import math
    # log1p retains accuracy when c is small compared to n
    return -math.expm1(sum(math.log1p(-c/(n-i)) for i in range(k)))
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause checks the inputs before any arithmetic happens. `any(type(x) is not int for x in (n,c,k))` rejects anything that is not a genuine integer — including booleans, because `type(True) is not int` in Python, and floats like $2.0$, because a sample count of $2.0$ is a caller error, not a count.

Then `not 0<=c<=n` rejects a correct count that is negative or larger than the pool, and `not 1<=k<=n` rejects a $k$ smaller than 1 or larger than the pool. Anything failing these checks raises `ValueError("invalid sample counts")` before a number is ever returned. The test in [test_lab.py](test_lab.py) checks one of these: `pass_at_k(3,1,4)` must raise `ValueError`, because $k = 4$ exceeds $n = 3$.

The next line is the edge case from Section 3: `if n-c<k:return 1.` When the number of wrong samples $n - c$ is smaller than $k$, every $k$-subset must contain a correct sample, so the estimate is exactly $1.0$. The code returns early instead of computing a product over an empty range, because the product form would need $\binom{n-c}{k}$ with $n - c < k$, which is zero by convention but awkward to compute as a product.

The last line is the product form, computed in log space for numerical stability. Read it from the inside out. For each $i$ from $0$ to $k-1$, the term $-c/(n-i)$ is the negative of the fraction $\frac{c}{n-i}$. Here $c$ is the correct count, $n$ is the pool size, and $i$ is the draw index.

The expression $\log 1p(-c/(n-i))$ is the natural logarithm of $1 - \frac{c}{n-i}$, which is the probability that draw $i$ is incorrect given that all previous draws were incorrect. Summing the logarithms multiplies the probabilities. Then $-\text{expm1}(\text{sum})$ computes $1 - \exp(\text{sum})$, which is one minus the all-wrong probability — the pass@k estimate itself.

Why the log form instead of a direct product? Two reasons. First, the direct product $\prod_{j=0}^{k-1} \frac{n-c-j}{n-j}$ multiplies $k$ fractions, each close to 1 when $c$ is small relative to $n$, and the product can underflow or lose precision for large $n$ and $k$. The log form adds small numbers instead of multiplying numbers near 1, which is more accurate.

Second, `log1p` computes $\log(1 + x)$ accurately for tiny $x$, where computing $1 + x$ first and then taking the log would round $x$ away entirely. The comment in the code says exactly this: "log1p retains accuracy when c is small compared to n".

### Trying it with the worked example

Run the values from Section 3 through the function and check that the answers match your hand computation:

```python
assert pass_at_k(5, 2, 2) == 0.7   # two tries, two correct in five
assert pass_at_k(5, 2, 1) == 0.4   # one try is plain accuracy
assert pass_at_k(5, 0, 2) == 0     # no correct sample, no hope
assert pass_at_k(5, 2, 4) == 1     # four tries must include a correct one
```

These assertions are the contract, written as checks. Note the third one: `pass_at_k(5, 0, 2)` returns $-0.0$, which equals $0$ in Python but carries a negative sign because $-\text{expm1}(0)$ is $-0.0$. The test uses `assertEqual`, and $-0.0 == 0$ is `True`, so it passes. The sign of zero is a floating-point curiosity, not a bug. If your implementation in [exercise.py](exercise.py) passes these, it agrees with the hand computation. Run them with `python scripts/check.py 62-pass-at-k --exercise`.

### A larger pool, checked twice

The five-sample pool is small enough to enumerate by hand. A larger pool is not, so check the code against the binomial formula directly. Take $n = 100$, $c = 30$, $k = 5$. Here $n = 100$ is the pool, $c = 30$ is the correct count, and $k = 5$ is the tries kept.

```python
assert pass_at_k(100, 30, 5) == 0.8392427589592538
```

Verify by hand: the all-wrong probability is $\binom{70}{5}/\binom{100}{5} = 12103014/75287520 \approx 0.1607572410407462$, and $1 - 0.1607572410407462 = 0.8392427589592538$. The code and the binomial ratio agree to all sixteen digits. The naive formula gives $1 - (1 - 0.3)^5 = 1 - 0.7^5 = 1 - 0.16807 = 0.83193$, which is lower by about $0.0073$ — a small gap on this pool, but a gap in a consistent direction: the naive formula always underestimates, because drawing with replacement wastes tries on repeats.

Two more values worth memorizing, because they show the two extreme shapes of the metric. With $n = 10$, $c = 1$, $k = 5$: only one correct sample exists, so pass@k is exactly $k/n = 0.5$ — the chance that a random 5-subset happens to include the one good sample. With $n = 10$, $c = 3$, $k = 3$: the code returns $0.7083333333333333$, which is $1 - \binom{7}{3}/\binom{10}{3} = 1 - 35/120 = 1 - 0.2916666666666667$.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

An estimator that only works when the inputs are clean is a demo. The interesting part of the design is the failure modes, because an evaluation pipeline meets far more confusing inputs in production than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**Invalid counts.** A negative $c$, a $c$ larger than $n$, a $k$ of $0$, a $k$ larger than $n$, or a non-integer input all raise `ValueError` before any arithmetic. Here $c > n$ means more correct samples than samples drawn, $k = 0$ means keeping no tries at all, and a float like $2.0$ means the caller is confused about what a count is.

The guard clause exists so that a broken caller fails loudly at the estimator, instead of quietly reporting a nonsense number as a benchmark result. Note that the guard uses `type(x) is not int`, which rejects booleans as well: `pass_at_k(5, True, 2)` raises, because `True` is not an integer count even though `True == 1` in Python.

**The empty pool of correct samples.** When $c = 0$, every $k$ returns $0$ — or rather $-0.0$, which equals $0$. Here $c = 0$ means no sample in the pool passed the tests, so no $k$-subset can contain a correct sample. That is the correct answer, not a failure.

But it is worth pausing on: pass@k cannot rescue a pool with nothing correct in it. More tries do not help when there is nothing to find. If your pass@k is $0$ at every $k$, the problem is generation, not selection, and no amount of sampling budget will fix it unless the new samples are actually different.

**The pool that guarantees success.** When $n - c < k$, the estimate is exactly $1.0$. Here $n - c$ is the number of wrong samples and $k$ is the tries kept. This is correct arithmetic, but it is easy to misread as a triumph. A pass@k of $1.0$ on a pool of $n = 5$, $c = 2$, $k = 4$ does not mean the model is good.

It means you kept four tries out of five and only three samples were wrong. The guarantee comes from the size of $k$ relative to the pool, not from the quality of the model. Report $n$, $c$, and $k$ alongside the estimate, always, or the number is meaningless.

**The naive formula.** The plug-in estimate $1 - (1 - c/n)^k$ is the most common wrong answer in this chapter, and it is wrong in a specific direction: it always underestimates, because it allows the same wrong sample to be drawn twice. At $n = 5$, $c = 2$, $k = 2$ it gives $0.64$ instead of $0.7$.

At $n = 100$, $c = 30$, $k = 5$ it gives $0.83193$ instead of $0.83924$. The gap shrinks as $n$ grows relative to $k$, which is why the mistake survives: on large pools it looks harmless. But the HumanEval estimator is defined as the without-replacement version, and a benchmark that uses the plug-in version is measuring a different quantity. If you compare a paper's pass@k against your own, check which formula each side used first.

> **Common mistake.** Averaging pass@k over pooled completions instead of per problem. The estimator is defined per problem: compute pass@k for each problem's own pool, then average the per-problem estimates. Pooling all completions across problems into one giant $n$ and one giant $c$ mixes problems of different difficulty and gives a number that belongs to no problem at all. Section 8 explains why the per-problem average is the right one.

**The silent danger: correlated samples.** Nothing in this chapter's code checks whether the $n$ samples are actually different from each other. If the model produces the same wrong program five times with different variable names, the pool has $n = 5$ and $c = 0$ in effect, but the estimator treats the five samples as five independent chances.

Temperature, prompt diversity, and deduplication decide whether the pool is really five chances or one chance written five ways. The estimator counts samples. It cannot tell you whether they were independent. That is a generation problem, and it is invisible to the metric.

<a name="chapter-section-6"></a>

## 6. The hard question: why without replacement?

So far we have used the formula. Now let us derive the behavior from it, because the derivation is where the without-replacement rule stops looking like pedantry.

Start with the naive formula and ask what experiment it describes. The expression $1 - (1 - c/n)^k$ is the probability that at least one of $k$ draws is correct when each draw is independent, with replacement, and each draw has probability $c/n$ of being correct. Here $c/n$ is the fraction of correct samples in the pool, and $k$ is the number of draws. "With replacement" means that after drawing a sample, you put it back, so the same sample can be drawn again.

That is the right model for drawing $k$ fresh samples from the model itself — each fresh draw really is a new chance. But it is the wrong model for drawing $k$ samples from a fixed pool of $n$ you have already drawn, because the pool does not replenish itself.

The unbiased estimator describes the other experiment. You have $n$ slips of paper, $c$ marked correct, and you draw $k$ of them without putting any back. The probability that all $k$ are wrong is the product of conditional probabilities:

$$\prod_{j=0}^{k-1} \frac{n - c - j}{n - j}$$

Here $n$ is the pool size, $c$ is the correct count, $k$ is the number of draws, and $j$ is the draw index, running from $0$ to $k - 1$. The first factor, $\frac{n-c}{n}$, is the chance the first draw is wrong. The second factor, $\frac{n-c-1}{n-1}$, is the chance the second draw is wrong given that the first was wrong — one wrong sample is gone, and the pool is one smaller. Each factor shrinks the numerator and the denominator together, which is exactly what "without replacement" means in arithmetic.

That product equals the binomial ratio, and the equality is worth seeing once:

$$\prod_{j=0}^{k-1} \frac{n - c - j}{n - j} = \frac{\binom{n-c}{k}}{\binom{n}{k}}$$

Here $\binom{n-c}{k}$ counts the all-wrong $k$-subsets and $\binom{n}{k}$ counts all $k$-subsets. The left side is a sequential story about drawing one sample at a time. The right side is a static story about counting subsets. They are the same number, and the code computes the left side because it avoids the huge integers in the binomial coefficients.

For $n = 100$, $c = 30$, $k = 5$, the binomials are $12{,}103{,}014$ and $75{,}287{,}520$ — manageable, but for $n = 10{,}000$ they have dozens of digits, and the product form never needs them.

![Two hats: with replacement the same wrong slip is drawn and put back; without replacement slips stay out in a row](../../docs/diagrams/textbook/62-two-hats.svg)
**Figure 62.3.** With replacement, the same wrong slip can be drawn again, so pass@2 is only 0.64; without replacement each slip stays out, and pass@2 is 0.7.

Now the comparison that makes the difference concrete. Fix the pool at $n = 5$, $c = 2$ and compute both formulas as $k$ grows. The table in Section 3 already showed this: the unbiased estimate reaches $1.0$ at $k = 4$, while the naive formula is still at $0.8704$ and only reaches $0.92224$ at $k = 5$.

The gap is the probability of drawing the same wrong sample twice, which the naive formula counts as a real possibility and the pool makes impossible. As $n$ grows with $k$ fixed, the gap shrinks: at $n = 100$, $c = 30$, $k = 5$, the gap is $0.83924 - 0.83193 = 0.00731$.

As $k$ grows toward $n$, the gap grows: the pool runs out of wrong samples, and the naive formula does not know that.

> **Key idea.** The unbiased estimator and the naive formula answer different questions. The naive formula asks: if I draw $k$ fresh samples from the model, how often is one correct? The unbiased estimator asks: if I keep $k$ of the $n$ samples I already drew, how often is one correct? When you have a fixed pool and a fixed budget of tries, the second question is the one you are actually asking. Use the formula that matches the experiment you ran.

There is one more subtlety, and it is the reason the word "unbiased" needs its proof in Section 8. The estimator is unbiased for the probability that $k$ fresh draws contain a correct sample — but only if the $n$ samples are exchangeable, meaning their order carries no information. If the first samples in the pool are systematically better than the later ones, because the temperature changed or the prompt degraded, then a random $k$-subset is not representative of $k$ fresh draws, and the estimator is biased.

Exchangeability is an assumption about how you generated the pool, not a property the code can verify.

<a name="chapter-section-7"></a>

## 7. From code to the hypergeometric distribution

The product from Section 6 has a name in probability theory, and the name is worth knowing because it connects this chapter to a century of statistics. The number of correct samples in a random $k$-subset follows the **hypergeometric distribution**: you draw $k$ items without replacement from a population of $n$ containing $c$ successes, and you count the successes in your draw.

Write $X$ for the number of correct samples in the $k$-subset. Here $X$ is a random variable taking values from $0$ up to $\min(k, c)$, $n$ is the pool size, $c$ is the correct count, and $k$ is the subset size. The probability that $X$ equals a particular value $x$ is:

$$P(X = x) = \frac{\binom{c}{x}\binom{n-c}{k-x}}{\binom{n}{k}}$$

Here $\binom{c}{x}$ counts the ways to choose $x$ correct samples from the $c$ available, $\binom{n-c}{k-x}$ counts the ways to choose the remaining $k - x$ samples from the $n - c$ incorrect ones, and $\binom{n}{k}$ counts all $k$-subsets. The numerator counts the subsets with exactly $x$ correct samples, and the denominator counts all subsets.

pass@k is one tail of this distribution: the probability that $X$ is at least 1, which is $1 - P(X = 0)$. And $P(X = 0)$ is $\binom{n-c}{k}/\binom{n}{k}$ — the all-wrong ratio from Section 2, with $x = 0$ giving $\binom{c}{0} = 1$ and $\binom{n-c}{k}$ in the numerator. The estimator is not a new invention. It is the complement of the zero term of a hypergeometric distribution.

Check the distribution on the worked example, $n = 5$, $c = 2$, $k = 2$. The possible values of $X$ are $0$, $1$, and $2$:

| $x$ | $P(X = x)$ | Count |
|---|---|---|
| 0 | $\binom{2}{0}\binom{3}{2}/\binom{5}{2} = 3/10$ | 0.3 |
| 1 | $\binom{2}{1}\binom{3}{1}/\binom{5}{2} = 6/10$ | 0.6 |
| 2 | $\binom{2}{2}\binom{3}{0}/\binom{5}{2} = 1/10$ | 0.1 |

The three probabilities sum to $0.3 + 0.6 + 0.1 = 1.0$, as they must. pass@2 is $P(X \geq 1) = 0.6 + 0.1 = 0.7$, matching the enumeration in Section 3. The distribution also tells you something the single number does not: most of the time, a random pair contains exactly one correct sample, not two. The chance of drawing both correct samples is only $0.1$.

The hypergeometric view also gives the mean for free. The expected number of correct samples in a $k$-subset is $E[X] = k \cdot \frac{c}{n}$. Here $E[X]$ is the expected value of $X$, $k$ is the subset size, and $c/n$ is the fraction correct in the pool. For the worked example, $E[X] = 2 \times \frac{2}{5} = 0.8$.

Check it against the table: $0 \times 0.3 + 1 \times 0.6 + 2 \times 0.1 = 0.8$. The mean is the same as it would be with replacement — without replacement changes the variance, not the mean — which is a fact worth remembering when someone claims the two experiments are "basically the same".

They agree on the mean and disagree on the tails, and pass@k lives entirely in the tail.

<a name="chapter-section-8"></a>

## 8. The mathematics of unbiasedness

Everything so far has been about one pool. Now step back and prove the central claim: that $1 - \binom{n-c}{k}/\binom{n}{k}$ is unbiased for the probability that $k$ fresh draws contain a correct sample. The proof is short, but it needs the assumption stated plainly first.

The assumption is **exchangeability**: the $n$ samples are drawn independently from the same distribution, so that any ordering of them is as likely as any other. Here "independently" means one sample's correctness tells you nothing about another's, and "same distribution" means each sample has the same probability $p$ of being correct. Under this assumption, the count $c$ is a binomial random variable: $c$ correct out of $n$, each with probability $p$.

The quantity being estimated is $1 - (1 - p)^k$: the probability that at least one of $k$ fresh independent draws is correct, where $p$ is the per-sample success probability. The estimator is $1 - \binom{n-c}{k}/\binom{n}{k}$, where $n$ is the pool size, $c$ is the observed correct count, and $k$ is the subset size. To prove unbiasedness, show that the expected value of the estimator equals $1 - (1 - p)^k$.

The key step is the expectation of the all-wrong ratio. Fix a particular $k$-subset of the $n$ positions. The probability that all $k$ of those positions are incorrect is $(1 - p)^k$, because the draws are independent and each is incorrect with probability $1 - p$. Here $1 - p$ is the per-sample failure probability.

Now count: the ratio $\binom{n-c}{k}/\binom{n}{k}$ is exactly the fraction of $k$-subsets that are all wrong, which is the average over all $\binom{n}{k}$ subsets of the indicator "this subset is all wrong". Taking expectations, the average of the indicators has expectation $(1 - p)^k$, because each indicator has expectation $(1 - p)^k$ by symmetry. So:

$$E\left[\frac{\binom{n-c}{k}}{\binom{n}{k}}\right] = (1 - p)^k$$

Here $E$ is the expectation over the random pool, $n$ is the pool size, $c$ is the random correct count, $k$ is the subset size, and $p$ is the per-sample success probability. Subtracting from 1 gives $E[\text{pass@k}] = 1 - (1 - p)^k$. That is the unbiasedness proof, in one paragraph: the estimator averages an indicator over subsets, and each indicator's expectation is the fresh-draw failure probability.

Two consequences follow. First, the estimator is unbiased, but it is not low-variance. With $n = 5$, the estimate can only take a few values — $0.4$, $0.7$, $0.9$, $1.0$ for $k = 2$ as $c$ varies — and a single pool gives a noisy read on $p$. The variance shrinks as $n$ grows, which is why benchmarks draw $n = 100$ or $n = 200$ samples per problem even when they only report pass@1 and pass@10.

The extra samples are not for the estimate at one $k$. They are for the stability of the estimate.

Second, the proof assumes independence, and real samples are not independent. A model that fails on a problem tends to fail the same way five times: same wrong algorithm, same off-by-one error, same misunderstood requirement. When the samples share a latent failure mode, the effective pool is smaller than $n$, and the estimator is optimistic about $k$ fresh draws — it treats five copies of one mistake as five independent chances.

The deep dive measures this with a shared-latent simulation. The honest statement is: pass@k estimates the value of $k$ tries from this pool, under the assumption that the pool's diversity is representative. If the pool is five copies of one idea, the estimate is about that idea, not about the model.

The second mathematical question is aggregation: how do you combine pass@k across problems? The answer is the **macro average**: compute pass@k separately for each problem, using that problem's own $n$ and $c$, and then average the per-problem estimates. Here each problem contributes one number, regardless of how many samples it had.

The alternative — pooling all completions across problems into one $n$ and one $c$ — is wrong, because it weights easy problems with many correct samples more heavily than hard ones, and it produces a number that is not an unbiased estimate of anything in particular. A benchmark that reports "pass@k $= 0.62$" without saying macro average is hiding the aggregation choice, and the choice changes the number.

![Five buckets, one per problem, averaging to 0.7; a giant pooled bucket crossed out](../../docs/diagrams/textbook/62-average-buckets.svg)
**Figure 62.4.** Each problem contributes one pass@k number (0.4, 0.7, 0.9, 1.0, 0.5); the macro average is 0.7. Pooling all slips into one bucket is wrong.

<a name="chapter-section-9"></a>

## 9. The cost of more tries

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what extra tries cost, and what they buy.

The cost is simple: each sample costs one generation. Drawing $n = 100$ samples costs one hundred times as much as drawing one, in tokens, time, and money. But the accounting has a pleasant property: **one pool serves every $k$**. Once you have drawn $n$ samples and counted $c$, you can compute pass@k for every $k$ from 1 to $n$ at no extra generation cost.

The estimates for different $k$ come from the same pool, the same count, the same arithmetic. Reporting pass@1, pass@5, and pass@10 from one pool of $n = 100$ costs the same as reporting pass@1 alone.

The benefit is diminishing, and the numbers make it concrete. Take $n = 100$, $c = 30$, so the per-sample accuracy is $0.3$:

| $k$ | pass@k | Gain over previous $k$ |
|---|---|---|
| 1 | 0.3 | — |
| 2 | 0.5121 | 0.2121 |
| 3 | 0.6615 | 0.1494 |
| 4 | 0.7662 | 0.1047 |
| 5 | 0.8392 | 0.073 |
| 6 | 0.89 | 0.0508 |
| 7 | 0.9251 | 0.0351 |
| 8 | 0.9493 | 0.0242 |
| 9 | 0.9658 | 0.0165 |
| 10 | 0.9771 | 0.0113 |

All ten values are the actual output of `pass_at_k(100, 30, k)`, not a sketch. The first extra try buys $0.2121$. The tenth buys $0.0113$ — about nineteen times less. By $k = 10$ the estimate is $0.9771$, and the remaining headroom to $1.0$ is only $0.0229$. Each doubling of $k$ buys roughly half as much as the last doubling did.

That shape decides the budget. If each sample costs the same, the rational question is not "how high can pass@k go" but "how much is the next $0.01$ worth". A benchmark that reports pass@100 from a pool of $n = 100$ has spent a hundred generations to measure a number that is nearly $1.0$ by construction — the pool has only 70 wrong samples, so pass@100 is $1.0$ exactly, and the measurement says nothing about the model.

A benchmark that reports pass@1, pass@5, and pass@10 from the same pool of $n = 100$ has spent the same hundred generations and measured three informative points on the curve.

The same diminishing return appears in the other direction. When $c$ is tiny relative to $n$, even many tries do not help much. With $n = 1000$, $c = 10$, $k = 10$, the code returns $0.09603154864011314$ — barely above the per-sample accuracy of $0.01$ times ten. Ten tries on a problem the model almost never solves buys you from $0.01$ to $0.096$. That is the honest reading of a hard problem: sampling more helps, but it does not turn a $0.01$ model into a good one.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a number that looks like a property of the model — pass@k, the gain from more tries — turns out to depend on the pool, the budget, and the aggregation, and the honest report states all three. That is what evaluation engineering is: the estimator gives you a number, and the context tells you whether the number means anything.

<a name="chapter-section-10"></a>

## 10. pass@k, majority vote, and best-of-N

Three metrics sit on the same shelf, and choosing between them is easier once you have seen pass@k working. They differ in one thing: what you do with the $k$ samples after you draw them.

**pass@k** asks whether a correct sample exists among $k$ tries. It needs a test suite or an oracle to know which samples are correct, and it reports availability: $1 - \binom{n-c}{k}/\binom{n}{k}$, where $n$ is the pool size, $c$ is the correct count, and $k$ is the tries kept. It is the cheapest question to answer, because counting is all it takes, and it is the most optimistic, because it assumes you can find the correct sample once it exists.

Use it when you have ground truth and you want to know what sampling can offer in principle.

**Majority vote**, Lesson 75, asks what the most common answer is among $k$ samples. It needs no tests and no oracle — only a way to compare answers for equality — and it reports the plurality answer and its support. It is deployable where pass@k is not, because it never needs to know which answer is right.

Its weakness is the one this chapter's correlation warning predicts: if the model is wrong the same way most of the time, the majority is wrong too, and more samples make the wrong answer more confident rather than less.

**Best-of-N**, Lesson 76, asks which sample a verifier scores highest. It needs a verifier — a reward model, a test suite, or a second model — and it reports the selected sample. It is the deployable version of pass@k: pass@k is the oracle ceiling, best-of-N is what a real selector achieves, and the gap between them is the verifier's regret. Its weakness is selection bias: as $N$ grows, the verifier sees more chances to be fooled by a high-scoring wrong answer, and the winner's curse grows with $N$.

These three compose in a pipeline, not in competition: sample $n$ candidates, measure pass@k to learn the ceiling, then choose between majority vote and a verifier to actually pick one. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Report pass@k to learn what sampling can offer, then report what your selector actually achieves on the same pool. If the selector is far below the ceiling, the problem is selection, not generation. If the ceiling itself is low, the problem is generation, and no selector will save it.

The common failure is the reverse: reporting only pass@k and implying the system ships working programs 70 percent of the time, when the deployed system has no oracle and no verifier and ships the first sample. A pass@k without a selector is a ceiling without a building.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real benchmark comparisons.

> **Misunderstanding 1 — "pass@k is the accuracy of the system."** No. pass@k is the probability that a correct sample exists among $k$ tries. Accuracy is pass@1. A system that reports pass@10 $= 0.9$ and ships the first sample has an accuracy of $0.4$, not $0.9$. The $k$ is part of the number. Quote it without $k$ and the number means nothing.

> **Misunderstanding 2 — "The naive formula is close enough."** No. It is close on large pools and wrong on small ones, and it is wrong in a consistent direction: it always underestimates. At $n = 5$, $c = 2$, $k = 5$ it says $0.92224$ where the truth is $1.0$. A benchmark that uses the plug-in formula is measuring a different quantity, and its numbers are not comparable to a benchmark that uses the unbiased estimator.

> **Misunderstanding 3 — "pass@k of 1.0 means the model is perfect."** No. It means $k$ exceeded the number of wrong samples in the pool. With $n = 5$, $c = 2$, $k = 4$, pass@k is $1.0$ by arithmetic, and the model is still wrong 60 percent of the time on a single try. A $1.0$ that comes from a small pool and a large $k$ is a property of the counting, not of the model.

> **Misunderstanding 4 — "More samples always help."** No. More samples help the estimate and help the ceiling, but they do not help if the pool contains nothing correct, and they help less and less as $k$ grows. With $n = 1000$, $c = 10$, $k = 10$, ten tries buy you from $0.01$ to $0.096$. Sampling is not a substitute for a model that can solve the problem.

> **Misunderstanding 5 — "Unbiased means always right."** No. Unbiased means right on average over random pools. One pool of five samples gives an estimate of $0.7$ that could easily be $0.4$ or $0.9$ from a different pool. The variance is part of the measurement. Report the pool size, the number of problems, and the aggregation alongside the estimate, or the unbiasedness is a technicality rather than a guarantee.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of counting subsets by hand before trusting a formula.

### Q1 · Beginner: count the pairs

**Question.** A pool has $n = 5$ samples with $c = 2$ correct. Compute pass@2 by enumeration and by the formula, and compare with the naive plug-in estimate. Here $n = 5$ is the pool size, $c = 2$ is the correct count, and $k = 2$ is the tries kept.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Enumerate the $\binom{5}{2} = 10$ pairs. Label the correct samples A and B and the incorrect ones C, D, E. The all-wrong pairs are CD, CE, DE — three pairs. So 7 of 10 pairs contain a correct sample, and pass@2 $= 0.7$. By the formula: $1 - \binom{3}{2}/\binom{5}{2} = 1 - 3/10 = 0.7$. By the product form: $1 - \frac{3}{5} \times \frac{2}{4} = 1 - 0.3 = 0.7$. The naive plug-in gives $1 - (1 - 2/5)^2 = 1 - 0.36 = 0.64$.

**Answer.** pass@2 $= 0.7$; naive $= 0.64$.

**What this teaches.** The three computations — enumeration, binomial ratio, product form — are the same number three ways, and the naive formula is a fourth number that answers a different question. If you can enumerate the pairs, you can check any implementation against your own counting.

</details>

### Q2 · Calculation: the whole curve from one pool

**Question.** For the pool $n = 5$, $c = 2$, compute pass@k for $k = 1, 2, 3, 4, 5$. At which $k$ does the estimate first reach $1.0$, and why? Here $n = 5$ is the pool size, $c = 2$ is the correct count, and $k$ is the tries kept.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Use the product form. For $k = 1$: $1 - 3/5 = 0.4$. For $k = 2$: $1 - \frac{3}{5} \times \frac{2}{4} = 1 - 0.3 = 0.7$. For $k = 3$: $1 - \frac{3}{5} \times \frac{2}{4} \times \frac{1}{3} = 1 - 0.1 = 0.9$. For $k = 4$: the all-wrong product would need a fourth wrong sample, but only 3 wrong samples exist, so the all-wrong probability is $0$ and pass@4 $= 1.0$.

For $k = 5$: also $1.0$. Verify with code: `pass_at_k(5, 2, 3)` returns $0.9$ and `pass_at_k(5, 2, 4)` returns $1.0$.

**Answer.** $0.4$, $0.7$, $0.9$, $1.0$, $1.0$. First reaches $1.0$ at $k = 4$, because $k$ exceeds $n - c = 3$, the number of wrong samples.

**What this teaches.** The estimate reaches $1.0$ by arithmetic, not by model quality. Whenever you see pass@k $= 1.0$, ask for $n$, $c$, and $k$ before celebrating.

</details>

### Q3 · Coding: implement and test the estimator

**Question.** Implement `pass_at_k(n, c, k)` and add tests for the worked values plus one invalid input.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): validate the inputs, return $1.0$ early when $n - c < k$, otherwise compute $-\text{expm1}$ of the summed $\log 1p$ terms. The tests in [test_lab.py](test_lab.py) check `pass_at_k(5,2,2) == 0.7`, `pass_at_k(5,2,1) == 0.4`, `pass_at_k(5,0,2) == 0`, `pass_at_k(5,2,4) == 1`, and `pass_at_k(3,1,4)` raising `ValueError`. Add a test of your own for the boolean rejection: `pass_at_k(5, True, 2)` must raise `ValueError`, because the guard uses `type(x) is not int` and `True` is not an integer count.

```python
def test_bool_rejected(self):
    with self.assertRaises(ValueError):
        pass_at_k(5, True, 2)
```

**What this teaches.** The guard clause is part of the contract, not decoration. A test that only checks correct values cannot catch an implementation that silently accepts impossible inputs. Negative tests — tests that something *must* fail — are how you prove the guard works.

</details>

### Q4 · Intermediate: unbiasedness on a small case

**Question.** Show by direct calculation that the estimator is unbiased for $n = 2$, $k = 1$, when each sample is correct independently with probability $p = 0.5$. Here $n = 2$ is the pool size, $k = 1$ is the tries kept, and $p = 0.5$ is the per-sample success probability.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** With $k = 1$, the estimator is $1 - \binom{2-c}{1}/\binom{2}{1} = 1 - (2 - c)/2 = c/2$. The count $c$ is binomial with $n = 2$ and $p = 0.5$: $c = 0$ with probability $0.25$, $c = 1$ with probability $0.5$, $c = 2$ with probability $0.25$.

The estimator takes values $0$, $0.5$, $1$ with those probabilities, so its expectation is $0 \times 0.25 + 0.5 \times 0.5 + 1 \times 0.25 = 0.25 + 0.25 = 0.5$. The quantity being estimated is $1 - (1 - p)^k = 1 - 0.5 = 0.5$. They match. The estimator is unbiased on this case, even though any single pool gives $0$, $0.5$, or $1$ — never $0.5$ from a pool with $c = 0$ or $c = 2$.

**Answer.** Expected value $0.5$, matching $1 - (1 - p)^k = 0.5$.

**What this teaches.** Unbiasedness is a property of the average over pools, not of any single pool. A single small pool gives a coarse estimate — here only three possible values — and the variance is the price of a small $n$.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that reporting pass@k actually helps a team choose between two models, rather than merely changing the numbers?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a task suite with a fixed test harness and a fixed sampling temperature. For each model, draw $n = 100$ samples per problem with a fixed seed, count $c$ per problem, and compute pass@1, pass@5, and pass@10 as macro averages over problems. Then deploy each model's actual selection rule — first sample, majority vote, or verifier — on the same pools, and record the deployed accuracy alongside the pass@k ceiling.

Report the ceiling, the deployed number, and the gap for each model, plus the pool sizes and the aggregation. Then repeat with a second seed and check that the ranking of the models is stable. If model A beats model B on pass@10 but loses on deployed accuracy, the ranking by pass@k is misleading for deployment, and the report must say so.

**Limits.** This experiment measures sampling and selection on a frozen suite, not live-model quality. Correlated samples can make the ceiling optimistic, the test suite can be gamed, and a macro average over easy problems can hide failure on hard ones. State these limits in the report, alongside the results, and do not present a pass@k ranking as a deployment ranking without the selector's number beside it.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

pass@k is the probability that at least one of $k$ tries is correct, computed without replacement from a fixed pool: $1 - \binom{n-c}{k}/\binom{n}{k}$, where $n$ is the pool size, $c$ is the correct count, and $k$ is the tries kept. The naive with-replacement formula $1 - (1 - c/n)^k$ answers a different question and always underestimates, by $0.06$ on the five-sample pool and by $0.0073$ on the hundred-sample pool.

The estimator is unbiased for $1 - (1 - p)^k$ when the samples are exchangeable, but unbiased does not mean low-variance, and correlated samples make the ceiling optimistic. One pool serves every $k$, the gains diminish with each extra try, and the estimate hits $1.0$ by arithmetic as soon as $k$ exceeds the number of wrong samples.

The number measures availability, not selection: a correct sample in the pile is not a correct answer shipped. And the report is only honest with $n$, $c$, $k$, the pool size, and the aggregation stated alongside the estimate.

**Self-check.** Can you enumerate the ten pairs for $n = 5$, $c = 2$ and explain why three of them are all wrong? Can you compute pass@k by the product form without the binomial coefficients? Can you explain why the naive formula underestimates, and when the gap is largest?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 62-pass-at-k --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into correlated samples, estimator variance, and a layered experiment. Lesson 63 turns from measuring candidates to scoring them against each other — the point where a correct sample in the pile has to be found, not just counted.
