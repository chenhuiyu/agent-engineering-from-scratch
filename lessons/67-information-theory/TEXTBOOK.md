# Information theory: entropy, cross-entropy, and the direction of KL

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 49 and 66, especially the PPO objective (Lesson 49) and masked NLL (Lesson 66)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have computed entropy and KL divergence by hand and in code, and you will know exactly why KL is not symmetric. Second pass: Sections 5–9, then read the [deep dive](DEEP_DIVE.md) and change one variable at a time.

The mathematics in Sections 6 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the infinity in the code will feel earned rather than arbitrary.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a measure of surprise](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the measurement](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why is KL never negative?](#chapter-section-6)
- [7. From code to geometry: temperature and the entropy curve](#chapter-section-7)
- [8. The mathematics of the chain rule](#chapter-section-8)
- [9. The cost of estimating from samples](#chapter-section-9)
- [10. Three ways to compare two distributions](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a measure of surprise

A model assigns zero probability to a real event. Why can reversing KL turn infinity into a finite value?

![Three-panel example: True distribution — P = (½, ½) — Either outcome can occur / Model distribution — Q = (1, 0) — It assigns zero to outcome two / Reverse the direction — KL(P∥Q) = infinity — Reverse KL is finite: ln 2](../../docs/diagrams/textbook/67-mobile-example.svg)
**Figure 67.1.** Reverse KL is finite: ln 2.

Imagine two weather forecasters. The first one always says there is a 50 percent chance of rain. The second one says there is a 90 percent chance of rain today and a 10 percent chance tomorrow. On a day when it rains, which forecaster was better? The first one assigned probability $0.5$ to the rain. The second one assigned probability $0.9$. The second one was more confident, and it was right, so it deserves the better score.

Now suppose it does not rain. The first forecaster still assigned $0.5$ to the dry outcome. The second one assigned only $0.1$ to it. The second forecaster was confident and wrong, and its score should be much worse than the first one's. Confidence is only a virtue when it is right. When it is wrong, confidence is the thing that gets punished hardest.

That is the whole subject of this chapter: how to score a probability distribution against reality, and what the score means. The loss from Lesson 66 — the negative log-likelihood of the true token — is one such score. This chapter builds the family it belongs to: entropy, which measures how uncertain a distribution is; cross-entropy, which measures how well one distribution predicts samples from another; and KL divergence, which measures how much extra you pay for using the wrong distribution. Three formulas, one family, and a direction that trips up almost everyone the first time.

> **Key idea.** Entropy measures uncertainty, cross-entropy measures prediction, and KL divergence measures the price of being wrong about the distribution. KL has a direction: the price of using $q$ when the truth is $p$ is not the price of using $p$ when the truth is $q$. If you remember one sentence from this chapter, remember that one.

That direction is the whole chapter, stated in advance. A distribution that puts probability where the truth is not pays for it. A distribution that spreads probability where the truth is concentrated pays differently. The two prices are different numbers, and confusing them is the single most common error in this chapter — in code, in papers, and in training objectives.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the KL divergence will look like a distance, when it is not one.

### distribution

A distribution, written $p$, is a list of non-negative numbers that sum to $1$. Here $p_i$ is the probability of outcome $i$, each $p_i$ satisfies $p_i \geq 0$, and the sum over all outcomes satisfies $\sum_i p_i = 1$. A distribution that does not sum to $1$ is not a distribution, and every formula in this chapter assumes the inputs are ones. The code in Section 4 checks this before any arithmetic happens.

### entropy

The entropy of a distribution $p$, written $H(p)$, is $H(p) = -\sum_i p_i \log p_i$, where $p_i$ is the probability of outcome $i$ and $\log$ is the natural logarithm. Here the sum runs over all outcomes, and any term with $p_i = 0$ contributes $0$, because $0 \log 0$ is defined to be $0$.

Entropy measures uncertainty: a distribution concentrated on one outcome has entropy near $0$, and a uniform distribution over $V$ outcomes has entropy $\log V$, the maximum possible. With natural logs the unit is the nat; with base-2 logs the unit is the bit.

### cross-entropy

The cross-entropy of distributions $p$ and $q$, written $H(p, q)$, is $H(p, q) = -\sum_i p_i \log q_i$, where $p_i$ is the true probability of outcome $i$ and $q_i$ is the model's probability of it. Here $p$ is the distribution the samples come from and $q$ is the distribution doing the predicting.

Cross-entropy is the expected negative log-likelihood: if you draw samples from $p$ and score them under $q$, the average score is $H(p, q)$. Lesson 66's NLL is the special case where $p$ puts all its probability on one token.

### KL divergence

The KL divergence from $q$ to $p$, written $D_{\text{KL}}(p \| q)$, is $D_{\text{KL}}(p \| q) = \sum_i p_i \log \frac{p_i}{q_i}$, where $p_i$ is the true probability of outcome $i$, $q_i$ is the model's probability of it, and the sum runs over outcomes with $p_i > 0$. Here $p$ is the reference distribution and $q$ is the approximation.

The KL divergence is the extra cost of using $q$ instead of $p$: it satisfies $H(p, q) = H(p) + D_{\text{KL}}(p \| q)$, and it is always at least $0$. It is not symmetric, and it is not a distance.

### support

The support of a distribution is the set of outcomes with positive probability. Here an outcome is in the support of $p$ when $p_i > 0$. The support matters because the KL divergence is infinite when $q$ assigns probability $0$ to an outcome that $p$ assigns positive probability to: the term $p_i \log \frac{p_i}{0}$ is infinite. An outcome with $p_i = 0$ contributes nothing, whatever $q$ says about it. Support mismatch is the reason the code returns infinity instead of a number.

Notice what is missing from these definitions. There is no model, no training loop, no sampling. That is deliberate. This chapter isolates the measurement itself — three formulas on two lists of numbers — and studies it until it is boring. Training uses these measurements everywhere, and Section 9 says exactly where.

One more distinction, because it prevents a common confusion later: **entropy is a property of one distribution, KL is a comparison of two**. Asking for "the KL divergence of a distribution" is meaningless; KL always has two arguments and a direction. Asking for "the entropy of a prediction" is meaningful, and it is a different question from asking whether the prediction is right.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us compute everything by hand for one pair of distributions. Take $p = [0.5, 0.5]$ and $q = [0.9, 0.1]$. Here $p$ is the true distribution — a fair coin — and $q$ is the model's distribution, which is confident that the first outcome will happen. Work each quantity slowly, because every later section refers back to these numbers.

![Two bar charts: p splits 0.5 and 0.5, q splits 0.9 and 0.1](../../docs/diagrams/textbook/67-info-bars.svg)
**Figure 67.2.** p is the fair truth, 0.5 and 0.5; q is confident, 0.9 and 0.1. The arrow marks the gap: where the truth says 0.5, q says 0.9.

**Entropy of $p$.** $H(p) = -(0.5 \log 0.5 + 0.5 \log 0.5) = -\log 0.5 = \log 2 \approx 0.6931$ nats. In bits, that is exactly $1$ bit: a fair coin carries one bit of uncertainty. This is the same $\log 2$ from Lesson 66, and it is no coincidence. The loss of a uniform model over two items is the entropy of the uniform distribution over two items.

**Entropy of $q$.** $H(q) = -(0.9 \log 0.9 + 0.1 \log 0.1)$. Now $\log 0.9 \approx -0.1054$ and $\log 0.1 \approx -2.3026$, so $H(q) \approx 0.9 \times 0.1054 + 0.1 \times 2.3026 \approx 0.0948 + 0.2303 \approx 0.3251$ nats. The confident distribution has less than half the entropy of the fair coin. It is less uncertain, because it has placed most of its probability on one outcome.

**Cross-entropy $H(p, q)$.** $H(p, q) = -(0.5 \log 0.9 + 0.5 \log 0.1) \approx 0.5 \times 0.1054 + 0.5 \times 2.3026 \approx 0.0527 + 1.1513 \approx 1.2040$ nats. This is the expected loss when samples come from the fair coin $p$ and are scored under the confident model $q$. It is much larger than the entropy of $p$, because half the time the coin lands on the outcome $q$ thought was unlikely, and $q$ pays $-\log 0.1 \approx 2.3026$ for those samples.

**KL divergence $D_{\text{KL}}(p \| q)$.** $D_{\text{KL}}(p \| q) = 0.5 \log \frac{0.5}{0.9} + 0.5 \log \frac{0.5}{0.1} \approx 0.5 \times (-0.5878) + 0.5 \times 1.6094 \approx -0.2939 + 0.8047 \approx 0.5108$ nats. Check the decomposition: $H(p) + D_{\text{KL}}(p \| q) \approx 0.6931 + 0.5108 = 1.2039$, which matches the cross-entropy $1.2040$ up to rounding. The decomposition is not a coincidence. It is an identity, and Section 6 proves it.

**The reverse direction.** $D_{\text{KL}}(q \| p) = 0.9 \log \frac{0.9}{0.5} + 0.1 \log \frac{0.1}{0.5} \approx 0.9 \times 0.5878 + 0.1 \times (-1.6094) \approx 0.5290 - 0.1609 \approx 0.3681$ nats. The two directions differ: $0.5108$ against $0.3681$. The price of using $q$ when the truth is $p$ is larger than the price of using $p$ when the truth is $q$, because $q$ is confident about an outcome that $p$ treats as a coin flip, and confidence in the wrong place is expensive.

Neither number is "the" KL divergence. There are two, and the direction is part of the answer.

**Perplexity.** The perplexity of the cross-entropy is $\exp(1.2040) \approx 3.333$. Read it as "the model is as uncertain as if it were choosing between $3.333$ equally likely items" — even though there are only two outcomes. Perplexity can exceed the number of outcomes, because it measures the model's mismatch with the truth, not the number of choices. A perplexity of $3.333$ on a two-outcome problem is the signature of a confident model being wrong half the time.

| Quantity | Symbol | Value |
|---|---|---|
| Entropy of $p$ | $H(p)$ | $0.6931$ nats |
| Entropy of $q$ | $H(q)$ | $0.3251$ nats |
| Cross-entropy | $H(p, q)$ | $1.2040$ nats |
| KL, forward | $D_{\text{KL}}(p \| q)$ | $0.5108$ nats |
| KL, reverse | $D_{\text{KL}}(q \| p)$ | $0.3681$ nats |
| Perplexity | $\exp(H(p, q))$ | $3.333$ |

Three things in this table deserve attention.

First, **cross-entropy is larger than either entropy**. It is $1.2040$, while $H(p) \approx 0.6931$ and $H(q) \approx 0.3251$. That is not an accident of these numbers. Cross-entropy is the entropy of the truth plus the price of the mismatch, and the price is never negative. The best possible cross-entropy for samples from $p$ is $H(p)$ itself, achieved when $q = p$. Any other $q$ pays more.

Second, **the two KL directions answer different questions**. $D_{\text{KL}}(p \| q) \approx 0.5108$ asks: if the truth is $p$, how much do I lose by predicting with $q$? $D_{\text{KL}}(q \| p) \approx 0.3681$ asks the reverse. In training, the direction is fixed by the setup: the data distribution is $p$, the model is $q$, and the loss is $D_{\text{KL}}(p \| q)$ plus a constant. Swapping the arguments optimizes a different objective, and Section 10 explains what changes.

Third, **the entropy of $q$ is not a score**. $H(q) \approx 0.3251$ says the model is confident. It does not say the model is right. A model can be perfectly confident and perfectly wrong — $q = [1, 0]$ against $p = [0, 1]$ has entropy $0$ and infinite KL divergence. Confidence and correctness are different quantities, and this chapter keeps them in separate columns for exactly that reason.

<a name="chapter-section-4"></a>

## 4. Building the measurement

Here is the complete teaching implementation. It is eight lines long, and you should read every one of them, because there is nothing else hiding behind it — no model, no sampling, no hidden state.

```python
def information(p, q):
    import math
    if not p or len(p) != len(q) or any(not math.isfinite(x) or x < 0 for x in (*p, *q)) or not all(math.isclose(sum(v), 1, abs_tol=1e-9) for v in (p, q)):
        raise ValueError("invalid distributions")
    entropy = -sum(x * math.log(x) for x in p if x > 0)
    if any(x > 0 and y == 0 for x, y in zip(p, q)):
        return entropy, math.inf
    return entropy, sum(x * (math.log(x) - math.log(y)) for x, y in zip(p, q) if x > 0)
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause checks the inputs before any arithmetic happens. `not p` rejects an empty distribution: a list with no outcomes has no entropy. `len(p) != len(q)` requires the two distributions to have the same number of outcomes, because comparing distributions over different outcome sets is meaningless. The `any(...)` check requires every entry to be finite and non-negative: here a negative probability is a caller error, and a `NaN` or infinite entry would silently poison every sum.

Finally, `math.isclose(sum(v), 1, abs_tol=1e-9)` requires each distribution to sum to $1$ within a tolerance of $10^{-9}$: here $1$ is the total probability, and the tolerance exists because floating-point sums of probabilities are rarely exactly $1$. Anything failing these checks raises `ValueError("invalid distributions")` before a number is ever returned.

The next line is the entropy: `entropy = -sum(x * math.log(x) for x in p if x > 0)`. Here $x$ runs over the probabilities in $p$, and the `if x > 0` filter is the $0 \log 0 = 0$ convention from Section 2, expressed as code. Without the filter, $\log 0$ would raise an error on the first zero probability.

With it, zero-probability outcomes contribute nothing, exactly as the mathematics requires. For $p = [0.5, 0.5]$ this gives $-(0.5 \log 0.5 + 0.5 \log 0.5) = \log 2 \approx 0.6931$.

Then comes the support check, and its position is the most important line in the function: `if any(x > 0 and y == 0 for x, y in zip(p, q)): return entropy, math.inf`. Here $x$ is the true probability and $y$ is the model's probability. If any outcome has positive true probability and zero model probability, the KL divergence is infinite, and the function returns it immediately — along with the entropy, which is still finite and meaningful.

The infinity is not an error. It is the mathematically correct answer, returned as a value so that the caller can decide what to do with it. A model that says an event is impossible, when the event actually happens, pays an infinite price. The code says so plainly instead of crashing or returning a large finite number that would hide the support mismatch.

The last line is the KL divergence itself: `sum(x * (math.log(x) - math.log(y)) for x, y in zip(p, q) if x > 0)`. Here $x$ is the true probability, $y$ is the model's probability, and the difference of logarithms is $\log \frac{x}{y}$, written as a subtraction because that is how the computation is most stable: the ratio $\frac{x}{y}$ can overflow when $y$ is tiny, while the difference of two logarithms cannot.

The `if x > 0` filter again excludes zero-probability outcomes, which contribute $0$ to the sum. For $p = [0.5, 0.5]$ and $q = [0.9, 0.1]$ this gives $0.5108$, matching the hand computation in Section 3.

### Trying it with the worked pair

Run the pair from Section 3 through the function and check that the answers match your hand computation:

```python
h, k = information([.5, .5], [.5, .5])
assert h == math.log(2) and k == 0
assert information([1, 0], [0, 1]) == (0, math.inf)
```

The first assertion is the identity case from [test_lab.py](test_lab.py): a distribution compared with itself has entropy $\log 2$ and KL divergence $0$. The second assertion is the support-mismatch case: $p = [1, 0]$ puts all its probability on the first outcome, $q = [0, 1]$ puts all its probability on the second, so the entropy is $0$ — a certain distribution has no uncertainty — and the KL divergence is infinite, because $q$ says the event that actually happens is impossible. Run them with `python scripts/check.py 67-information-theory --exercise`.

### The research-free check: a peaked distribution

The [deep dive](DEEP_DIVE.md) poses a self-check that is worth doing here, because it shows the same arithmetic on a different pair. Take $p = [0.5, 0.5]$ and $q = [0.9, 0.1]$ and reverse them. The forward KL is $0.5108$ and the reverse KL is $0.3681$, and the cross-entropy in the forward direction is $1.2040$ with perplexity $3.333$. Verify the reverse direction in code:

```python
information([.9, .1], [.5, .5])
# (0.3250829733914482, 0.36806420716849714)
```

The entropy is now $H(q) \approx 0.3251$, the entropy of the confident distribution, and the KL divergence is $0.3681$, the reverse price. The two calls return different pairs because the two calls ask different questions. If your implementation returned the same KL in both directions, it would be computing something symmetric — and something wrong.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A measurement that only works when the distributions are clean is a demo. The interesting part of the design is the failure modes, because a training loop meets far more ragged distributions in production than clean ones. There are five failure modes in this chapter, and one silent danger outside the code.

**Invalid distributions.** An empty list, mismatched lengths, a negative entry, a non-finite entry, or entries that do not sum to $1$ all raise `ValueError("invalid distributions")` before any arithmetic. Each condition guards a different silent corruption. A distribution summing to $0.9$ would make every downstream number wrong by a factor nobody could trace. The test checks one of these: `information([.3], [1])` must raise `ValueError`, because the two lists have different lengths. Add a test of your own for a distribution that sums to $0.9$.

**Infinite KL divergence.** A model probability of $0$ where the true probability is positive makes the KL divergence infinite, and the function returns `math.inf` rather than raising. This is a design decision, not an oversight: infinity is the correct mathematical value, and returning it lets the caller distinguish "the model is infinitely wrong about one event" from "the inputs were malformed".

The test checks this: `information([1, 0], [0, 1])` must return `(0, math.inf)`. If your training loss ever returns infinity, check the support first — a zero model probability on a real event is the usual cause.

**Zero probabilities in the wrong place.** A zero in $p$ contributes nothing to either sum, whatever $q$ says. A zero in $q$ where $p$ is positive is the infinite case above. The asymmetry is the whole point, and the code expresses it twice: once in the `if x > 0` filters, and once in the support check.

If you remove the filters, the first zero probability raises a `math domain error` on $\log 0$, and the measurement fails on the most ordinary input of all — a distribution with a genuinely impossible outcome.

**Log base confusion.** Natural logarithms give nats; base-2 logarithms give bits. The two differ by a constant factor: $1$ nat equals $\log_2(e) \approx 1.4427$ bits, and $1$ bit equals $\log 2 \approx 0.6931$ nats. The entropy of a fair coin is $\log 2 \approx 0.6931$ nats and exactly $1$ bit — the same uncertainty, two units.

A KL divergence of $0.5108$ nats is about $0.7370$ bits. The numbers are meaningless without the unit, and the unit is a choice the code makes by calling `math.log` rather than `math.log2`. This chapter uses nats throughout, because the calculus in Section 6 is cleaner in natural logs. If you compare a number from this chapter with a number from a paper that uses bits, convert first.

**Comparing distributions over different outcomes.** The guard requires equal lengths, but equal length is not the same as equal meaning. Two distributions over two outcomes are comparable only when the outcomes are the same two outcomes in the same order. If $p$ is over {rain, dry} and $q$ is over {heads, tails}, the code will happily compute a number, and the number will be meaningless. The code cannot detect this. Only the caller can, by keeping the outcome sets aligned.

> **Common mistake.** Treating KL divergence as a distance and swapping its arguments. $D_{\text{KL}}(p \| q) \approx 0.5108$ and $D_{\text{KL}}(q \| p) \approx 0.3681$ are different numbers for the same pair, and the training loss uses one of them, not the average. If you swap the arguments, you optimize a different objective: one that punishes the model for spreading probability where the truth has none, instead of punishing it for missing probability where the truth has some. Section 10 explains what each direction does.

**The silent danger: the empirical distribution.** Nothing in this chapter's code checks whether $p$ is the true distribution or an empirical estimate from a finite sample. In practice $p$ is almost always an estimate — a histogram of observed outcomes — and an empirical distribution assigns probability $0$ to every outcome that did not appear in the sample.

If the true distribution gives that outcome positive probability, the empirical KL is infinite, or the empirical entropy is too small, and the measurement is wrong in a way the code cannot see. Smoothing — adding a small count to every outcome — is the standard response, but smoothing changes the distribution, and the smoothed measurement is a measurement of a different $p$. Section 9 returns to this, because it is the most expensive silent bug in this chapter.

<a name="chapter-section-6"></a>

## 6. The hard question: why is KL never negative?

So far we have used the fact that KL divergence is at least $0$. Now let us prove it, because the proof is where the direction of KL stops looking like a convention and starts looking like a theorem.

The proof rests on one inequality about the logarithm: for every positive $x$, $\log x \leq x - 1$, where $\log$ is the natural logarithm and $x$ is any positive number. Equality holds only at $x = 1$. The logarithm sits below its tangent line at $x = 1$, touching it only there.

You can verify it numerically: at $x = 0.5$, $\log 0.5 \approx -0.6931$ and $0.5 - 1 = -0.5$, and $-0.6931 \leq -0.5$. At $x = 2$, $\log 2 \approx 0.6931$ and $2 - 1 = 1$, and $0.6931 \leq 1$.

![The log x curve below its tangent x minus 1, with the gap shaded](../../docs/diagrams/textbook/67-info-log-tangent.svg)
**Figure 67.3.** log x sits below its tangent x − 1, touching only at x = 1. The shaded slack between them is exactly the gap that makes KL divergence non-negative.

Now write the KL divergence with a minus sign in front, so the inequality can be applied:

$$-D_{\text{KL}}(p \| q) = \sum_i p_i \log \frac{q_i}{p_i}$$

Here $p_i$ is the true probability of outcome $i$, $q_i$ is the model's probability of it, and the sum runs over outcomes with $p_i > 0$. Apply the inequality $\log x \leq x - 1$ with $x = \frac{q_i}{p_i}$ to each term:

$$\sum_i p_i \log \frac{q_i}{p_i} \leq \sum_i p_i \left(\frac{q_i}{p_i} - 1\right) = \sum_i q_i - \sum_i p_i = 1 - 1 = 0$$

Here the sums run over outcomes with $p_i > 0$, and the last step uses the fact that both distributions sum to $1$: $\sum_i q_i = 1$ over the support of $p$ is at most $1$, so the right-hand side is at most $0$. That gives $-D_{\text{KL}}(p \| q) \leq 0$, which is $D_{\text{KL}}(p \| q) \geq 0$. This is Gibbs' inequality, and it holds for every pair of distributions.

Equality holds only when $\frac{q_i}{p_i} = 1$ for every outcome with $p_i > 0$ — that is, when $q = p$ on the support of $p$. The KL divergence is zero exactly when the model matches the truth wherever the truth has probability. Anywhere else, it is positive. That is the whole content of the theorem: the truth is the unique minimizer of cross-entropy, and every other distribution pays a positive price.

The same proof gives the decomposition from Section 3. Start from the cross-entropy and split the logarithm:

$$H(p, q) = -\sum_i p_i \log q_i = -\sum_i p_i \log p_i + \sum_i p_i \log \frac{p_i}{q_i} = H(p) + D_{\text{KL}}(p \| q)$$

Here $p_i$ is the true probability of outcome $i$, $q_i$ is the model's probability, $H(p)$ is the entropy of the truth, and $D_{\text{KL}}(p \| q)$ is the KL divergence. The first step adds and subtracts $\log p_i$ inside the sum; the second step collects the two pieces. The cross-entropy is the entropy plus the KL divergence, always, for every pair.

The entropy is the price of the uncertainty in the truth itself — irreducible, paid even by a perfect model. The KL divergence is the price of the mismatch — avoidable, paid only by a wrong model. Check it on the worked pair: $0.6931 + 0.5108 = 1.2039 \approx 1.2040$.

A concrete consequence: if you train a model by minimizing cross-entropy, you are minimizing the KL divergence plus a constant. The constant is $H(p)$, the entropy of the data, which the model cannot change. That is why the training loss of Lesson 66 and the KL divergence of this chapter are the same optimization in different clothes. Minimizing NLL is minimizing $D_{\text{KL}}(p \| q)$, up to the constant $H(p)$ that no model can touch.

<a name="chapter-section-7"></a>

## 7. From code to geometry: temperature and the entropy curve

The entropy is a shape, and the shape is worth seeing, because it explains what temperature does to a model — and temperature is the most commonly tuned knob in generation.

Take fixed logits $[2, 0]$ and a temperature $T$ that divides them before the softmax. At $T = 1$ the probabilities are about $[0.881, 0.119]$ and the entropy is about $0.3653$ nats. Lower the temperature to $T = 0.5$ and the logits become $[4, 0]$: the probabilities sharpen to about $[0.982, 0.018]$ and the entropy falls to about $0.0901$ nats.

Raise the temperature to $T = 2$ and the logits become $[1, 0]$: the probabilities flatten to about $[0.731, 0.269]$ and the entropy rises to about $0.5822$ nats. Raise it further to $T = 10$ and the logits become $[0.2, 0]$: the probabilities are about $[0.550, 0.450]$ and the entropy is about $0.6882$ nats, close to the maximum of $\log 2 \approx 0.6931$.

| Temperature $T$ | Probabilities | Entropy (nats) |
|---|---|---|
| $0.5$ | $[0.982, 0.018]$ | $0.0901$ |
| $1$ | $[0.881, 0.119]$ | $0.3653$ |
| $2$ | $[0.731, 0.269]$ | $0.5822$ |
| $10$ | $[0.550, 0.450]$ | $0.6882$ |

Read the table as a story about confidence. Low temperature sharpens the distribution: the model commits, entropy falls toward $0$, and the output becomes deterministic. High temperature flattens the distribution: the model hedges, entropy rises toward $\log 2$, and the output becomes a coin flip. Temperature is an entropy knob, and every sampling parameter that mentions "creativity" is, underneath, a statement about how much entropy the output should have.

The entropy curve for two outcomes has a shape worth memorizing. At $p = [1, 0]$ the entropy is $0$: certainty. At $p = [0.99, 0.01]$ it is about $0.0560$. At $p = [0.75, 0.25]$ it is about $0.5623$. At $p = [0.5, 0.5]$ it is $\log 2 \approx 0.6931$: the maximum.

The curve rises steeply from certainty and flattens near the middle, which means a small change in probability near the extremes changes the entropy a lot, while a small change near the middle changes it barely at all. A model that moves from $0.99$ to $0.9$ on its top outcome gains far more entropy than a model that moves from $0.6$ to $0.5$.

The KL divergence has its own geometry, and it is asymmetric in a way the table in Section 3 already showed. Fix $p = [0.5, 0.5]$ and move $q$ toward certainty: $q = [0.9, 0.1]$ gives $D_{\text{KL}}(p \| q) \approx 0.5108$, and $q = [0.99, 0.01]$ gives $D_{\text{KL}}(p \| q) \approx 1.6145$.

The price grows fast as $q$ becomes confident about the wrong thing, because the term $0.5 \log \frac{0.5}{0.01}$ grows like $-\log q_i$ as $q_i$ approaches $0$. In the reverse direction, $D_{\text{KL}}(q \| p)$ grows much more slowly: $q = [0.99, 0.01]$ against $p = [0.5, 0.5]$ gives only about $0.6371$ nats.

The forward KL punishes a model that assigns tiny probability to a real event; the reverse KL punishes it far less. That asymmetry is the reason the training direction matters, and Section 10 works through what each direction optimizes.

![Entropy hill peaking at 0.5 with a thermometer and four temperature dots](../../docs/diagrams/textbook/67-info-entropy-hill.svg)
**Figure 67.4.** Entropy peaks at p = 0.5 (log 2 ≈ 0.693 nats) and falls to 0 at certainty. The four temperatures climb the hill: T = 0.5 near the cold bottom, T = 10 near the hot peak.

Three quantities from this section are worth carrying into every training run. The entropy of the model's distribution says how uncertain it is. The KL divergence from the data distribution says how wrong it is. And the temperature says how much of the uncertainty is a choice rather than a property of the data. A model with low entropy can be right or wrong; a model with high KL is wrong whatever its entropy. Measure both, and do not let one stand in for the other.

<a name="chapter-section-8"></a>

## 8. The mathematics of the chain rule

Everything so far has been about one distribution. Now step back and extend the measurement to sequences, because an agent produces a trajectory — a sequence of actions — and the KL divergence of a trajectory is not the KL divergence of a single step.

Consider a two-step process. The first step has true distribution $p_1 = [0.5, 0.5]$ over outcomes $A$ and $B$, and model distribution $q_1 = [0.9, 0.1]$. The second step depends on the first: after $A$, the true distribution is $p_2 = [0.8, 0.2]$ and the model distribution is $q_2 = [0.5, 0.5]$; after $B$, both are $[0.5, 0.5]$. The joint true distribution over the four paths is $A,X: 0.4$, $A,Y: 0.1$, $B,X: 0.25$, $B,Y: 0.25$. The joint model distribution is $A,X: 0.45$, $A,Y: 0.45$, $B,X: 0.05$, $B,Y: 0.05$.

The chain rule for KL divergence says the KL of the joint distribution splits into the KL of the first step plus the expected KL of the second step, where the expectation is taken under the true distribution:

$$D_{\text{KL}}(p \| q) = D_{\text{KL}}(p_1 \| q_1) + \mathbb{E}_{p_1}[D_{\text{KL}}(p_2 \| q_2)]$$

Here $D_{\text{KL}}(p \| q)$ is the KL divergence of the joint distributions, $D_{\text{KL}}(p_1 \| q_1)$ is the KL divergence of the first step, $p_2$ and $q_2$ are the conditional distributions of the second step given the first outcome, and $\mathbb{E}_{p_1}$ is the expectation over the first outcome under the true distribution $p_1$. The expectation matters: the second-step KL is weighted by how often each first outcome actually happens, not by how often the model thinks it happens.

Check it by hand on the numbers above. The first-step KL is $D_{\text{KL}}(p_1 \| q_1) \approx 0.5108$, from Section 3. The second-step KL after $A$ is $0.8 \log \frac{0.8}{0.5} + 0.2 \log \frac{0.2}{0.5} \approx 0.3760 - 0.1833 \approx 0.1927$. The second-step KL after $B$ is $0$, because the two distributions agree.

The expectation under $p_1$ is $0.5 \times 0.1927 + 0.5 \times 0 = 0.0964$. The total is $0.5108 + 0.0964 \approx 0.6072$. Direct enumeration of the joint KL gives the same number: $0.4 \log \frac{0.4}{0.45} + 0.1 \log \frac{0.1}{0.45} + 0.25 \log \frac{0.25}{0.05} + 0.25 \log \frac{0.25}{0.05} \approx -0.0471 - 0.1504 + 0.4024 + 0.4024 \approx 0.6072$.

The two routes agree, as they must — the chain rule is an identity, not an approximation.

The same decomposition extends to any number of steps: the KL divergence of a trajectory is the sum over steps of the expected per-step KL, with each expectation taken under the true distribution over the history so far. That is why a per-step KL of $0.01$ nats over $100$ steps is a trajectory KL of about $1$ nat: small per-step errors accumulate linearly along the horizon, and a model that is slightly wrong at every step is very wrong by the end of a long trajectory.

Lesson 49's PPO objective constrains a single sampled action's ratio; the chain rule is the reason that constraint does not bound the trajectory KL, and the KL divergence of $0.227$ nats in that chapter's counterexample is a two-distribution version of the same lesson.

The chain rule also explains why the token-average KL and the trajectory KL are different measurements. The token-average KL fixes a state distribution — usually the distribution of states the model actually visits — and averages the per-step KL over it. The trajectory KL follows the true distribution forward through time, letting early errors change which states are visited later.

When the model and the truth disagree about the first step, they disagree about which second steps are even reachable, and the token average taken at the model's states will not see it. If you monitor KL during training, say which one you are monitoring. The number alone does not say.

<a name="chapter-section-9"></a>

## 9. The cost of estimating from samples

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what happens when the distributions are not given but estimated from samples — which is how every real measurement in this chapter is actually made.

Computing entropy or KL from known probabilities costs one pass over the outcomes: $O(V)$ operations for a vocabulary of size $V$, where $V$ is the number of outcomes. For a sequence of $T$ positions, the cost is $O(TV)$. That is cheap compared with the $O(BTV)$ cost of the loss in Lesson 66, and it is not the expensive part. The expensive part is that the probabilities are never known. They are estimated from a finite sample, and the estimate has error.

The empirical cross-entropy is the average negative log-likelihood over $n$ samples: $\hat{H}(p, q) = -\frac{1}{n} \sum_{i=1}^{n} \log q(x_i)$, where $x_i$ are samples drawn from $p$ and $q(x_i)$ is the model's probability of the sampled outcome. Here $n$ is the number of samples, and the hat marks an estimate rather than the true value.

The estimate is unbiased: its expectation over samples is the true cross-entropy $H(p, q)$. But its variance is the variance of $-\log q(x)$ divided by $n$, and that variance is large exactly when $q$ assigns tiny probabilities to some outcomes — because $-\log q(x)$ is enormous for those samples, and a single rare sample can move the average a lot.

A concrete consequence: if $q$ assigns probability $0.01$ to an outcome that $p$ produces half the time, then $-\log 0.01 \approx 4.605$ for half the samples, and the cross-entropy estimate jumps by about $2.3$ nats relative to a model that assigns $0.5$. The measurement is correct — the model really is that bad — but the estimate is noisy, and a small evaluation set will report a number that moves a lot from one sample to the next.

The fix is not a better formula. It is more samples, or a stratified evaluation that covers the rare outcomes deliberately.

The same sampling problem bites the entropy estimate in the other direction. The empirical entropy computed from a histogram underestimates the true entropy, because the histogram assigns probability $0$ to every outcome that did not appear in the sample, and those outcomes contribute $0$ to the sum instead of their true positive contribution.

With $n$ samples from a distribution over $V$ outcomes, the bias is roughly $\frac{V - 1}{2n}$ nats when $n$ is large relative to $V$ — the Miller-Madow correction — and it is much worse when $n$ is small relative to $V$. A vocabulary of $V = 128000$ items estimated from $n = 1000$ samples is not an entropy measurement. It is a measurement of the sample.

The honest summary of this section is one paragraph: the formulas are cheap and the samples are expensive, the cross-entropy estimate is unbiased but noisy when the model is confidently wrong, and the entropy estimate is biased downward whenever the sample is small relative to the vocabulary. Report the sample size next to every number, and do not compare an entropy measured on $100$ samples with one measured on $100000$.

<a name="chapter-section-10"></a>

## 10. Three ways to compare two distributions

Three ways of comparing distributions sit on the same spectrum, and choosing between them is easier once you have seen KL working. They differ in one thing: what they punish.

**Forward KL**, $D_{\text{KL}}(p \| q)$, is the training direction: the truth is $p$, the model is $q$, and the loss is the cross-entropy $H(p, q) = H(p) + D_{\text{KL}}(p \| q)$. It punishes the model severely for assigning tiny probability to an event that actually happens, because the term $p_i \log \frac{p_i}{q_i}$ grows like $-\log q_i$ as $q_i$ approaches $0$.

It punishes the model mildly for spreading probability where the truth has none, because those outcomes have $p_i = 0$ and contribute nothing. A model trained with forward KL covers the truth: it would rather spread probability too widely than miss a real event. Its weakness is the one from Section 3: it tolerates a model that hedges everywhere, because hedging is cheap under this direction.

**Reverse KL**, $D_{\text{KL}}(q \| p)$, is the opposite direction: the model is $q$ and the truth is $p$, and the expectation is taken under the model. It punishes the model severely for assigning large probability to an event the truth says is rare, because the term $q_i \log \frac{q_i}{p_i}$ is large when $q_i$ is large and $p_i$ is small.

It punishes the model mildly for missing a real event, because an event the model assigns no probability to contributes nothing to an expectation under the model. A model trained with reverse KL seeks a mode: it would rather commit to one likely outcome and ignore the rest than spread itself thin.

Its weakness is the mirror image: it tolerates a model that ignores real but less likely outcomes entirely.

**Jensen-Shannon divergence** is the symmetric compromise. Let $m = \frac{p + q}{2}$ be the average distribution, where $p$ and $q$ are the two distributions being compared. Then $D_{\text{JS}}(p \| q) = \frac{1}{2} D_{\text{KL}}(p \| m) + \frac{1}{2} D_{\text{KL}}(q \| m)$. Here $m$ is the midpoint distribution and the two KL terms are the forward and reverse divergences to that midpoint.

For $p = [0.5, 0.5]$ and $q = [0.9, 0.1]$, the midpoint is $m = [0.7, 0.3]$, the two KL terms are about $0.0872$ and $0.1163$, and the Jensen-Shannon divergence is about $0.1017$ nats. It is symmetric, it is always finite, and with base-2 logarithms it is bounded by $1$ bit.

Its weakness is that it is not the training loss: no standard training objective minimizes Jensen-Shannon divergence directly, and a small Jensen-Shannon value does not tell you which direction the mismatch lies in.

A fourth number is worth knowing for diagnosis, even though it is not a training objective: the **total variation** distance, $D_{\text{TV}}(p, q) = \frac{1}{2} \sum_i |p_i - q_i|$, where $p_i$ and $q_i$ are the probabilities of outcome $i$. For $p = [0.5, 0.5]$ and $q = [0.9, 0.1]$ it is $0.5 \times (0.4 + 0.4) = 0.4$.

Total variation is symmetric, it is a genuine distance, and it has a direct meaning: it is the largest difference in probability the two distributions assign to any single event. Its weakness is that it is not differentiable in a useful way, so it is a diagnostic, not a loss.

These four compose in practice, not in code: forward KL is the training loss, reverse KL is the diagnostic for mode-seeking, Jensen-Shannon is the symmetric summary for reporting, and total variation is the interpretable check. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Train with forward KL, because the data is the truth and the model is the approximation. Diagnose with reverse KL and total variation, because they show which kind of mistake the model is making. Report Jensen-Shannon when you need one symmetric number, and say which direction the training used.

The common failure is the reverse: swapping the arguments of the training loss and wondering why the model became overconfident and narrow, or quoting a symmetric number while the training quietly optimized an asymmetric one. The direction is part of the objective. Write it down.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real training runs.

> **Misunderstanding 1 — "KL divergence is a distance."** No. A distance is symmetric and satisfies the triangle inequality. KL is neither: $D_{\text{KL}}(p \| q) \approx 0.5108$ and $D_{\text{KL}}(q \| p) \approx 0.3681$ for the same pair, and there is no triangle inequality. It is a directed price, not a distance. Use total variation or Jensen-Shannon when you need symmetry.

> **Misunderstanding 2 — "Low entropy means the model is right."** No. Low entropy means the model is confident. A model can be perfectly confident and perfectly wrong: $q = [1, 0]$ against $p = [0, 1]$ has entropy $0$ and infinite KL divergence. Confidence is a property of one distribution. Correctness is a comparison of two.

> **Misunderstanding 3 — "Cross-entropy and KL divergence are the same thing."** No. They differ by the entropy of the truth: $H(p, q) = H(p) + D_{\text{KL}}(p \| q)$. Minimizing one minimizes the other, because $H(p)$ is a constant the model cannot change — but the numbers are different, and a cross-entropy of $1.2040$ on data with entropy $0.6931$ means a KL divergence of $0.5108$, not $1.2040$. Report which one you measured.

> **Misunderstanding 4 — "Perplexity is the number of choices the model faces."** No. Perplexity is the exponential of the cross-entropy, and it can exceed the number of outcomes: $3.333$ on a two-outcome problem. It measures effective uncertainty including mismatch, not the size of the vocabulary. A perplexity above the vocabulary size is a symptom of a confident model being wrong, not of a large vocabulary.

> **Misunderstanding 5 — "KL divergence of zero means the distributions are identical."** Almost, but not quite. KL divergence of zero means the distributions agree wherever the truth has positive probability. If $p$ assigns probability $0$ to an outcome, $q$ can assign anything there and the KL divergence is still $0$. Agreement on the support of $p$ is what zero means — and in training, that is usually enough, because the data never shows the other outcomes.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing the measurement by hand before trusting code.

### Q1 · Beginner: entropy of three distributions

**Question.** Compute the entropy in nats of $p = [0.5, 0.5]$, $p = [1, 0]$, and $p = [1/3, 1/3, 1/3]$. Here $\log$ is the natural logarithm and the entropy is $H(p) = -\sum_i p_i \log p_i$.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** For $[0.5, 0.5]$: $-(0.5 \log 0.5 + 0.5 \log 0.5) = -\log 0.5 = \log 2 \approx 0.6931$. For $[1, 0]$: $-(1 \log 1 + 0) = 0$, because $\log 1 = 0$ and the zero term contributes $0$. For $[1/3, 1/3, 1/3]$: $-3 \times \frac{1}{3} \log \frac{1}{3} = \log 3 \approx 1.0986$. In bits, the three are $1$, $0$, and $\log_2 3 \approx 1.585$.

**Answer.** About $0.6931$, $0$, and $1.0986$ nats.

**What this teaches.** Entropy is largest for the uniform distribution and zero for a certain one. The uniform distribution over $V$ outcomes always has entropy $\log V$, which is the maximum possible — and the reason the loss of a uniform model in Lesson 66 is $\log V$.

</details>

### Q2 · Calculation: forward and reverse KL

**Question.** For $p = [0.5, 0.5]$ and $q = [0.9, 0.1]$, compute $D_{\text{KL}}(p \| q)$ and $D_{\text{KL}}(q \| p)$ by hand, and the cross-entropy $H(p, q)$. Here $D_{\text{KL}}(p \| q) = \sum_i p_i \log \frac{p_i}{q_i}$ and $H(p, q) = -\sum_i p_i \log q_i$.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The forward KL is $0.5 \log \frac{0.5}{0.9} + 0.5 \log \frac{0.5}{0.1} \approx 0.5 \times (-0.5878) + 0.5 \times 1.6094 \approx 0.5108$. The reverse KL is $0.9 \log \frac{0.9}{0.5} + 0.1 \log \frac{0.1}{0.5} \approx 0.9 \times 0.5878 + 0.1 \times (-1.6094) \approx 0.3681$. The cross-entropy is $-(0.5 \log 0.9 + 0.5 \log 0.1) \approx 1.2040$, which equals $H(p) + D_{\text{KL}}(p \| q) \approx 0.6931 + 0.5108 = 1.2039$ up to rounding.

**Answer.** Forward KL about $0.5108$ nats; reverse KL about $0.3681$ nats; cross-entropy about $1.2040$ nats.

**What this teaches.** The two directions are different numbers, and the decomposition $H(p, q) = H(p) + D_{\text{KL}}(p \| q)$ ties them together. If you got the reverse KL wrong, you probably used the forward formula with the arguments swapped in only one place. Write both sums out term by term.

</details>

### Q3 · Coding: implement and test the measurement

**Question.** Implement `information(p, q)` and add tests for the identity case, the infinite case, and one invalid input of your own.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): validate that both lists are non-empty, equal in length, finite, non-negative, and summing to $1$; compute the entropy with the $0 \log 0 = 0$ filter; return infinity when the support mismatches; otherwise return the KL divergence as a difference of logarithms.

The tests in [test_lab.py](test_lab.py) check the identity case — `information([.5, .5], [.5, .5])` must give entropy $\log 2$ and KL $0$ — and the infinite case — `information([1, 0], [0, 1])` must give `(0, math.inf)` — and one invalid case — `information([.3], [1])` must raise `ValueError`. Add a bad-sum test of your own:

```python
def test_bad_sum(self):
    with self.assertRaises(ValueError):
        information([.45, .45], [.5, .5])
```

**What this teaches.** The guard clause is part of the contract, not decoration. A test that only checks correct values cannot catch an implementation that silently accepts a distribution summing to $0.9$ or crashes on a zero probability. Negative tests — tests that something *must* fail — are how you prove the guards work.

</details>

### Q4 · Intermediate: the chain rule on a two-step tree

**Question.** First step: $p_1 = [0.5, 0.5]$, $q_1 = [0.9, 0.1]$. After the first outcome $A$, the second step has $p_2 = [0.8, 0.2]$ and $q_2 = [0.5, 0.5]$; after $B$, both are $[0.5, 0.5]$. Compute the joint KL divergence two ways: by the chain rule and by direct enumeration. Here the chain rule is $D_{\text{KL}}(p \| q) = D_{\text{KL}}(p_1 \| q_1) + \mathbb{E}_{p_1}[D_{\text{KL}}(p_2 \| q_2)]$.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The first-step KL is $0.5108$. The second-step KL after $A$ is $0.8 \log \frac{0.8}{0.5} + 0.2 \log \frac{0.2}{0.5} \approx 0.1927$; after $B$ it is $0$. The expectation under $p_1$ is $0.5 \times 0.1927 + 0.5 \times 0 = 0.0964$, so the chain rule gives $0.5108 + 0.0964 \approx 0.6072$. Direct enumeration over the four joint paths gives $0.4 \log \frac{0.4}{0.45} + 0.1 \log \frac{0.1}{0.45} + 0.25 \log \frac{0.25}{0.05} + 0.25 \log \frac{0.25}{0.05} \approx 0.6072$. The two routes agree.

**Answer.** About $0.6072$ nats both ways.

**What this teaches.** The trajectory KL is a sum of expected per-step KLs, and the expectation is under the truth, not the model. If you averaged the second-step KLs with the model's weights instead, you would get $0.9 \times 0.1927 = 0.1734$ for the second term — a different number answering a different question.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that monitoring KL divergence during training actually catches a broken run, rather than merely changing the numbers?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a small training run with a fixed dataset and a fixed number of steps. Run it twice: once with the correct advantage and learning rate, once with a corrupted advantage — the wrong sign on a fraction of samples — or a learning rate ten times too large.

Log the entropy of the model's output distribution, the forward KL divergence from the data distribution, and the mean reward at every step. The healthy run should show KL divergence staying small while reward rises. The corrupted run should show KL divergence growing fast while reward falls or stalls, and the KL curve should move before the reward curve does — that lead is what makes KL a useful early warning rather than a post-mortem.

If the KL curve does not move first, say so in the report rather than assuming the textbook is right.

**Limits.** A small training run establishes mechanism behavior, not production performance. It has a fixed dataset, no distribution shift across batches, no value network, and no advantage estimation error beyond the injected corruption. A real run has all four, and any of them can dominate the effect you are measuring. State these limits in the report, alongside the results, and do not present toy numbers as evidence about LLM training.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Entropy $H(p) = -\sum_i p_i \log p_i$ measures the uncertainty of one distribution: $0$ for a certain outcome, $\log V$ for a uniform distribution over $V$ outcomes. Cross-entropy $H(p, q) = -\sum_i p_i \log q_i$ measures how well $q$ predicts samples from $p$, and it splits exactly into the entropy plus the KL divergence, $H(p, q) = H(p) + D_{\text{KL}}(p \| q)$.

KL divergence $D_{\text{KL}}(p \| q) = \sum_i p_i \log \frac{p_i}{q_i}$ is never negative, is zero exactly when $q$ matches $p$ on the support of $p$, is infinite when $q$ says an event is impossible that $p$ says happens, and is not symmetric: $0.5108$ nats forward against $0.3681$ nats reverse for the worked pair.

Temperature is an entropy knob, the chain rule extends KL to trajectories as a sum of expected per-step terms, and forward KL is the training direction because the data is the truth and the model is the approximation. And the measurement is one component of training, not the whole trainer — the distributions are estimated from finite samples, the entropy estimate is biased downward, and the sample size belongs next to every number you report.

**Self-check.** Can you compute the entropy, cross-entropy, and both KL directions for $p = [0.5, 0.5]$ and $q = [0.9, 0.1]$ without looking at the table? Can you prove KL is non-negative from $\log x \leq x - 1$, including where equality holds? Can you explain why a model with entropy $0$ can still have infinite KL divergence, and what that implies about using entropy as a correctness score?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 67-information-theory --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into entropy, cross-entropy, and KL direction. Lesson 68 turns distributions into geometry: cosine similarity and the shape of embedding space.
