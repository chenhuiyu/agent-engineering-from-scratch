# Trace sampling: why the dashboard's error rate is lying to you

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 15, especially observability (Lesson 15); Lesson 18, sampling

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have computed a weighted error rate by hand and in code, and you will know exactly which number on the dashboard is wrong. Second pass: Sections 5–9, then run the research experiment in the deep dive and change one variable at a time.

The mathematics in Sections 6 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the division by $p$ will feel earned rather than arbitrary.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a weight](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the estimator](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why does dividing by $p$ work?](#chapter-section-6)
- [7. From code to variance](#chapter-section-7)
- [8. The mathematics of the weighted estimator](#chapter-section-8)
- [9. The cost of sampling, and what it buys](#chapter-section-9)
- [10. Four ways to report a rate, and what each one costs](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a weight

Four errors are sampled: two with inclusion probability 1 and two with probability .25. There were 100 requests. What is the estimated error rate?

![Three-panel example: Always kept — 2 ÷ 1 = 2 — Each sampled error counts once / Sparsely kept — 2 ÷ .25 = 8 — Each sampled error represents four / Population estimate — (2 + 8) ÷ 100 = 10% — Divide by total requests, not sample size](../../docs/diagrams/textbook/44-mobile-example.svg)
**Figure 44.1.** Divide by total requests, not sample size.

Imagine you run the observability system for a web service. A thousand requests arrive every minute, and you cannot afford to store all of their traces, so you sample: you keep every trace that ends in an error, and you keep one in ten of the traces that succeed. That is a sensible policy. Storage drops by nearly ninety percent, and the dashboard still shows the error rate. Except the dashboard is lying.

On Monday morning the dashboard says the error rate is $17\%$. The on-call engineer sees $17\%$, declares an incident, and wakes up three teams. The true error rate is $2\%$. Twenty requests out of a thousand failed, and nine hundred and eighty succeeded.

Here is what happened. Of the twenty errors, all twenty were kept, because the policy keeps every error. Of the nine hundred and eighty successes, about ninety-eight were kept, because the policy keeps one in ten. The stored sample has a hundred and eighteen traces, twenty of them errors. Twenty divided by a hundred and eighteen is about $17\%$.

The dashboard divided the errors it stored by the traces it stored, and both numbers are correct counts of the sample. The mistake is treating the sample as if it were the population: the errors were kept at full rate and the successes at a tenth of the rate, so the sample contains ten times too many errors relative to successes, and the raw rate is ten times too high — well, $8.5$ times too high, and Section 3 does the arithmetic exactly.

The fix is not to store more traces. The fix is to weight the ones you stored: each sampled error stands for one error, because errors were kept with probability $1$, and each sampled success stands for ten successes, because successes were kept with probability $0.1$.

> **Key idea.** A biased sample can still tell the truth, if you know the bias and correct for it. Each sampled trace stands for $1/p$ traces in the population, where $p$ is the probability it was kept. If you remember one sentence from this chapter, remember that one.

That is the whole idea. The rest of this chapter is the engineering that makes it exact: how the estimator is built, why the weighting is unbiased, how much noise the weighting adds, and what cannot be corrected at all — the traces that were never sampled in the first place.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later chapter about measurement will feel mysterious.

### population

The population is the complete set of requests the rate is about. In this chapter the population has size $N$, where $N$ is the number of requests — a thousand in the running example — and the true error rate is the number of errors in the population divided by $N$. The population is the thing you want to describe; the sample is the thing you actually have.

### inclusion probability

The inclusion probability, written $\pi_i$ or $p$, is the probability that request $i$ is kept in the sample. Here $i$ indexes one request, $\pi_i$ is that request's probability of being sampled, and the subscript $i$ matters because different requests can have different probabilities: errors kept with probability $1$, successes with probability $0.1$. A probability of $\pi_i = 1$ means the request is always kept; a probability of $\pi_i = 0$ means it is never kept, and Section 5 explains why that case cannot be corrected.

### Horvitz–Thompson estimator

The Horvitz–Thompson estimator reconstructs a population total from a sample by weighting each sampled unit by the inverse of its inclusion probability. In symbols, the estimated error total is $\hat{Y} = \sum_{i \in S} \frac{y_i}{\pi_i}$, where $S$ is the sample, $y_i$ is $1$ if request $i$ errored and $0$ otherwise, and $\pi_i$ is request $i$'s inclusion probability.

The estimated error rate is $\hat{Y} / N$: the estimated total divided by the known population size. Every sampled unit stands for $1/\pi_i$ units in the population, and the sum stands for the whole population.

### bias

Bias is the difference between what an estimator gives on average and the truth. In symbols, the bias of an estimator $\hat{\theta}$ for a quantity $\theta$ is $E[\hat{\theta}] - \theta$, where $E$ is the expected value over repeated sampling and $\theta$ is the true value. An estimator with zero bias is unbiased: on average, over many samples, it gives the truth.

The raw sampled rate has a bias of about $+15$ percentage points in the running example — it averages around $17\%$ when the truth is $2\%$ — and the Horvitz–Thompson rate has a bias of zero.

### variance

Variance is how much an estimator jumps around from sample to sample. In symbols, the variance of $\hat{\theta}$ is $E[(\hat{\theta} - E[\hat{\theta}])^2]$, the expected squared distance from its own average.

Notice what is missing from these definitions. There is no mention of a particular tracing system, no mention of a sampling policy, and no mention of a dashboard. That is deliberate. This chapter isolates one component — the weighted estimator — and studies it until it is boring.

One more distinction, because it prevents a common confusion later: **head sampling** decides whether to keep a trace before the trace finishes, so it cannot favor errors — it does not know yet whether the request will fail. **Tail sampling** decides after the trace finishes, so it can keep every error and one in ten successes, which is the policy in this chapter.

![Funnel: 1000 requests in, 118 sampled out; dashboard shouts 17% errors, truth is 2%](../../docs/diagrams/textbook/44-funnel.svg)

**Figure 44.2.** A thousand requests pour in (20 errors); only 118 come out (20 red, 98 gray), so the dashboard reads 17% errors while the truth is 2%.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us compute the rate by hand for the running example, and then for a smaller case that fits on one line. Fix the population at $N = 1000$ requests, with $20$ errors and $980$ successes, so the true error rate is $20 / 1000 = 0.02$, or $2\%$. Here $N = 1000$ is the population size, $20$ is the number of errors, and $0.02$ is the true rate.

The sampling policy keeps every error, so $\pi_i = 1$ for errors, and keeps one in ten successes, so $\pi_i = 0.1$ for successes.

The stored sample has $20$ errors and about $98$ successes: $980 \times 0.1 = 98$ in expectation, and the code was run on exactly this sample — twenty $(\text{True}, 1)$ pairs and ninety-eight $(\text{False}, 0.1)$ pairs. Here each pair is $(\text{error}, p)$, where $\text{error}$ is `True` if the request failed and $p$ is the probability that trace was kept. The sample size is $20 + 98 = 118$ traces.

The raw rate is the errors in the sample divided by the sample size: $20 / 118 \approx 0.1695$, or about $16.9\%$. The code was run on this sample and returns $0.1694915254237288$ for the raw rate — the division, done exactly, with no rounding until the last digit.

The Horvitz–Thompson rate is computed in two steps. First the estimated error total: each sampled error contributes $1 / 1 = 1$, and there are $20$ of them, so they contribute $20$; each sampled success contributes $0 / 0.1 = 0$, and there are $98$ of them, so they contribute $0$.

The estimated total is $20 + 0 = 20$. Then divide by the known population size: $20 / 1000 = 0.02$, or $2\%$. The code was run on this sample and returns exactly $0.02$. The weighted rate equals the true rate here, not approximately but exactly — because every error was kept, so the error total is not estimated at all; it is counted.

Section 7 explains why that makes the variance zero, and why that is a special case rather than the general rule.

| Quantity | Value | How it was computed |
|---|---|---|
| Population $N$ | 1000 | Known, not estimated |
| True errors | 20 | $20 / 1000 = 0.02$ |
| Sampled errors | 20 | Kept with $p = 1$ |
| Sampled successes | 98 | $980 \times 0.1$ in expectation |
| Sample size | 118 | $20 + 98$ |
| Raw rate | $0.1695$ | $20 / 118$ |
| HT total | 20 | $20 \times (1/1) + 98 \times (0/0.1)$ |
| HT rate | $0.02$ | $20 / 1000$ |

Now the smaller case, the one the lab tests second. The population is $N = 10$, and the sample has two traces: one error kept with $p = 0.25$ and one success kept with $p = 0.25$. The error contributes $1 / 0.25 = 4$ to the estimated total, and the success contributes $0 / 0.25 = 0$.

The estimated total is $4$, and the estimated rate is $4 / 10 = 0.4$. The code was run on this sample and returns exactly $0.4$. Read the $4$ as "this one sampled error stands for four errors in the population", because each sampled trace represents $1 / 0.25 = 4$ population traces.


Three things in this table deserve attention.

First, **the raw rate is wrong by a factor of about $8.5$, not by a little**. The bias is not a rounding error and not a small-sample wobble: $0.1695$ against a truth of $0.02$ is a systematic distortion, and it points the same way in every sample, because the sampling design favors errors in every sample.

Second, **the Horvitz–Thompson rate is exact here only because the errors were all kept**. If the errors had been sampled at $p = 0.5$ instead of $p = 1$, the estimated total would jump around from sample to sample, and the rate would be right on average but wrong on any given day.

Section 7 measures exactly how much it jumps: with errors sampled at $0.5$, the standard deviation of the estimated rate is $0.00447$, or about $0.45$ percentage points. The correction removes the bias; the variance is the price, and the price depends on the smallest inclusion probability.

Third, notice what the estimator needs and what it does not need. It needs the population size $N$ and the inclusion probability of every sampled trace, and it needs both to be known exactly. It does not need the inclusion probabilities of the traces that were not sampled, and it does not need to know how the sampling decision was made — only what probability each kept trace had. **Known probabilities and a known population are the whole contract.** If either is unknown, the estimator cannot be computed, and Section 5 is entirely about the ways that contract can break.

![Balance scale: twenty red errors times 1 balance ninety-eight gray successes times 10](../../docs/diagrams/textbook/44-balance.svg)

**Figure 44.3.** Twenty red errors weighted ×1 balance ninety-eight gray successes weighted ×10: 20 out of 1000 = 2%.

<a name="chapter-section-4"></a>

## 4. Building the estimator

Here is the complete estimator. It is fourteen lines long, and you should read every one of them, because there is nothing else hiding behind it — no tracing system, no dashboard, no hidden state.

```python
def estimate_error_rate(sample, population):
    import math
    if type(population) is not int or population <= 0:
        raise ValueError("positive population required")
    total, count = 0.0, 0
    for error, p in sample:
        if type(error) is not bool or not math.isfinite(p) or not 0 < p <= 1:
            raise ValueError("invalid observation")
        count += 1
        total += int(error) / p
    if count > population:
        raise ValueError("sample exceeds population")
    return total / population
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`if type(population) is not int or population <= 0` is the population guard. The population size must be an integer — `type(population) is not int` rejects floats, strings, and booleans alike — and it must be positive. A population of zero would make the final division a division by zero, and a negative population is meaningless. Anything failing this check raises `ValueError("positive population required")` before any arithmetic happens.

`total, count = 0.0, 0` initializes the two accumulators. `total` is the estimated error total, the sum of $y_i / \pi_i$ over the sample, and it starts at $0.0$ as a float, because the weights $1/p$ are floats. `count` is the number of observations processed, and it starts at $0$ as an integer. The two are counted separately because they are checked separately at the end: the total is divided by the population, and the count is compared against it.

`for error, p in sample:` iterates over the observations, unpacking each into an error flag and an inclusion probability. Each observation is a pair, and the unpacking assumes the pair has exactly two elements — a pair with three elements would raise a `ValueError` from the unpacking itself, which is the right failure for a malformed observation, though it carries a different message from the guard's.

`if type(error) is not bool or not math.isfinite(p) or not 0 < p <= 1` is the observation guard, and it checks three things in one line. First, the error flag must be a boolean: `type(error) is not bool` rejects `1` and `0`, because an integer error flag is a type error waiting to happen — `int(1)` is $1$ and `int(0)` is $0$, so the arithmetic would silently accept them, and the guard exists to refuse the silence.

Second, the probability must be finite: `math.isfinite(p)` rejects infinities and `NaN`, because a single non-finite probability would silently poison the total. Third, the probability must satisfy $0 < p \leq 1$: a probability of zero is rejected, because $1/0$ is a division by zero and a zero-probability trace is one that can never be sampled, which Section 5 shows cannot be corrected; a probability above one is rejected, because a probability above one is not a probability. Anything failing these checks raises `ValueError("invalid observation")` before the observation contributes to the total.

`count += 1` and `total += int(error) / p` are the accumulation. `int(error)` converts the boolean to $1$ or $0$ — `True` becomes $1$ and `False` becomes $0$ — and dividing by $p$ is the weighting: a sampled error with $p = 0.1$ contributes $10$ to the estimated total, because it stands for ten population members, and a sampled success contributes $0$ whatever its $p$, because $0 / p = 0$.

`if count > population` is the size guard. The sample cannot contain more observations than the population contains requests: if it does, something is wrong with the inputs — the same request counted twice, or a population size that does not match the sample. The check raises `ValueError("sample exceeds population")`.

`return total / population` is the estimator itself: the estimated error total divided by the known population size. That division is the whole difference between the Horvitz–Thompson total and the Horvitz–Thompson rate, and it is why the population size must be known. Without $N$, the function could return the estimated total, but it could not return a rate, and a total without a denominator is not comparable across minutes, services, or incidents.

### Trying it with the lab cases

Run the lab cases from [test_lab.py](test_lab.py) through the function and check that the answers match the hand computation in Section 3:

```python
assert estimate_error_rate([(True, 1)] * 20 + [(False, 0.1)] * 98, 1000) == 0.02
assert estimate_error_rate([(True, 0.25), (False, 0.25)], 10) == 0.4
assert estimate_error_rate([], 10) == 0
```

Trace the first assertion by hand: twenty errors each contribute $1 / 1 = 1$, for $20$; ninety-eight successes each contribute $0 / 0.1 = 0$, for $0$; the total is $20$, the count is $118$, which is less than the population of $1000$, so the size guard passes; and $20 / 1000 = 0.02$.

The second assertion: the error contributes $1 / 0.25 = 4$, the success contributes $0$, the total is $4$, and $4 / 10 = 0.4$. The third: the loop never runs, the total stays $0.0$, the count stays $0$, and $0.0 / 10 = 0$.

The invalid-input tests check the guards, and the code was run on all four: a probability of $0$ raises `ValueError`, because $0 < p$ fails; a probability of `NaN` raises `ValueError`, because `math.isfinite` fails; a population of $0$ with an empty sample raises `ValueError`, because the population guard fails; and a sample of two observations against a population of $1$ raises `ValueError`, because the count exceeds the population. All four raise, and all four raise before any arithmetic that could silently produce a number.



### What this code is not

This is not a tracing system. It does not decide which traces to keep, store them, or run a tail-sampling policy. It assumes the sample and the inclusion probabilities are given, and it computes a rate from them. The sampling decision — head or tail, which probabilities, which traces — lives in a different component, and the estimator is only as good as the probabilities that component reports.

If the reported probabilities are wrong, the weights are wrong, and the estimate is wrong in exactly the proportion the probabilities are wrong.

This is not a confidence-interval calculator either. It returns a single number, the point estimate, and says nothing about how far that number might be from the truth. The variance formula in Section 8 is what turns the point estimate into an interval, and the interval is a separate computation the caller must do. A point estimate without an interval is a number without a stated uncertainty, and Section 8 shows how wide that uncertainty can be when the inclusion probabilities are small.


<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

An estimator that only works when the inputs are clean is a demo. The interesting part of the design is the failure modes, because a production sampling pipeline meets far more confusing inputs than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**Invalid probabilities.** A probability of zero, a probability above one, a `NaN`, or a non-boolean error flag all raise `ValueError` before any arithmetic. The lab tests four of these, and the code was run on all four: $p = 0$ fails the $0 < p$ check, $p = \text{NaN}$ fails the finiteness check, a population of $0$ fails the population guard, and a sample larger than the population fails the size guard.

**A zero inclusion probability.** The most important failure is the one the guard rejects outright: $p = 0$. A trace with inclusion probability zero is never sampled, so it can never appear in the sample, so no weighting can ever account for it. The code was run on the case that proves it: a sample of ninety-eight successes at $p = 0.1$ and no errors at all, from the same population of a thousand with twenty true errors, returns $0.0$ — while the true rate is $0.02$.

The estimator says zero because the sample contains no errors, and the sample contains no errors because the errors were never sampled. The missing twenty errors are invisible, and no amount of weighting can make the invisible visible. A probability of zero is not a small weight; it is the absence of information, and the estimator's answer of zero is not an estimate of the truth — it is a report about the sample.

That is why the guard rejects $p = 0$ when it appears in the sample, and why the design must guarantee that every error has a positive inclusion probability before the sample is ever taken.

**A tiny inclusion probability.** A probability that is positive but tiny is legal, and it is dangerous in a different way: the weight $1/p$ is enormous, so a single sampled error dominates the estimate. With $p = 0.001$, one sampled error contributes $1000$ to the estimated total — the entire population's worth of errors from a single trace. If that trace was an error, the estimated rate jumps to $100\%$; if it was not sampled, the estimate misses it entirely.

**An unknown population size.** The estimator divides by $N$, and $N$ must be known. If the population size is unknown — if the system knows how many traces it stored but not how many requests arrived — then the rate cannot be computed, and the only available number is the raw sampled fraction, which Section 3 showed is biased. A system that samples traces without counting arrivals has thrown away the denominator, and no estimator can recover it.

> **Common mistake.** Treating the ratio of two estimated totals as if it were the Horvitz–Thompson rate. If the population size is unknown, the temptation is to estimate it from the sample too — divide the estimated error total by the estimated population total — and call the result a rate. That ratio is not generally unbiased: the expected value of a ratio is not the ratio of the expected values, and in small samples the ratio can be badly off. The Horvitz–Thompson rate divides by the known $N$ precisely to avoid that problem. A ratio of estimated totals is a different estimator with different properties, and Section 8 derives why.

**The silent danger: the reported probabilities are trusted input.** Nothing in this function checks whether the inclusion probabilities are correct. If the sampling policy reports $p = 0.1$ for successes but actually kept one in five, then every success is weighted by $10$ when it should be weighted by $5$, and the estimated population is double its true size.

The estimate will be wrong, and it will be wrong quietly, because the arithmetic is correct given the inputs — the inputs are the lie. The correctness of the estimator is exactly the correctness of the reported probabilities, and no guard clause can verify a probability that was measured by another component.

The audit — comparing reported probabilities against actual sampling behavior — is the production obligation, and the estimator cannot substitute for it.

<a name="chapter-section-6"></a>

## 6. The hard question: why does dividing by $p$ work?

So far we have used the weighting. Now let us derive it, because the derivation is where the unbiasedness stops looking like magic — and it is also where the limits of the correction become visible.

Fix the population: $N$ requests, and for each request $i$, let $y_i$ be $1$ if it errored and $0$ otherwise. Here $y_i$ is the error indicator for request $i$, and the true error total is $Y = \sum_{i=1}^{N} y_i$, the sum over the whole population. The true error rate is $Y / N$. Both are fixed numbers about the population, not random quantities: the population already happened, and $y_i$ is a fact about it.

Now the sampling. For each request $i$, let $I_i$ be $1$ if request $i$ is kept in the sample and $0$ otherwise. Here $I_i$ is the inclusion indicator, and it is random: whether a given request is sampled depends on the sampling decision, which is a random draw. The inclusion probability is the expected value of the indicator: $E[I_i] = \pi_i$, where $E$ is the expected value over repeated sampling and $\pi_i$ is request $i$'s inclusion probability.

The estimator adds up $y_i / \pi_i$ for the sampled requests, which is the same as adding up $I_i \cdot y_i / \pi_i$ over the whole population — because $I_i = 1$ exactly for the sampled requests and $0$ for the rest. So the estimated total is:

$$\hat{Y} = \sum_{i=1}^{N} I_i \frac{y_i}{\pi_i}$$

Here $\hat{Y}$ is the estimated error total, $I_i$ is the inclusion indicator, $y_i$ is the error indicator, and $\pi_i$ is the inclusion probability. Take the expected value of both sides. Expectation is linear — the expected value of a sum is the sum of the expected values — so:

$$E[\hat{Y}] = \sum_{i=1}^{N} E\left[I_i \frac{y_i}{\pi_i}\right] = \sum_{i=1}^{N} \frac{y_i}{\pi_i} E[I_i]$$

Here $E[\hat{Y}]$ is the expected value of the estimated total, and the second step uses the fact that $y_i / \pi_i$ is a fixed number about request $i$, not a random quantity, so it can be pulled out of the expectation. Now substitute $E[I_i] = \pi_i$:

$$E[\hat{Y}] = \sum_{i=1}^{N} \frac{y_i}{\pi_i} \cdot \pi_i = \sum_{i=1}^{N} y_i = Y$$

The $\pi_i$ cancels. The expected value of the estimated total is the true total, exactly, for any inclusion probabilities, as long as every $\pi_i$ is positive. Divide by the known $N$, and the expected value of the estimated rate is the true rate:

$$E\left[\frac{\hat{Y}}{N}\right] = \frac{Y}{N}$$

That is the unbiasedness proof, and it takes four lines. Linearity of expectation is what lets the sum pass through the expectation. Pulling $y_i / \pi_i$ out is what requires $y_i$ and $\pi_i$ to be fixed — the population is fixed and the design is fixed, so only the indicators are random.

And the cancellation is what requires $\pi_i > 0$: if $\pi_i = 0$, the term $y_i / \pi_i$ is undefined, and the proof fails at the first step, which is the mathematical form of Section 5's warning that a zero inclusion probability cannot be corrected.

Now the assumptions, because they matter as much as the proof. The derivation assumed the inclusion probabilities are known exactly, that every $\pi_i$ is positive, and that the population size $N$ is known. It also assumed the sampling decisions are independent across requests — the variance formula in Section 8 needs that, though the unbiasedness proof does not.

Real sampling violates the independence assumption whenever the policy is adaptive: tail sampling that keeps a trace because it saw an error is still independent across requests if the decision depends only on that request, but a policy that keeps at most a hundred traces per minute introduces dependence, because keeping one trace reduces the chance of keeping the next.

> **Key idea.** Weighting by $1/\pi_i$ is not a fudge factor. It is the unique weight that makes the expectation come out right: the indicator has expected value $\pi_i$, so dividing by $\pi_i$ makes each term's expectation exactly $y_i$, and the sum's expectation exactly $Y$. Any other weight leaves a bias behind. No other choice of weights fixes the raw rate, because the raw rate is the estimator with all weights equal to one — and equal weights are correct only when all the probabilities are equal.


![Slot machine: a coin in for p = 1 pays one coin out, for p = 0.1 pays ten coins out](../../docs/diagrams/textbook/44-slot-machine.svg)

**Figure 44.4.** Each sampled trace is a coin in; a trace kept with p = 1 pays out one coin, a trace kept with p = 0.1 pays out ten — each coin stands for 1/p coins.

<a name="chapter-section-7"></a>

## 7. From code to variance

Up to now we have talked about the average. Now let us talk about the spread, because an estimator that is right on average and wrong on any given day is a dashboard that cries incident on quiet Mondays — and the spread is the price of the correction.

The variance of the estimated total, under independent Bernoulli inclusion — each request kept independently with its own probability — is:

$$\mathrm{Var}(\hat{Y}) = \sum_{i=1}^{N} \frac{1 - \pi_i}{\pi_i} y_i^2$$

Here $\mathrm{Var}(\hat{Y})$ is the variance of the estimated error total, $\pi_i$ is request $i$'s inclusion probability, and $y_i$ is its error indicator. The variance of the estimated rate is that divided by $N^2$:

$$\mathrm{Var}\left(\frac{\hat{Y}}{N}\right) = \frac{1}{N^2} \sum_{i=1}^{N} \frac{1 - \pi_i}{\pi_i} y_i^2$$

Here $N$ is the population size, and the $1/N^2$ appears because dividing a random quantity by $N$ divides its variance by $N^2$. The derivation is in Section 8; this section is about what the formula says.

Read the formula term by term. Each request contributes $(1 - \pi_i) y_i^2 / \pi_i$, and the contribution is zero unless the request errored, because $y_i^2 = 0$ for a success. A success never contributes to the variance of the error total, whatever its inclusion probability — which is the first surprise, and the one that makes the running example special.

An error with $\pi_i = 1$ contributes $(1 - 1) / 1 = 0$: an error that is always kept contributes no variance, because there is nothing random about it. An error with $\pi_i = 0.5$ contributes $(1 - 0.5) / 0.5 = 1$. An error with $\pi_i = 0.1$ contributes $(1 - 0.1) / 0.1 = 9$.

An error with $\pi_i = 0.01$ contributes $99$. The contribution grows like $1/\pi_i$ as the probability shrinks, and it explodes as the probability approaches zero. That is the quantitative form of Section 5's warning: a tiny inclusion probability is a legal input that produces a useless estimate, and the variance formula says exactly how useless.

Now compute it for the running example. The population has $20$ errors with $\pi_i = 1$ and $980$ successes with $\pi_i = 0.1$. The errors contribute $20 \times 0 = 0$. The successes contribute $980 \times 0 = 0$, because $y_i = 0$ for every success. The variance of the estimated total is $0$, and the variance of the estimated rate is $0 / 1000^2 = 0$.

The standard deviation is $0$. The estimate is not approximately $0.02$; it is exactly $0.02$ in every sample, because the only randomness in the design is which successes are kept, and the successes contribute nothing to the error total. That is why the code returns exactly $0.02$ for the lab sample: the estimator has no variance to express in this design.

The general case is measured, not assumed. Change the design: keep errors with $\pi = 0.5$ instead of $1$, and keep successes with $\pi = 0.1$ as before. The variance of the estimated total is $20 \times (1 - 0.5)/0.5 = 20$, and the variance of the estimated rate is $20 / 1000^2 = 2 \times 10^{-5}$, so the standard deviation is $\sqrt{2 \times 10^{-5}} \approx 0.00447$, or about $0.45$ percentage points.

A Monte Carlo simulation was run to check this: $2000$ trials with seed $42$, each trial drawing a fresh sample from the same population of $20$ errors and $980$ successes, computing the estimate with the code, and recording the result. The simulated mean was $0.02011$ and the simulated standard deviation was $0.00438$ — against the theoretical mean of $0.02$ and the theoretical standard deviation of $0.00447$.

For comparison, the same simulation with errors kept at $\pi = 1$ gives a mean of $0.02$ and a standard deviation of $0.0$ — exactly, in all $2000$ trials — which confirms the zero-variance calculation above.

The raw rate, for contrast, is badly biased in both designs. In the $\pi = 1$ design the simulated raw rate averages $0.1705$ against a truth of $0.02$ — a bias of about $+15$ percentage points. In the $\pi = 0.5$ design the simulated raw rate averages $0.0929$: the expected sample has $10$ errors and $98$ successes, so the raw fraction is $10 / 108 \approx 0.0926$, and the simulation agrees.

A $95\%$ confidence interval makes the price concrete. For the $\pi = 0.5$ design, the estimate is $0.02$ with a standard deviation of $0.00447$, so the normal-approximation interval is $0.02 \pm 1.96 \times 0.00447$, or roughly $[0.0112, 0.0288]$. Here $1.96$ is the $97.5$th percentile of the standard normal distribution, and the interval says the true rate is plausibly anywhere from $1.1\%$ to $2.9\%$.

<a name="chapter-section-8"></a>

## 8. The mathematics of the weighted estimator

Everything so far has been about one design. Now step back and derive the estimator from the beginning, because the derivation shows where each piece comes from — and where the guarantees stop.

Start with the variance, because Section 7 stated the formula without proving it. The estimated total is $\hat{Y} = \sum_{i=1}^{N} I_i y_i / \pi_i$, where $I_i$ is the inclusion indicator for request $i$, $y_i$ is its error indicator, and $\pi_i$ is its inclusion probability. Under independent Bernoulli inclusion, the indicators $I_i$ are independent across requests, and the variance of a sum of independent quantities is the sum of their variances. So:

$$\mathrm{Var}(\hat{Y}) = \sum_{i=1}^{N} \mathrm{Var}\left(I_i \frac{y_i}{\pi_i}\right) = \sum_{i=1}^{N} \frac{y_i^2}{\pi_i^2} \mathrm{Var}(I_i)$$

Here the second step pulls the fixed factor $y_i / \pi_i$ out of the variance, and pulling a constant $c$ out of a variance squares it: $\mathrm{Var}(cX) = c^2 \mathrm{Var}(X)$. The variance of a Bernoulli indicator with mean $\pi_i$ is $\pi_i (1 - \pi_i)$, because $I_i$ is $1$ with probability $\pi_i$ and $0$ with probability $1 - \pi_i$, and the variance of a variable that takes the value $1$ with probability $\pi_i$ is $\pi_i (1 - \pi_i)$. Substituting:

$$\mathrm{Var}(\hat{Y}) = \sum_{i=1}^{N} \frac{y_i^2}{\pi_i^2} \cdot \pi_i (1 - \pi_i) = \sum_{i=1}^{N} \frac{1 - \pi_i}{\pi_i} y_i^2$$

One factor of $\pi_i$ cancels, leaving $(1 - \pi_i) / \pi_i$. That is the formula from Section 7, derived in three steps: independence lets the variance split across requests, the Bernoulli variance supplies $\pi_i (1 - \pi_i)$, and the cancellation leaves the $1/\pi_i$ growth that makes small probabilities expensive.

Now the ratio estimator, and why it is not unbiased. When the population size $N$ is unknown, the natural move is to estimate it from the sample as well: the estimated population total is $\hat{N} = \sum_{i \in S} 1/\pi_i$, the sum of the weights over the sampled traces, and the ratio estimator is $\hat{Y} / \hat{N}$.

Both $\hat{Y}$ and $\hat{N}$ are unbiased for their targets — the proof in Section 6 applies to any $y_i$, including the constant $y_i = 1$ that defines $\hat{N}$ — but their ratio is not generally unbiased, because the expected value of a ratio is not the ratio of the expected values.

In symbols, $E[\hat{Y} / \hat{N}] \neq E[\hat{Y}] / E[\hat{N}]$ in general, and the difference is the ratio bias. The bias is small when the sample is large and the denominator is stable, and it can be large when the sample is small or the weights vary wildly — which is exactly when the denominator $\hat{N}$ jumps around.

The deep dive's example is the warning about the raw fraction, not the ratio estimator: a hundred failures always sampled and nine hundred successes sampled at $0.1$ give an expected sample of a hundred failures and ninety successes, and the raw fraction is $52.6\%$ against a true rate of $10\%$.

The ratio estimator would do better than the raw fraction — the ratio of the two expectations is $100/1000 = 10\%$ — but it is still not exactly unbiased, and its bias grows when the sample is small or the weights vary wildly. The Horvitz–Thompson rate divides by the known $N$ precisely to avoid paying it.

The honest summary of the mathematics is one paragraph: the weight $1/\pi_i$ makes each term's expectation exactly $y_i$, so the estimated total is unbiased for any positive inclusion probabilities; the variance of the total is $\sum (1 - \pi_i) y_i^2 / \pi_i$, which grows like $1/\pi_i$ and explodes as the smallest probability approaches zero; and the ratio of two estimated totals is not generally unbiased, which is why the population size must be known rather than estimated.

<a name="chapter-section-9"></a>

## 9. The cost of sampling, and what it buys

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what sampling saves and what it costs, because a sampling policy is a trade, and the trade has to be priced on both sides.

The savings are storage. In the running example, the sample keeps $118$ traces out of $1000$, or $11.8\%$ of the population, so storage drops by $88.2\%$. That is the number the policy was designed for, and it is real: nine out of ten traces never touch a disk. The savings scale with the sampling rate: keeping successes at $p = 0.01$ instead of $0.1$ would store about $30$ traces out of a thousand — $3\%$ — and the storage saving would be larger still.

But the savings are not free, and the price is the variance formula from Section 8: the successes contribute nothing to the variance of the error total, so sampling successes harder costs nothing for the error rate — but sampling errors harder costs variance in direct proportion to $1/\pi_i$, and the errors are the only contributors.

The policy in this chapter samples errors at $p = 1$ and successes at $p = 0.1$, and that asymmetry is the design: spend storage where the variance lives, and save it where the variance does not.

The cost has a second half, and it is about what must never be sampled. Some quantities are too important to estimate: the total request count, the total error count for a service-level objective, the count of requests that breached a latency budget. For those, keep unsampled aggregate counters — a counter that increments on every request, with no sampling at all — alongside the sampled traces.

The counter costs almost nothing: one integer per quantity, updated in memory, flushed once a minute. And it removes the estimation problem entirely for the quantities it covers: the true error count is read from the counter, not estimated from the sample, and the sampled traces are used for what they are good for — diagnosis, examples, and distributions — rather than for what they are bad for, which is counting.

A system that estimates its most important number from a sample, when a counter would have given it exactly, is a system that chose variance it did not need to pay.

Tail sampling is what makes the policy in this chapter possible, and it has a cost of its own: the decision is made after the trace finishes, so every trace must be held in memory until it completes, and the system must buffer the traces it may discard. Head sampling avoids the buffering — the decision is made before the trace starts — but it cannot favor errors, because it does not know yet whether the request will fail.

The choice between them is the choice between knowing the outcome and paying the buffer, and the chapter's policy pays the buffer because the outcome is what the policy needs.


<a name="chapter-section-10"></a>

## 10. Four ways to report a rate, and what each one costs

Four approaches sit on the same spectrum, and choosing between them is easier once you have seen the weighted estimator working. They differ in one thing: what they divide by, and whether they weight.

**The raw sampled rate.** Divide the sampled errors by the sampled traces: $20 / 118 \approx 0.1695$. It is simple, it is the number the dashboard computes by default, and it is wrong whenever the sampling design favors one outcome over another. In the running example it is wrong by a factor of $8.5$, and the Monte Carlo in Section 7 measured it averaging $0.1705$ against a truth of $0.02$.

**The Horvitz–Thompson rate.** Weight each sampled trace by $1/\pi_i$, sum, and divide by the known population size $N$: $20 / 1000 = 0.02$. It is unbiased for any positive inclusion probabilities, and its variance is $\frac{1}{N^2} \sum (1 - \pi_i) y_i^2 / \pi_i$, measured at $0$ for the running design and at a standard deviation of $0.00447$ when errors are sampled at $0.5$.

Its weakness is the contract: it needs the inclusion probability of every sampled trace and the population size, both known exactly. Without either, it cannot be computed. But given the contract, it is the estimator to use, and the rest of this section is about what happens when the contract fails.

**The ratio of estimated totals.** Estimate the error total and the population total from the sample, and divide the two: $\hat{Y} / \hat{N}$. It needs no known $N$, which is its attraction, and it is not generally unbiased, which is its cost. The bias is small when the sample is large and the weights are stable, and large when the sample is small or the weights vary wildly.

Use it when $N$ is genuinely unknown and the sample is large — and report the bias as a limitation, not as a rounding error. A ratio estimator presented without its bias is a number presented without its uncertainty.

**The unsampled counter.** Do not estimate at all: count every request and every error with an aggregate counter, and read the rate from the counter. It is exact, it has no variance, and it costs one integer per quantity. Its weakness is that a counter cannot show a distribution, an example, or a trace — it can only count.

Use counters for the quantities that decide incidents and service-level objectives, and use the weighted estimator for the questions that need examples. The two compose: the counter says how many errors there were, and the sample says what they looked like.

The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Count what must be exact, weight what must be estimated, and never report a raw sampled fraction as a population rate unless every request had the same inclusion probability. The denominator is the decision: a known $N$ gives an unbiased rate, an estimated denominator gives a ratio with bias, and no denominator gives a number about the sample.

The common failure is the reverse: reporting the raw rate because the dashboard computed it by default, and discovering — from a user, or from an incident review — that the $17\%$ that woke three teams was $2\%$ all along. A biased rate is not a noisy rate; it is a wrong rate, and the fix is a weight, not a larger sample.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real incidents.

> **Misunderstanding 1 — "The sampled error rate is the error rate."** No. The sampled rate is the error rate of the sample, and the sample was drawn to favor errors. In the running example the sampled rate is $16.9\%$ and the true rate is $2\%$ — a factor of $8.5$. A rate computed from a biased sample describes the sample, not the population, until it is weighted.

> **Misunderstanding 2 — "Weighting by $1/p$ is a fudge factor."** No. It is the unique weight that makes the expectation come out right: the inclusion indicator has expected value $\pi_i$, so dividing by $\pi_i$ makes each term's expectation exactly $y_i$. Any other weight leaves a bias behind.

> **Misunderstanding 3 — "An unbiased estimator is an accurate estimator."** No. Unbiased means right on average, over many samples. A single sample can still be far off, and the distance is the variance. With errors sampled at $p = 0.5$, the estimate averages $0.02$ and has a standard deviation of $0.00447$. Report the interval with the point estimate, or the point estimate is a precision the sample does not have.

> **Misunderstanding 4 — "A zero inclusion probability just means a bigger weight."** No. A zero probability means the trace is never sampled, so it can never appear in the sample, so no weighting can account for it. The code measured it: a sample with no errors returns $0.0$ against a true rate of $0.02$, and the missing errors are invisible. Zero is not a small weight; it is the absence of information.

> **Misunderstanding 5 — "The weighted estimator is the whole observability story."** No. The estimator assumes known inclusion probabilities and a known population size, and it returns a point estimate with no interval. Head and tail sampling, privacy filtering, retention, unsampled counters, and alerting are separate components. A perfect estimator on wrong probabilities is still a wrong rate.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing the weighted rate by hand before trusting code.

### Q1 · Beginner: compute the weighted rate

**Question.** A population has $N = 1000$ requests with $20$ errors. Errors are kept with $p = 1$ and successes with $p = 0.1$, and the stored sample has $20$ errors and $98$ successes. What is the raw rate, and what is the Horvitz–Thompson rate? Here $N$ is the population size and $p$ is the inclusion probability.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The sample size is $20 + 98 = 118$. The raw rate is $20 / 118 \approx 0.1695$, or about $16.9\%$. The Horvitz–Thompson total is $20 \times (1/1) + 98 \times (0/0.1) = 20 + 0 = 20$, and the rate is $20 / 1000 = 0.02$, or $2\%$. The raw rate is wrong by a factor of $0.1695 / 0.02 \approx 8.5$.

**Answer.** Raw rate about $16.9\%$; weighted rate $2\%$.

**What this teaches.** The raw rate describes the sample, not the population.

</details>

### Q2 · Calculation: variance of the weighted rate

**Question.** In the same population, change the design: keep errors with $p = 0.5$ and successes with $p = 0.1$. What is the variance and the standard deviation of the estimated error rate? Use $\mathrm{Var}(\hat{Y}/N) = \frac{1}{N^2} \sum (1 - \pi_i) y_i^2 / \pi_i$, where $N$ is the population size, $\pi_i$ is request $i$'s inclusion probability, and $y_i$ is $1$ if request $i$ errored and $0$ otherwise.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Only errors contribute, because $y_i^2 = 0$ for successes. There are $20$ errors, each contributing $(1 - 0.5)/0.5 = 1$, so the sum is $20$. The variance of the rate is $20 / 1000^2 = 2 \times 10^{-5}$, and the standard deviation is $\sqrt{2 \times 10^{-5}} \approx 0.00447$. A $95\%$ interval is $0.02 \pm 1.96 \times 0.00447$, or roughly $[0.0112, 0.0288]$.

**Answer.** Variance $2 \times 10^{-5}$; standard deviation about $0.00447$.

**What this teaches.** Sampling errors at $0.5$ instead of $1$ buys variance of $0.00447$ in the rate.

</details>

### Q3 · Coding: implement and test the guards

**Question.** Implement `estimate_error_rate(sample, population)` and add tests for one invalid probability and one sample that exceeds the population.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): guard the population, accumulate $y_i / p_i$ with a per-observation guard, guard the count against the population, and divide by $N$. The tests in [test_lab.py](test_lab.py) already cover $p = 0$, $p = \text{NaN}$, a population of $0$, and a sample larger than the population. Add one test of your own for a non-boolean error flag:

```python
def test_non_bool_error(self):
    with self.assertRaises(ValueError):
        estimate_error_rate([(1, 0.5)], 10)
```

Trace it: the observation is $(1, 0.5)$, and `type(1) is not bool` is `True`, because `1` is an integer, not a boolean — so the guard raises `ValueError` before the observation contributes to the total. The arithmetic would have silently accepted it, because `int(1)` is $1$; the guard exists to refuse the silence.

**What this teaches.** The guard clause is part of the contract, not decoration. A test that only checks correct values cannot catch an implementation that silently accepts impossible inputs. Negative tests — tests that something *must* fail — are how you prove the guards work.

</details>

### Q4 · Intermediate: zero inclusion probability

**Question.** A sampling policy keeps successes with $p = 0.1$ and never keeps errors, so errors have $\pi_i = 0$. The population has $20$ errors out of $1000$ requests, and the sample contains $98$ successes and no errors. What does the estimator return, what is the true rate, and can any weighting fix it?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The sample has ninety-eight $(\text{False}, 0.1)$ pairs and nothing else. Each contributes $0 / 0.1 = 0$, so the estimated total is $0$ and the estimated rate is $0 / 1000 = 0$. The code was run on this sample and returns $0.0$. The true rate is $20 / 1000 = 0.02$.

No weighting can fix it: the errors never appear in the sample, so there is nothing to weight, and the estimator's answer of zero is a report about the sample, not an estimate of the truth. The only fix is in the design: give every error a positive inclusion probability before the sample is taken.

**Answer.** The estimator returns $0.0$; the true rate is $0.02$; no weighting can fix it.

**What this teaches.** A zero inclusion probability is the absence of information, not a small weight.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that the weighted estimator actually helps, rather than merely changing the numbers?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Fix a population of $1000$ requests with $20$ errors and $980$ successes, and a fixed seed. Compare four reporting methods on repeated samples: the raw sampled rate, the Horvitz–Thompson rate with known $N$ and known probabilities, the ratio of estimated totals with $N$ estimated from the sample, and uniform sampling at $p = 0.1$ with the raw rate.

For each method, over $2000$ trials, record the mean, the bias against the true rate of $0.02$, the standard deviation, and the coverage of a $95\%$ interval. Then vary the design: sample errors at $p = 1$, $0.5$, and $0.1$, and repeat. The weighted rate should show near-zero bias at every error probability, with variance growing as the error probability shrinks; the raw rate should show a large positive bias under tail sampling and near-zero bias under uniform sampling; and the ratio estimator should show a small bias that grows as the sample shrinks.

Then inject a zero-probability stratum — errors never sampled — and repeat: every method should fail, and the report should say so, because no estimator can correct a stratum it never sees.

**Limits.** A Monte Carlo simulation with a fixed population establishes estimator behavior, not production measurement. It has no real traces, no adaptive sampling, no misreported probabilities, and no concurrent writes — and misreported probabilities are the failure the simulation cannot see, because it generates the sample from the probabilities it assumes. State these limits in the report, alongside the results, and do not present simulated bias numbers as evidence about a deployed system.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A population of $N$ requests has a true error rate $Y / N$, and a sample drawn with known inclusion probabilities $\pi_i$ can estimate it without bias by weighting each sampled trace by $1/\pi_i$: the estimated total is $\hat{Y} = \sum_{i \in S} y_i / \pi_i$, and the estimated rate is $\hat{Y} / N$.

The raw sampled rate is wrong whenever the design favors one outcome — $16.9\%$ against a truth of $2\%$ in the running example, a factor of $8.5$ — because it describes the sample, not the population. The weighting is unbiased because $E[I_i] = \pi_i$, so each term's expectation is exactly $y_i$, and the $\pi_i$ cancels — but only when every $\pi_i$ is positive, and a zero inclusion probability cannot be corrected at all.

The variance of the rate is $\frac{1}{N^2} \sum (1 - \pi_i) y_i^2 / \pi_i$, which is zero when every error is kept and grows like $1/\pi_i$ as the smallest probability shrinks — a standard deviation of $0.00447$ when errors are sampled at $0.5$, measured against a Monte Carlo mean of $0.02011$ and standard deviation of $0.00438$ over $2000$ trials.

And the estimator is one component, not the whole observability story: the population size and the probabilities must be known, the interval must be computed separately, and the quantities that decide incidents belong in unsampled counters.

**Self-check.** Can you compute the weighted rate for the running example by hand, including why the variance is zero? Can you derive the unbiasedness in four lines, and say which step fails when $\pi_i = 0$? Can you write a new assertion, add it to the tests, and show it failing on an implementation that divides by the sample size instead of the population?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 44-trace-sampling --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into inclusion probabilities and estimator variance, with a Monte Carlo experiment across sampling designs. Lesson 45 turns from what a sample can prove to what a model should refuse to answer — the point where measurement meets calibration.
