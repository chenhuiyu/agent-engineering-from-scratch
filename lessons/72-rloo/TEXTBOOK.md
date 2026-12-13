# RLOO: the baseline that leaves your own reward out

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 51–52, especially GRPO advantages (Lesson 51) and REINFORCE (Lesson 52)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have computed leave-one-out advantages by hand, run them in code, and seen why including your own reward in the baseline shrinks the gradient. Second pass: Sections 5–9, then follow the research protocol in [the deep dive](DEEP_DIVE.md) and change one variable at a time.

The mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the scaling factor will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a group](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the baseline](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why exclude your own reward?](#chapter-section-6)
- [7. From code to algebra](#chapter-section-7)
- [8. The mathematics of the group baseline](#chapter-section-8)
- [9. The cost of comparing within a group](#chapter-section-9)
- [10. RLOO, GRPO centering, and the constant baseline](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a group

Three completions score 5, 2, and 2. How does including the top completion in its own baseline change its advantage?

![Three-panel example: Current sample — Reward 5 — Compute this sample's advantage / Leave-one-out baseline — Baseline: (2+2)/2 = 2 — Advantage is 5−2 = 3 / Include its own reward — Group mean: 3 — Advantage shrinks to 2](../../docs/diagrams/textbook/72-mobile-example.svg)
**Figure 72.1.** Advantage shrinks to 2.

Imagine you ask a language model to answer one question four times, and you score the four answers: $0$, $1$, $2$, and $2$. The first answer was wrong, the second was partly right, and the last two were good. You want to train the model to produce more answers like the good ones and fewer like the wrong one. How do you turn four scores into a learning signal?

The naive answer is to subtract the average: the mean is $1.25$, so the advantages are $-1.25$, $-0.25$, $0.75$, $0.75$. That looks reasonable. But look closer at the first answer. Its own score of $0$ dragged the average down to $1.25$, which made its own advantage less negative than it should be: the answer is being compared against an average that it pulled down itself.

And the good answers pulled the average up, making their own advantages smaller too. Every sample is grading itself, and the grading is biased in its own favor — or rather, against the direction you want to push.

The fix is one word: leave-one-out. Compare each answer against the average of the *other* answers, not against the average of all of them. The first answer is compared against the mean of $1$, $2$, $2$, which is $1.67$, so its advantage is $0 - 1.67 = -1.67$. The good answers are compared against averages that exclude their own high scores, so their advantages grow. Nothing else changes: the same four scores, the same mean structure, one exclusion.

> **Key idea.** A leave-one-out baseline compares each sample against the average of the other samples in its group — never against an average that includes itself. The exclusion is what keeps the baseline independent of the sampled action, and independence is what keeps the gradient unbiased. If you remember one sentence from this chapter, remember that one.

The mechanism fits in one function. But that one function hides a subtlety that confuses almost everyone the first time they meet it: the leave-one-out advantages are just the mean-centered rewards multiplied by $\frac{G}{G-1}$, where $G$ is the group size — a scaling factor, not a different centering. And that factor is larger than $1$, which means RLOO advantages are *bigger* than ordinary centered rewards, not smaller. That is the whole chapter, stated in advance.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the scaling factor will look like a typo.

### group

A group is a set of $G$ completions sampled for the same prompt, with $G \geq 2$. Here $G$ is the group size, the completions are independent samples from the same policy, and the rewards $r_1, \ldots, r_G$ are the scores those completions earned. The group is the unit of comparison: every baseline in this chapter is computed inside one group, never across groups.

### leave-one-out baseline

The leave-one-out baseline for sample $i$, written $b_i$, is the mean of all the rewards except sample $i$'s own: $b_i = \frac{1}{G-1} \sum_{j \neq i} r_j$. Here $r_j$ is the reward of sample $j$, the sum runs over all $j$ except $i$, and $G - 1$ is the number of other samples. The baseline for each sample is computed from the others — never from itself.

### advantage

The advantage for sample $i$, written $A_i$, is its reward minus its baseline: $A_i = r_i - b_i$. Here $r_i$ is the reward of sample $i$ and $b_i$ is its leave-one-out baseline. A positive advantage means the sample beat the others; a negative one means it fell short. The advantages always sum to zero, and Section 7 proves it.

### inclusive mean

The inclusive mean, written $\bar{r}$, is the mean of all $G$ rewards including sample $i$'s own: $\bar{r} = \frac{1}{G} \sum_{j=1}^{G} r_j$. Here the sum runs over all $j$, including $i$. Centering by the inclusive mean gives $r_i - \bar{r}$, which looks like an advantage but is not the same thing: it includes the sample's own reward in its baseline, and Section 6 measures exactly what that costs.

### scaling factor

The scaling factor is $\frac{G}{G-1}$, the ratio that converts inclusive centering into leave-one-out advantages: $A_i = \frac{G}{G-1}(r_i - \bar{r})$. Here $G$ is the group size and $\bar{r}$ is the inclusive mean. For $G = 2$ the factor is $2$; for $G = 4$ it is $\frac{4}{3} \approx 1.333$; for $G = 3$ it is $1.5$. The factor is always larger than $1$, and it grows as the group shrinks.

Notice what is missing from these definitions. There is no value network, no standard-deviation normalization, no clipping, no KL penalty. That is deliberate. This chapter isolates one component — the leave-one-out baseline for a group of rewards — and studies it until it is boring. Full GRPO training adds the other pieces around it, and Section 10 says exactly which pieces those are.

One more distinction, because it prevents a common confusion later: RLOO is a **baseline**, not a full algorithm. It answers one question — what to subtract from each reward — and nothing else. It does not say how to update the policy, how to normalize across prompts, or how to keep the policy from drifting. A baseline is a component. Do not mistake it for a trainer.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us compute the advantages by hand for two groups. The first is the lab's test case: rewards $[0, 1, 2]$, so $G = 3$. The second is the deep dive's counterexample: rewards $[1, 0, 0]$. Work both slowly, because every later section refers back to these numbers.

![Four students holding scorecards 0, 1, 2, 2 while the teacher covers the graded student’s own card](../../docs/diagrams/textbook/72-scorecards.svg)
**Figure 72.2.** Four students hold scorecards 0, 1, 2, 2. Each student’s baseline comes from the other three cards only — the teacher covers the student’s own card while grading.

**Group one: $[0, 1, 2]$.** The total is $0 + 1 + 2 = 3$. For sample $1$, with reward $0$, the baseline is the mean of the others: $b_1 = \frac{1 + 2}{2} = 1.5$, so the advantage is $A_1 = 0 - 1.5 = -1.5$. For sample $2$, with reward $1$, the baseline is $b_2 = \frac{0 + 2}{2} = 1$, so $A_2 = 1 - 1 = 0$.

For sample $3$, with reward $2$, the baseline is $b_3 = \frac{0 + 1}{2} = 0.5$, so $A_3 = 2 - 0.5 = 1.5$. The advantages are $[-1.5, 0, 1.5]$. Check the sum: $-1.5 + 0 + 1.5 = 0$. The middle sample sits exactly at the average of the others, so its advantage is zero — it is neither pushed up nor pushed down.

**Group two: $[1, 0, 0]$.** The total is $1$. For sample $1$, with reward $1$, the baseline is $b_1 = \frac{0 + 0}{2} = 0$, so $A_1 = 1 - 0 = 1$. For sample $2$, with reward $0$, the baseline is $b_2 = \frac{1 + 0}{2} = 0.5$, so $A_2 = 0 - 0.5 = -0.5$.

Sample $3$ is the same: $A_3 = -0.5$. The advantages are $[1, -0.5, -0.5]$. Again the sum is zero: $1 - 0.5 - 0.5 = 0$. The one good answer gets the full positive advantage of $1$ — not diluted by its own contribution to the mean — and the two bad answers share the negative side equally.

Now compare with inclusive centering, which subtracts the mean of all three rewards. For group two, the mean is $\frac{1}{3}$, so the centered rewards are $[1 - \frac{1}{3}, 0 - \frac{1}{3}, 0 - \frac{1}{3}] = [\frac{2}{3}, -\frac{1}{3}, -\frac{1}{3}]$. The RLOO advantages are $[1, -0.5, -0.5]$. Each RLOO advantage is exactly $1.5$ times the centered reward — the scaling factor $\frac{G}{G-1} = \frac{3}{2}$ from Section 2.

The pattern is the same in group one: the mean is $1$, the centered rewards are $[-1, 0, 1]$, and the RLOO advantages are $[-1.5, 0, 1.5]$, again $1.5$ times larger.

| Group | Rewards | Inclusive mean | Centered rewards | RLOO advantages |
|---|---|---|---|---|
| One | $[0, 1, 2]$ | $1$ | $[-1, 0, 1]$ | $[-1.5, 0, 1.5]$ |
| Two | $[1, 0, 0]$ | $\frac{1}{3}$ | $[\frac{2}{3}, -\frac{1}{3}, -\frac{1}{3}]$ | $[1, -0.5, -0.5]$ |

Three things in this table deserve attention.

First, **the scaling factor is larger than $1$**. RLOO advantages are bigger than centered rewards, not smaller. If you expected the leave-one-out correction to shrink the signal, you had it backwards: excluding your own reward from the baseline removes a dampening effect, and the advantages grow by $\frac{G}{G-1}$. At $G = 2$ the factor is $2$ — the advantages double.

Second, **the zero stays zero**. In group one, the middle sample has advantage $0$ under both centerings, because its reward equals the mean of the others. Centering and leave-one-out agree exactly when a sample sits at the average of its peers. They disagree everywhere else, and the disagreement is largest for the extreme samples.

Third, **the sum is zero in both rows**. The RLOO advantages sum to zero, and the centered rewards sum to zero too. Sum-to-zero is a property of any centering, not a special feature of RLOO. What is special about RLOO is not the sum. It is the independence: each baseline is computed without the sample it serves. Section 6 shows what that independence buys, and what losing it costs.

Now run both groups through the code and check that the numbers match:

```python
assert rloo([0, 1, 2]) == [-1.5, 0.0, 1.5]
assert rloo([1, 0, 0]) == [1.0, -0.5, -0.5]
assert sum(rloo([1, 2, 4])) == 0
```

The third assertion is the sum-to-zero invariant from [test_lab.py](test_lab.py): the advantages for rewards $[1, 2, 4]$ are $[-2, -0.5, 2.5]$, and they sum to exactly $0$. Run them with `python scripts/check.py 72-rloo --exercise`.

<a name="chapter-section-4"></a>

## 4. Building the baseline

Here is the complete teaching implementation. It is six lines long, and you should read every one of them, because there is nothing else hiding behind it — no policy, no gradient, no hidden state.

```python
def rloo(rewards):
    import math
    r=list(rewards)
    if len(r)<2 or not all(math.isfinite(x) for x in r):raise ValueError("need finite group")
    total=math.fsum(r)
    return [x-(total-x)/(len(r)-1) for x in r]
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`r = list(rewards)` copies the input into a list. The copy matters for two reasons. First, the function accepts any iterable — a tuple, a generator, a list — and `list()` normalizes it. Second, the function reads the rewards twice: once for the total and once per element in the comprehension. A generator would be exhausted after the first pass, so the copy makes the double read safe. The function never mutates the input.

The guard clause checks the group before any arithmetic happens. `len(r) < 2` rejects groups of fewer than two rewards, because a leave-one-out baseline needs at least one *other* sample: with $G = 1$ there is nothing to average over, and the denominator $G - 1$ would be zero. `not all(math.isfinite(x) for x in r)` rejects infinite or `NaN` rewards, because a single non-finite reward would silently poison every advantage in the group.

Anything failing these checks raises `ValueError("need finite group")` before a number is ever returned. The test in [test_lab.py](test_lab.py) checks one of these: `rloo([1])` must raise `ValueError`.

`total = math.fsum(r)` computes the sum of all rewards with `math.fsum`, the floating-point summation that tracks lost low-order bits and returns the most accurate sum. The plain built-in `sum` would also work for these small groups, but `fsum` is the habit that matters: with many rewards or rewards of very different magnitudes, naive summation accumulates rounding error, and the error lands in every baseline.

The total is computed once, outside the comprehension, so the whole function is a single pass plus one sum — $O(G)$ time and $O(G)$ memory for the output list.

The last line is the whole algorithm: `[x - (total - x) / (len(r) - 1) for x in r]`. For each reward `x`, the baseline is `(total - x) / (len(r) - 1)`: the total minus the sample's own reward, divided by the number of other samples. That is exactly $b_i = \frac{1}{G-1} \sum_{j \neq i} r_j$ from Section 2 — the sum of the others, computed as the total minus yourself, which is cheaper than summing $G - 1$ elements for each of $G$ samples.

The advantage is `x` minus that baseline. Read it as three operations: total once, subtract yourself, divide by the others.

### Trying it with more groups

Run a few more groups through the function, and check each one by hand:

```python
assert rloo([4, 4]) == [0.0, 0.0]              # identical rewards: no signal
assert rloo([0, 5]) == [-5.0, 5.0]             # G = 2: advantages are opposite differences
assert rloo([3, 1, 2, 2])[0] == 4 / 3 and rloo([3, 1, 2, 2])[2] == 0.0  # G = 4: scaling factor 4/3
assert rloo([10, 0, 0, 0]) == [10.0, -10/3, -10/3, -10/3]  # one winner, three losers
```

Each assertion is a hand computation, reproduced by the code. The identical-rewards case gives all zeros: when every completion earned the same reward, there is nothing to learn from the comparison, and the advantages say so. The $G = 2$ case gives $[-5, 5]$: with two samples, each baseline is just the other sample's reward, so the advantages are the reward difference and its negative.

The $[3, 1, 2, 2]$ case shows the $\frac{4}{3}$ scaling: the centered rewards are $[1, -1, 0, 0]$, and the RLOO advantages are $\frac{4}{3}$ times that. The $[10, 0, 0, 0]$ case shows the winner-takes-all shape: the single good completion gets $+10$, and the three losers split $-10$ equally.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A baseline that only works when the group is friendly is a demo. The interesting part of the design is the failure modes, because a real training loop meets far more awkward groups in production than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**A group of one.** `rloo([1])` raises `ValueError`, because with $G = 1$ there is no other sample to average over. The denominator $G - 1$ is zero, and the concept itself is undefined: "compare against the others" is meaningless when there are no others. The test in [test_lab.py](test_lab.py) checks exactly this.

The production question is what to do instead: reject the group, fall back to a declared baseline such as a running average, or skip the update. Whatever you choose, choose it explicitly and say so — do not silently substitute the inclusive mean, which would give an advantage of $0$ and hide the fact that the group was degenerate.

**A non-finite reward.** A `NaN` or infinite reward raises `ValueError` before any advantage is computed. Here a single bad reward would poison every baseline in the group: the total would be non-finite, and all $G$ advantages would be garbage. The guard clause exists so that one broken reward fails loudly at the baseline, instead of quietly training on garbage. Add a test of your own: `rloo([1, float("nan")])` must raise `ValueError`.

**Identical rewards.** When all rewards are equal, every advantage is $0$ — `rloo([2, 2, 2, 2])` returns `[0.0, 0.0, 0.0, 0.0]`. That is correct, not a bug: the group carries no information about which completion was better, because they all scored the same. But it is also a silent zero gradient: the update does nothing, and nothing in the output says why.

If your reward function returns identical scores for most groups — a binary reward on an easy prompt, for example — then most of your training signal is zero, and the baseline is not the problem. The reward is.

**Correlated completions.** The leave-one-out baseline is unbiased only when the completions are independent given the prompt. If the four completions share randomness — the same sampled prefix, the same retrieved document, the same decoding seed — then the "other" rewards are not independent of the sampled action, and the baseline is no longer action-independent.

Section 8 measures this failure: with perfectly correlated completions, the RLOO gradient estimator collapses to exactly $0$ while the true gradient is $0.25$. The bias is total. The lesson is sharp: independence is an assumption about how the group was sampled, not a property of the formula.

> **Common mistake.** Treating RLOO as a variance-reduction technique that always helps. At $G = 2$, the RLOO estimator has *higher* variance than no baseline at all — Section 8 measures it: $0.06249$ against $0.03153$. The scaling factor of $2$ amplifies the noise along with the signal. RLOO buys unbiasedness, not lower variance, and at small group sizes the price is real. Measure the variance at your group size before assuming the baseline helps.

**The silent danger: the reward is the comparison.** Nothing in this code checks whether the rewards mean what you think they mean. If the reward function is noisy, gamed, or systematically wrong — a length bias, a format reward that the model exploits, a judge that prefers its own style — then the advantages will faithfully push the policy toward the corrupted signal, and the leave-one-out exclusion will not save it.

The baseline manages the comparison. It cannot fix a wrong reward. That is why Lesson 73, reward audit, is the next lesson, and why a broken reward is a data problem, not an optimization problem.

<a name="chapter-section-6"></a>

## 6. The hard question: why exclude your own reward?

So far we have used the baseline. Now let us measure it, because the measurement is where the exclusion earns its keep — and where a naive reading of it goes wrong.

Freeze a Bernoulli policy at $p = 0.5$, with reward $r = a$, so the exact gradient is $p(1 - p) = 0.25$. Sample groups of $G = 4$ completions, $20{,}000$ groups with seed $11$, and compute the score-function gradient estimator three ways: with no baseline, with the inclusive mean baseline, and with the RLOO baseline.

The estimator is the group average of $A_i (a_i - p)$, where $A_i$ is the advantage under each baseline and $a_i - p$ is the score function from Lesson 52. Here $p = 0.5$ is the frozen probability, $a_i$ is the sampled action of completion $i$, and the exact gradient is $0.25$.

| Baseline | Sampled mean | Exact mean | Sampled variance |
|---|---|---|---|
| None: $A_i = r_i$ | $0.2508$ | $0.25$ | $0.01585$ |
| Inclusive mean: $A_i = r_i - \bar{r}$ | $0.1866$ | $0.1875$ | $0.00593$ |
| RLOO: $A_i = r_i - b_i$ | $0.2488$ | $0.25$ | $0.01055$ |

Read the table slowly, because it contains the whole chapter in miniature.

With no baseline, the estimator is unbiased — sampled mean $0.2508$ against exact $0.25$ — and its variance is $0.01585$. That variance is exactly $\frac{1}{4}$ of the single-sample variance $0.0625$ from Lesson 52, because the group average of four independent samples divides the variance by four. Averaging over the group is already doing variance reduction, before any baseline is involved.

With the inclusive mean baseline, the variance drops to $0.00593$ — the lowest of the three — but the mean is $0.1866$, not $0.25$. The exact mean is $0.1875$, which is $\frac{3}{4}$ of the true gradient. The inclusive baseline is biased, and the bias is exactly $\frac{1}{G}$ of the gradient: the baseline includes the sample's own reward, so it subtracts $\frac{1}{G}$ of the signal along with the noise.

At $G = 4$ the gradient shrinks by $25\%$; at $G = 2$ it shrinks by $50\%$, and the measured mean there is $0.1239$ against the exact $0.125$. The variance is lower, but the direction is wrong — the estimator systematically underestimates the gradient, and no amount of sampling fixes it, because the bias is in the expectation, not in the noise.

With the RLOO baseline, the mean is $0.2488$ — unbiased, matching the exact $0.25$ within sampling error — and the variance is $0.01055$, lower than no baseline's $0.01585$ but higher than the inclusive mean's $0.00593$. RLOO sits between the two: it keeps the unbiasedness of no baseline and captures part of the variance reduction of centering. That is the trade it offers. It does not give you the lowest variance. It gives you the lowest variance among the unbiased options.

![Three arrows on three targets: no baseline lands on target but wobbles widely, the inclusive mean lands tight but low, RLOO lands on target with a medium wobble](../../docs/diagrams/textbook/72-target.svg)
**Figure 72.3.** No baseline is unbiased but wobbles widely; the inclusive mean is tight but off-center (biased); RLOO is on target with a medium wobble. Bias is where the arrow points, variance is how much it wobbles.

Now the group-size effect, because it reverses the story at small $G$. At $G = 2$, the same experiment gives: no baseline, mean $0.2516$ and variance $0.03153$; inclusive mean, mean $0.1239$ and variance $0.01562$; RLOO, mean $0.2477$ and variance $0.06249$. RLOO is still unbiased, but its variance is now *double* the no-baseline variance.

The scaling factor $\frac{G}{G-1} = 2$ doubles the advantages, and doubling the advantages quadruples their contribution to the variance — while the baseline, computed from a single other sample, removes almost no noise. At $G = 2$, the leave-one-out baseline is just the other sample's reward: fully noisy, and scaled by two.

The lesson is that RLOO's variance benefit grows with the group size, and at $G = 2$ it is a variance *cost*. If your groups are small, measure before you assume.

> **Key idea.** The inclusive mean buys lower variance with bias: it shrinks the gradient by $\frac{1}{G}$, exactly, on every group. RLOO buys unbiasedness: it keeps the mean at the true gradient and reduces the variance when the group is large enough for the baseline to be stable. The choice is not between a good baseline and a bad one. It is between a biased estimator with low variance and an unbiased estimator with higher variance — and the right answer depends on the group size.

The correlated-groups experiment from Section 5 sharpens the point. With four perfectly correlated completions — all sharing one draw — the no-baseline estimator still reports mean $0.2527$ and variance $0.06249$: unbiased, noisy, and honest about it. The inclusive-mean and RLOO estimators both report mean $0.0000$ and variance $0.00000$. Not small.

Exactly zero. When every completion in the group is identical, every advantage is zero, and the gradient signal is entirely gone. The variance is zero, the mean is wrong, and the policy never moves. That is the same trap as Lesson 52's action-dependent baseline, wearing a group costume: the baseline has absorbed the signal, and the zero variance is the evidence of the crime, not of success.

<a name="chapter-section-7"></a>

## 7. From code to algebra

The sampled estimators are noisy. The algebra is not. This section derives the scaling factor, proves the advantages sum to zero, and shows why the inclusive mean is biased — all by hand, so that the code in Section 4 is never a mystery.

Start with the definitions. The group has $G$ rewards $r_1, \ldots, r_G$, the total is $T = \sum_j r_j$, the inclusive mean is $\bar{r} = \frac{T}{G}$, and the leave-one-out baseline for sample $i$ is $b_i = \frac{T - r_i}{G - 1}$. Here $T$ is the total, $\bar{r}$ is the inclusive mean, and $b_i$ is the baseline for sample $i$. The advantage is $A_i = r_i - b_i$. Substitute the baseline:

$$A_i = r_i - \frac{T - r_i}{G - 1} = \frac{(G - 1) r_i - T + r_i}{G - 1} = \frac{G r_i - T}{G - 1}$$

Here $G$ is the group size, $r_i$ is the reward of sample $i$, and $T$ is the total. Factor out $G$ from the numerator: $G r_i - T = G(r_i - \frac{T}{G}) = G(r_i - \bar{r})$, where $\bar{r} = \frac{T}{G}$ is the inclusive mean. So:

$$A_i = \frac{G}{G - 1} (r_i - \bar{r})$$

Here $A_i$ is the leave-one-out advantage, $G$ is the group size, $r_i$ is the reward of sample $i$, and $\bar{r}$ is the inclusive mean. That is the scaling factor from Section 2, derived rather than asserted. The leave-one-out advantage is the inclusive-centered reward, multiplied by $\frac{G}{G-1}$. Check it on group two from Section 3: $G = 3$, $\bar{r} = \frac{1}{3}$, $r_1 - \bar{r} = \frac{2}{3}$, and $\frac{3}{2} \times \frac{2}{3} = 1$, matching $A_1 = 1$.

Now the sum-to-zero proof. Sum the advantages over the group:

$$\sum_i A_i = \frac{G}{G - 1} \sum_i (r_i - \bar{r}) = \frac{G}{G - 1} \left( \sum_i r_i - G \bar{r} \right) = \frac{G}{G - 1} (T - T) = 0$$

Here the sum runs over all $G$ samples, $\bar{r}$ is the inclusive mean, and $T$ is the total. The sum of the centered rewards is zero — the positive and negative deviations cancel — and multiplying by $\frac{G}{G-1}$ preserves that. The advantages always sum to zero, for every group, with no assumption at all. That is why the test can assert `sum(rloo([1, 2, 4])) == 0` exactly, with no tolerance: it is an algebraic identity, not a statistical approximation.

Next, the inclusive-mean bias. The gradient estimator with the inclusive baseline is the group average of $(r_i - \bar{r})(a_i - p)$, where $a_i$ is the sampled action of completion $i$ and $p$ is the probability of action $1$. Take its expectation. The term $r_i (a_i - p)$ has expectation $p(1 - p)$, the exact gradient from Lesson 52.

The term $\bar{r}(a_i - p)$ is the problem: $\bar{r}$ contains $r_i$ itself, so it is not independent of $a_i$. Write $\bar{r} = \frac{1}{G} r_i + \frac{1}{G} \sum_{j \neq i} r_j$. The second part is independent of $a_i$, so its contribution to the expectation is zero — the score has mean zero, as Lesson 52 proved. The first part contributes $\frac{1}{G} \mathbb{E}[r_i (a_i - p)] = \frac{1}{G} p(1 - p)$. So:

$$\mathbb{E}\left[ (r_i - \bar{r})(a_i - p) \right] = p(1 - p) - \frac{1}{G} p(1 - p) = \frac{G - 1}{G} p(1 - p)$$

Here $p$ is the probability of action $1$ and $G$ is the group size. The inclusive-mean estimator is biased downward by exactly $\frac{1}{G}$ of the true gradient. At $G = 4$ the expectation is $0.75 \times 0.25 = 0.1875$, matching the measured $0.1866$. At $G = 2$ it is $0.5 \times 0.25 = 0.125$, matching the measured $0.1239$.

The bias shrinks as the group grows — at $G = 100$ it is only $1\%$ — which is why the inclusive mean looks harmless in large-group training and is dangerous in small-group training. The bias is not a sampling artifact. It is in the expectation, and it survives any number of samples.

Three warnings belong next to this clean algebra. First, the scaling factor $\frac{G}{G-1}$ grows as the group shrinks, and at $G = 2$ it doubles the advantages — which is why the RLOO variance is highest exactly where the group is smallest. Second, the sum-to-zero identity holds for every group, but it says nothing about unbiasedness: the inclusive-mean advantages also sum to zero, and they are biased.

Sum-to-zero is necessary, not sufficient. Third, the bias derivation assumed the reward is $r_i = a_i$ and the completions are independent. With a noisy reward or correlated completions, the arithmetic changes — and Section 8 measures the correlated case, where the bias is total rather than $\frac{1}{G}$.

<a name="chapter-section-8"></a>

## 8. The mathematics of the group baseline

Everything so far has been about one group of Bernoulli rewards. Now step back and derive the estimator from the beginning, because the derivation shows where each piece comes from — and where the guarantees stop.

Start with the general score-function gradient from Lesson 52. The expected reward is $J(\theta) = \mathbb{E}_{a \sim \pi}[r(a)]$, and its gradient is $\nabla_\theta J(\theta) = \mathbb{E}_{a \sim \pi}[r(a) \nabla_\theta \log \pi(a)]$. Here $\theta$ is the policy parameter, $\pi$ is the policy, $r(a)$ is the reward, and $\nabla_\theta \log \pi(a)$ is the score function.

A single sample gives the unbiased estimator $r(a) \nabla_\theta \log \pi(a)$. A group of $G$ independent samples gives the average of $G$ such estimators, and the variance divides by $G$ — which is the $0.01585$ in Section 6, one quarter of the single-sample $0.0625$.

Now add a baseline. For sample $i$, the estimator is $(r_i - b_i) \nabla_\theta \log \pi(a_i)$, where $b_i$ is the baseline for sample $i$ and $a_i$ is its sampled action. The estimator is unbiased if $\mathbb{E}[b_i \nabla_\theta \log \pi(a_i)] = 0$. That holds when $b_i$ is independent of $a_i$, because the score has mean zero: $\mathbb{E}[\nabla_\theta \log \pi(a)] = 0$, as Lesson 52 proved.

And $b_i$ is independent of $a_i$ exactly when it is computed without $r_i$ — which is the definition of leave-one-out. Conditional on the prompt, the other completions' rewards are independent of this completion's action, so their mean is an action-independent baseline, and the RLOO estimator is unbiased:

$$\mathbb{E}\left[ (r_i - b_i) \nabla_\theta \log \pi(a_i) \right] = \mathbb{E}[r_i \nabla_\theta \log \pi(a_i)] = \nabla_\theta J(\theta)$$

Here $r_i$ is the reward of sample $i$, $b_i$ is its leave-one-out baseline, $a_i$ is its sampled action, and $J(\theta)$ is the expected reward. That is the general unbiasedness proof. Section 7 was the Bernoulli special case; this is the same argument with the policy left general.

![Four dice in four separate boxes rolling on their own, arrows feeding the fourth box’s baseline, and four chained dice sharing one roll under a big red X](../../docs/diagrams/textbook/72-dice.svg)
**Figure 72.4.** Four independent rolls: each baseline is built from the other three boxes. Chain the dice to one shared roll and the independence — and the unbiasedness — is gone.

The independence assumption is doing all the work, so it deserves a second look. "Independent given the prompt" means the completions are sampled independently from the same policy, with no shared randomness. In practice, groups often share something: a retrieved document, a sampled prefix, a temperature setting, a decoding seed.

Shared randomness couples the rewards, and coupled rewards violate the assumption. The extreme case is perfect correlation: all four completions share one draw, so all four rewards are identical, all four advantages are zero, and the estimator is exactly $0$ while the true gradient is $0.25$. Section 6 measured it: mean $0.0000$, variance $0.00000$.

The bias is total, and the variance is zero — the same trap as the action-dependent baseline, at group scale. Partial correlation gives partial bias, and the bias grows with the correlation. There is no formula in this chapter that fixes it. The fix is in the sampling: make the completions actually independent, or say explicitly that they are not and that the baseline is approximate.

The variance comparison has a clean exact form for the no-baseline case and a measured form for the rest. With no baseline, the group estimator is the average of $G$ independent single-sample estimators, each with variance $0.0625$ at $p = 0.5$, so the group variance is $\frac{0.0625}{G}$: $0.015625$ at $G = 4$ and $0.03125$ at $G = 2$, matching the measured $0.01585$ and $0.03153$ within sampling error.

With RLOO, the variance is $0.01055$ at $G = 4$ — a real reduction, about a third lower than no baseline — and $0.06249$ at $G = 2$ — a real increase, about double. The crossover is the point of the chapter: RLOO reduces variance when the baseline is stable enough to help, which needs enough other samples, and increases it when the baseline is itself the dominant source of noise.

The measured numbers say the crossover for this reward is somewhere between $G = 2$ and $G = 4$. For a different reward, measure it again.

The honest summary of the mathematics is one paragraph: the score function has mean zero, so any baseline independent of the sampled action keeps the estimator unbiased, and the leave-one-out baseline is independent exactly when the completions are independent given the prompt. The inclusive mean is not independent — it contains the sample's own reward — so it biases the gradient downward by $\frac{1}{G}$.

The scaling factor $\frac{G}{G-1}$ converts one centering into the other, and the advantages always sum to zero either way. Everything else — the measured variances, the group-size crossover, the correlated collapse — is arithmetic around this core. What the mathematics does not give you is a guarantee about a real group: independence is a statement about how you sampled, and one shared prefix can delete the whole signal.

<a name="chapter-section-9"></a>

## 9. The cost of comparing within a group

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what a group baseline costs, and what it costs compared to the alternative — a learned value function.

The group baseline is cheap. The function is $O(G)$ time and $O(G)$ memory: one total, one pass, one list of advantages. There is no network to train, no separate loss, no hyperparameters beyond the group size. The sampling cost is $G$ completions per prompt, which is the real price: generating four completions costs roughly four times generating one, and the reward function runs $G$ times too.

But that sampling cost is shared with every group method, including GRPO's inclusive centering — the baseline itself adds nothing measurable on top of it.

The alternative is a learned value function, the critic from Lesson 52's actor-critic. A critic estimates the expected reward from the state, and the baseline is its prediction rather than the group's average. The critic costs a network, a loss, and training data — and it can be wrong in a way a group average cannot be, because the group average is computed from the actual rewards, not predicted.

But the critic has one advantage the group baseline never will: it works with a single completion. When sampling $G$ completions per prompt is too expensive — a long generation, a slow reward function, a tight latency budget — the critic is the only baseline available. The group baseline trades sampling cost for simplicity and exactness. The critic trades training cost for single-sample operation.

The group size itself is a tuning decision with three terms. A larger group makes the baseline more stable: the average of more others is less noisy, the scaling factor $\frac{G}{G-1}$ shrinks toward $1$, and the inclusive-mean bias $\frac{1}{G}$ shrinks toward zero. A larger group also costs more: $G$ times the generation and the reward computation.

And a larger group changes the comparison: with $G = 64$, the baseline is nearly the population mean, and the advantages are nearly the centered rewards — the leave-one-out correction becomes a rounding error. The measured crossover in Section 8 — RLOO helping at $G = 4$ and hurting at $G = 2$ — is the low end of this trade. The high end is set by your budget, not by the mathematics.

Notice the pattern across Sections 7, 8, and 9. The algebra gives you an exact scaling factor, an exact sum-to-zero identity, and an exact bias of $\frac{1}{G}$. The measurements give you variances that cross over between $G = 2$ and $G = 4$ and a correlated collapse to exactly zero.

The cost analysis gives you a baseline that is free once the group is sampled, against a critic that costs a network. The algebra is the reason the baseline works. The measurements are the reason the group size matters. That is what baseline engineering is: the formula gives you a comparison, and the group you actually sample decides whether it helps.

<a name="chapter-section-10"></a>

## 10. RLOO, GRPO centering, and the constant baseline

Three methods sit on the same spectrum, and choosing between them is easier once you have seen the group baseline working. They differ in one thing: what they subtract, and what the subtraction costs.

**REINFORCE with a constant baseline** uses the update $(r - b)(a - p)$, where $b$ is a fixed number such as $0.5$ or a running average of recent rewards. It is the method of Lesson 52. It is simple, it is unbiased, and it needs no group: one completion is enough.

Its weakness is the one Lesson 52 measured: a fixed baseline is optimal at one value of $p$ and drifts out of optimality as the policy moves, and a running average is still a single number summarizing a whole distribution of rewards.

**GRPO-style inclusive centering** uses the advantage $r_i - \bar{r}$, where $\bar{r}$ is the mean of all $G$ rewards in the group, and usually divides by the standard deviation as well. It is the method of Lesson 51. It is simple, it needs a group, and it has the lowest variance of the three — $0.00593$ against RLOO's $0.01055$ at $G = 4$.

Its weakness is the one Section 6 measured: it is biased downward by $\frac{1}{G}$ of the gradient, exactly, on every group. At large $G$ the bias is negligible; at $G = 2$ it halves the gradient.

**RLOO** uses the advantage $r_i - b_i$, where $b_i$ is the mean of the other $G - 1$ rewards. It is the method of this chapter. It is unbiased at every group size, it needs a group, and its variance sits between the other two at $G = 4$ and above the other two at $G = 2$. Its weakness is the one Section 8 measured: the variance benefit needs a large enough group, and the independence assumption needs genuinely independent completions.

These three compose in practice, not in code: the constant baseline is the base case, inclusive centering is the low-variance option that pays with bias, and RLOO is the unbiased option that pays with variance at small groups. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with RLOO when the group is large enough for the baseline to be stable — $G = 4$ or more, measured on your reward. Use inclusive centering only when you have measured the bias and decided $\frac{1}{G}$ is acceptable for your group size. Use a constant baseline when you cannot afford a group at all. Change the baseline only when the measurement says the bias or the variance is the problem, not because a fancier method exists.

The common failure is the reverse: adopting inclusive centering because it has the lowest variance in a table, without noticing that the table's lowest-variance row is also the only biased one — and then wondering why the policy learns at half speed on small groups. The baseline is the last place to trade bias for variance, not the first.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real training runs.

> **Misunderstanding 1 — "RLOO advantages are smaller than centered rewards."** No. They are larger by $\frac{G}{G-1}$: $[-1.5, 0, 1.5]$ against $[-1, 0, 1]$ for the group $[0, 1, 2]$. Excluding your own reward removes a dampening effect. If you expected the correction to shrink the signal, you had the direction backwards.

> **Misunderstanding 2 — "Inclusive centering is unbiased because the advantages sum to zero."** No. Sum-to-zero is necessary, not sufficient. The inclusive-mean advantages sum to zero and are biased downward by $\frac{1}{G}$ of the gradient — measured as $0.1866$ against the true $0.25$ at $G = 4$. A zero sum says the centering is balanced. It says nothing about whether the baseline is independent of the action.

> **Misunderstanding 3 — "RLOO always reduces variance."** No. At $G = 2$ the RLOO variance is $0.06249$, double the no-baseline $0.03153$. The scaling factor of $2$ amplifies the noise, and the baseline — one other sample — removes almost none of it. RLOO reduces variance when the group is large enough. At $G = 2$ it is a variance cost.

> **Misunderstanding 4 — "Zero advantages mean the baseline is broken."** No. Identical rewards give zero advantages — `rloo([2, 2, 2, 2])` returns all zeros — because the group carries no information about which completion was better. The baseline is working correctly. The reward function is the thing that is not discriminating, and that is a data problem, not a baseline problem.

> **Misunderstanding 5 — "RLOO is a full RL algorithm."** No. RLOO is a baseline: it answers what to subtract from each reward, and nothing else. Full GRPO adds standard-deviation normalization, clipping, a KL penalty, and a policy update — none of which are in this chapter's function. An implementation with only the baseline is a component, not a trainer.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing the advantages by hand before trusting code.

### Q1 · Beginner: compute leave-one-out advantages by hand

**Question.** Compute the RLOO advantages for rewards $[0, 1, 2]$ and for rewards $[1, 0, 0]$. Verify that each set sums to zero.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** For $[0, 1, 2]$, the total is $3$. Sample $1$: baseline $\frac{1 + 2}{2} = 1.5$, advantage $0 - 1.5 = -1.5$. Sample $2$: baseline $\frac{0 + 2}{2} = 1$, advantage $1 - 1 = 0$. Sample $3$: baseline $\frac{0 + 1}{2} = 0.5$, advantage $2 - 0.5 = 1.5$.

The advantages are $[-1.5, 0, 1.5]$, and the sum is $-1.5 + 0 + 1.5 = 0$. For $[1, 0, 0]$, the total is $1$. Sample $1$: baseline $\frac{0 + 0}{2} = 0$, advantage $1 - 0 = 1$. Samples $2$ and $3$: baseline $\frac{1 + 0}{2} = 0.5$, advantage $0 - 0.5 = -0.5$ each.

The advantages are $[1, -0.5, -0.5]$, and the sum is $1 - 0.5 - 0.5 = 0$.

**Answer.** $[-1.5, 0, 1.5]$ and $[1, -0.5, -0.5]$. Both sum to zero. The code agrees: `rloo([0, 1, 2])` returns `[-1.5, 0.0, 1.5]`.

**What this teaches.** The baseline for each sample is the mean of the others — never including itself. If you computed the first advantage of $[0, 1, 2]$ as $-1$, you subtracted the inclusive mean $1$ instead of the leave-one-out baseline $1.5$. The difference is the whole chapter.

</details>

### Q2 · Calculation: the scaling factor at three group sizes

**Question.** For $G = 2$, $G = 3$, and $G = 4$, compute the scaling factor $\frac{G}{G-1}$ and the inclusive-mean bias fraction $\frac{1}{G}$. At which group size is the bias largest, and what does the scaling factor do there?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** For $G = 2$: the scaling factor is $\frac{2}{1} = 2$, and the bias fraction is $\frac{1}{2} = 0.5$ — the inclusive estimator reports half the true gradient. For $G = 3$: the scaling factor is $\frac{3}{2} = 1.5$, and the bias fraction is $\frac{1}{3} \approx 0.333$.

For $G = 4$: the scaling factor is $\frac{4}{3} \approx 1.333$, and the bias fraction is $\frac{1}{4} = 0.25$ — the inclusive estimator reports $0.75$ of the true gradient, matching the measured mean $0.1866$ against $0.25$. The bias is largest at $G = 2$, where it halves the gradient, and the scaling factor is also largest there, doubling the RLOO advantages.

Both effects shrink as the group grows: at $G = 100$ the bias is $1\%$ and the scaling factor is $1.01$.

**Answer.** $G = 2$: factor $2$, bias $0.5$. $G = 3$: factor $1.5$, bias $0.333$. $G = 4$: factor $1.333$, bias $0.25$. Largest bias at $G = 2$.

**What this teaches.** The bias and the scaling factor move together, in opposite directions for the two methods: small groups make inclusive centering more biased and RLOO advantages larger. If you thought the bias was negligible at $G = 2$, check the measurement: the inclusive mean there is $0.1239$ against the true $0.25$.

</details>

### Q3 · Coding: implement and test the baseline

**Question.** Implement `rloo(rewards)` and add tests for the two lab groups, the sum-to-zero invariant, and one invalid input.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): copy the input to a list, reject groups smaller than two or with non-finite rewards, compute the total once with `math.fsum`, and return `[x - (total - x) / (len(r) - 1) for x in r]`. The tests in [test_lab.py](test_lab.py) check that `rloo([0, 1, 2])` equals `[-1.5, 0.0, 1.5]`, that `rloo([4, 4])` equals `[0.0, 0.0]`, that `sum(rloo([1, 2, 4]))` equals $0$, and that `rloo([1])` raises `ValueError`.

Add a test of your own for the non-finite guard: `rloo([1, float("nan")])` must raise `ValueError`, because one bad reward poisons the whole group.

```python
def test_nonfinite_reward(self):
    with self.assertRaises(ValueError):
        rloo([1, float("nan")])
```

**What this teaches.** The guard clause is part of the contract, not decoration. A test that only checks correct values cannot catch an implementation that silently returns garbage advantages for a group containing `NaN`. Negative tests — tests that something *must* fail — are how you prove the guard works.

</details>

### Q4 · Intermediate: the G = 2 case, worked out

**Question.** For rewards $[0, 5]$, compute the RLOO advantages, the inclusive-centered rewards, and the scaling factor. Why are the RLOO advantages exactly the reward difference and its negative?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The total is $5$ and $G = 2$. For sample $1$, with reward $0$, the baseline is the other sample's reward: $b_1 = \frac{5}{1} = 5$, so $A_1 = 0 - 5 = -5$. For sample $2$, with reward $5$, the baseline is $b_2 = \frac{0}{1} = 0$, so $A_2 = 5 - 0 = 5$.

The RLOO advantages are $[-5, 5]$. The inclusive mean is $\frac{5}{2} = 2.5$, so the centered rewards are $[-2.5, 2.5]$. The scaling factor is $\frac{2}{1} = 2$, and indeed $[-5, 5] = 2 \times [-2.5, 2.5]$. With two samples, the leave-one-out baseline for each sample is just the other sample's reward, so the advantage is the full reward difference — and its negative for the other sample.

There is no averaging to stabilize the baseline, which is why Section 8 measures the highest RLOO variance at $G = 2$.

**Answer.** RLOO $[-5, 5]$; centered $[-2.5, 2.5]$; scaling factor $2$. The baseline is the other sample's reward, so the advantage is the full difference.

**What this teaches.** At $G = 2$, RLOO is at its most extreme: the largest scaling factor, the noisiest baseline, the highest variance. If you thought $G = 2$ was the safe small case, the measurement says otherwise — it is where RLOO costs the most variance.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that RLOO actually helps, rather than merely changing the numbers?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a Bernoulli policy at $p = 0.5$ with reward $r = a$, so the exact gradient is $0.25$. Sample $20{,}000$ groups of $G = 4$ with seed $11$ and compute the score-function gradient estimator with no baseline, with the inclusive mean, and with RLOO, reporting the sample mean and variance against the exact $0.25$.

The measured values are in Section 6: no baseline gives mean $0.2508$ and variance $0.01585$; inclusive mean gives mean $0.1866$ and variance $0.00593$; RLOO gives mean $0.2488$ and variance $0.01055$. Then repeat at $G = 2$: RLOO stays unbiased at mean $0.2477$ but its variance rises to $0.06249$, double the no-baseline $0.03153$ — report that too, and say at which group size the variance benefit appears.

Then introduce perfectly correlated completions and repeat: both centered estimators collapse to mean $0.0000$ and variance $0.00000$ while the true gradient is still $0.25$, which shows the independence assumption failing rather than the baseline working. Report the bias, the variance, and the correlation separately, and let the task owner decide the trade-off.

**Limits.** A Bernoulli bandit with deterministic rewards establishes mechanism behavior, not production performance. It has one parameter, no state, no noisy reward, no advantage estimation error, and no distribution shift across prompts. A real policy has all five, and any of them can dominate the effect of the baseline. A frozen-policy variance advantage does not imply faster training, as Lesson 52's $30$-seed comparison showed for the constant baseline. State these limits in the report, alongside the results, and do not present toy numbers as evidence about LLM training.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

RLOO compares each sample against the average of the other samples in its group — never against an average that includes itself — and that exclusion is what keeps the baseline independent of the sampled action and the gradient unbiased. The leave-one-out advantages are just the inclusive-centered rewards multiplied by $\frac{G}{G-1}$, so they are larger than centered rewards, not smaller, and they always sum to zero.

The inclusive mean buys lower variance with bias: it shrinks the gradient by exactly $\frac{1}{G}$, measured as $0.1866$ against the true $0.25$ at $G = 4$. RLOO buys unbiasedness and reduces variance when the group is large enough — $0.01055$ against $0.01585$ at $G = 4$ — but at $G = 2$ its variance doubles to $0.06249$, because the baseline is a single other sample scaled by two.

Correlated completions break the independence the baseline depends on, collapsing the estimator to exactly zero while the true gradient is $0.25$. And RLOO is a baseline, not a trainer: it answers what to subtract, and the policy update, the normalization, and the clipping live elsewhere.

**Self-check.** Can you compute the RLOO advantages for $[0, 1, 2]$ by hand, without running the code? Can you derive the scaling factor $\frac{G}{G-1}$ and the inclusive-mean bias $\frac{1}{G}$ from the definitions? Can you explain why the RLOO variance is higher than no baseline at $G = 2$ but lower at $G = 4$, and what perfectly correlated completions do to the estimator?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 72-rloo --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into the dependence algebra, the correlated-group failure, and a layered research experiment. Lesson 73 turns from the baseline to the reward itself — the point where the comparison meets the thing being compared.
