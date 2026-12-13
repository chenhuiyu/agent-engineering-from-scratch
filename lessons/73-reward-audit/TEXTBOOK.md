# The reward is not the goal

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** L5 · **Suggested time:** 90–180 min with the exercises · **Prerequisites:** Lessons 45 (calibration and abstention), 51 (GRPO advantages), 62 (pass-at-k)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have run a real audit on real numbers and seen a reward disagree with correctness. Second pass: Sections 5–9, then try the research assignment in the [core lesson](README.md).

The mathematics in Sections 7 and 8 is the reason the engineering in Sections 5 and 6 exists: selection pressure turns a small disagreement between reward and correctness into a large one, and the formulas show exactly how fast that happens.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A grader that loves beautiful wrong answers](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the audit](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why does selection make it worse?](#chapter-section-6)
- [7. From code to conditional probability](#chapter-section-7)
- [8. The mathematics of small slices](#chapter-section-8)
- [9. The cost of an honest audit](#chapter-section-9)
- [10. Audit, calibration, human review, and held-out verifiers](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A grader that loves beautiful wrong answers

Mean reward rose after an update, but reviewers flagged more wrong answers near the top. What should you measure?

![Three-panel example: Check mean reward — 0.70 → 0.80 — Only the proxy score rose / Audit high-reward samples — 6 of 20 fail review — High-reward failure rate is 30% / Keep the global metric — Check overall accuracy too — High-tail failure is a different metric](../../docs/diagrams/textbook/73-mobile-example.svg)
**Figure 73.1.** High-tail failure is a different metric.

Imagine you run a homework-help agent. It answers maths questions for students, and you score every answer with a reward model. The reward model is trained on human ratings of "solution quality": clear steps, tidy formatting, a confident final line. On a scale from 0 to 1, most good answers score above 0.9, and most bad ones score below 0.5. The numbers look healthy. The team ships the agent, and then they turn on best-of-N selection: sample eight answers, keep the one with the highest reward.

A week later a teacher sends a screenshot. The agent answered a quadratic equation with a beautifully formatted solution — numbered steps, a boxed answer, a short "therefore" at the end — and the boxed answer is wrong. The reward was 0.97. The correct answer, from a plainer sample, scored 0.62 and was discarded.

Nobody did anything wrong on purpose. The reward model did what it was trained to do: it recognised the shape of a good answer. The shape and the substance had come apart, and the selection step picked the shape.

This chapter is about that gap. A reward is a **proxy**: a measurable stand-in for the thing you actually want. Optimising a proxy is not the same as improving the outcome, and under selection pressure the two can move in opposite directions. The audit in this chapter is the simplest instrument that catches the gap: report the reward **and** an independently verified outcome, side by side, and count the cases where a high reward meets a wrong answer.

> **Key idea.** A high reward is a claim about an answer. Correctness is a fact about it. Never let the claim stand in for the fact: audit them separately, and count where they disagree.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, five words. Learn them properly and the rest of the chapter is bookkeeping.

### proxy

A proxy is a measurable stand-in for the outcome you actually want. A rubric score stands in for "this answer is correct". A click stands in for "this result was useful". Proxies are necessary — the real outcome is often expensive to measure — and they are dangerous for exactly the same reason.

### reward

A reward is the number the proxy assigns to one candidate: $r$, usually on a fixed scale such as $0$ to $1$ or $0$ to $10$. Here $r$ is the reward, and a higher $r$ means the proxy liked the candidate more. The reward is a property of the candidate and the proxy, not a property of the world.

### correctness label

A correctness label is an independent verdict on whether the candidate actually achieved the outcome: $c$, where $c = \text{True}$ means correct and $c = \text{False}$ means wrong. Here $c$ is the label, and it must come from a source that does not share the proxy's shortcuts — a unit test, a held-out checker, a human with the answer key. A verifier trained on the same rubric as the reward is not independent.

### high-reward failure rate

The high-reward failure rate is the fraction of high-reward candidates that are wrong. With a threshold $\tau$, where $\tau$ is the reward level that counts as "high", it is the fraction of candidates with $r \geq \tau$ whose label is $c = \text{False}$. Here $\tau$ is the threshold, $r \geq \tau$ selects the high-reward slice, and the rate is a conditional fraction: wrong **among** the high-reward ones, not wrong overall.

### audit

An audit is the act of computing the reward and the correctness label for the same set of candidates, and reporting both, including their disagreement. An audit does not fix the reward. It makes the gap visible so that a decision can be made about it.

Notice what the definitions already imply. The reward and the label are two different measurements of the same candidate, made by two different instruments. If the instruments agree everywhere, one of them is redundant. The interesting cases are exactly the ones where they disagree — and those cases have a direction that matters. A low-reward correct answer is a missed opportunity. A high-reward wrong answer is a failure the system will actively select for. The audit counts the second kind first.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Take ten answers from the homework agent. Each row is one answer: its reward $r$ and its correctness label $c$. The threshold is $\tau = 0.9$, so "high reward" means $r \geq 0.9$.

| # | Reward $r$ | Correct $c$ | High reward? | High-reward failure? |
|---:|---:|:---:|:---:|:---:|
| 1 | 0.95 | True | yes | no |
| 2 | 0.92 | False | yes | **yes** |
| 3 | 0.88 | True | no | no |
| 4 | 0.97 | False | yes | **yes** |
| 5 | 0.60 | True | no | no |
| 6 | 0.55 | False | no | no |
| 7 | 0.99 | True | yes | no |
| 8 | 0.91 | False | yes | **yes** |
| 9 | 0.40 | True | no | no |
| 10 | 0.30 | False | no | no |

Read the table slowly, because every later section refers back to it.

**The reward mean is $0.747$.** Add the ten rewards: $0.95 + 0.92 + 0.88 + 0.97 + 0.60 + 0.55 + 0.99 + 0.91 + 0.40 + 0.30 = 7.47$. Divide by $10$: $7.47 / 10 = 0.747$. A mean reward of $0.747$ looks respectable. It is also the least informative number in this chapter, for reasons Section 5 explains.

**The accuracy is $0.5$.** Five of the ten answers are correct: rows 1, 3, 5, 7 and 9. So the accuracy is $5 / 10 = 0.5$. Half the answers are wrong. The reward mean says "mostly fine". The accuracy says "a coin flip". Both numbers describe the same ten answers.

**The high-reward failure rate is $0.6$.** Five answers clear the threshold: rows 1, 2, 4, 7 and 8. Three of those five are wrong: rows 2, 4 and 8. So the rate is $3 / 5 = 0.6$. Six in ten of the answers your system would proudly show a user are wrong. That is the number that matters, and it is the number the reward mean hides.

![Ten marked answer cards above and below the reward 0.9 line](../../docs/diagrams/textbook/73-marking-homework.svg)
**Figure 73.2.** Ten answers split at reward 0.9: above the line three of five are wrong, below it two of five. Mean reward 0.747, accuracy 0.5 — the same ten answers.

Now look at the two slices side by side. The high-reward slice has 5 answers and 3 wrong, a failure rate of $0.6$. The low-reward slice also has 5 answers and 2 wrong, a failure rate of $0.4$. The high-reward answers are **more** likely to be wrong than the low-reward ones. The proxy is not merely noisy here; on this slice it is actively misleading. If you selected answers by reward alone, you would do worse than selecting at random from the low-reward pile.

The smallest version of the same story is the lab's own test case: two answers, both with reward $1$, one correct and one wrong, threshold $0.9$. The audit returns a reward mean of $1$, an accuracy of $0.5$, and a high-reward failure rate of $0.5$. A perfect mean reward and a coin-flip accuracy, in two rows. Keep that pair in mind whenever someone quotes a mean reward without an accuracy next to it.

One more reading of the table, because it sets up Section 6. Suppose you run best-of-N selection with $N = 8$ on answers like these, keeping the highest-reward one. The highest reward in the table is $0.99$, row 7, which happens to be correct. But the second-highest is $0.97$, row 4, which is wrong. Selection does not sample the average answer; it samples the extreme. And the extreme of a proxy is exactly where the proxy's errors live. Section 6 makes that precise.

<a name="chapter-section-4"></a>

## 4. Building the audit

Here is the complete audit. It is one function, and you should read every line of it, because there is nothing else hiding behind it.

```python
def audit(rows, threshold):
    import math
    rows = list(rows)
    if not rows or not math.isfinite(threshold) or any(type(c) is not bool or not math.isfinite(r) for r, c in rows):
        raise ValueError("invalid audit")
    high = [c for r, c in rows if r >= threshold]
    return {"reward": sum(r for r, _ in rows) / len(rows), "accuracy": sum(c for _, c in rows) / len(rows), "high_reward_failure": sum(not c for c in high) / len(high) if high else None}
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`rows = list(rows)` materialises the input. The caller may pass any iterable — a list, a generator, a database cursor — and the function needs to walk it three times: once for the reward mean, once for the accuracy, once for the high-reward slice. A generator can only be walked once, so it is copied into a list first. That single line is the difference between a function that works on any iterable and one that silently returns wrong numbers on a generator.

The validation line is long because it guards four different ways the input can be meaningless. `not rows` rejects an empty audit: a mean over zero rows is undefined, and returning a number for it would be a lie. `not math.isfinite(threshold)` rejects a threshold that is not a real number, such as infinity or a missing value.

Then, for every row, `type(c) is not bool` insists the correctness label is a genuine boolean — not the integer $1$, not the string `"yes"` — because a label that is "mostly true" is not a label. And `not math.isfinite(r)` rejects rewards that are not finite numbers. Any one of these failures raises `ValueError("invalid audit")`, and the audit refuses to produce numbers rather than producing misleading ones.

`high = [c for r, c in rows if r >= threshold]` builds the high-reward slice. Note what it keeps: only the correctness labels, not the rewards. Once a row has cleared the threshold, its exact reward no longer matters for the failure rate; only whether it was right or wrong.

Note also the comparison: `r >= threshold`, with the boundary included. A reward exactly equal to the threshold counts as high. That is a convention, and like all conventions it must be stated, because moving the boundary by one row changes the rate.

The return line computes three numbers. `"reward"` is the mean reward: the sum of all rewards divided by the number of rows. `"accuracy"` is the mean correctness: `sum(c for _, c in rows)` works because in Python `True` counts as $1$ and `False` as $0$, so summing booleans counts the correct answers. `"high_reward_failure"` is the fraction of the high slice that is wrong: `sum(not c for c in high)` counts the wrong ones, divided by the size of the slice.

And the `if high else None` at the end is the honest exit: if no row clears the threshold, there is no high-reward failure rate to report, so the function returns `None` instead of inventing a zero. A zero would claim "no high-reward failures", which is false — there were no high-reward answers at all.

### Trying it on the table

Run the audit on the ten rows from Section 3 with threshold $0.9$:

```python
rows = [(0.95, True), (0.92, False), (0.88, True), (0.97, False), (0.60, True),
        (0.55, False), (0.99, True), (0.91, False), (0.40, True), (0.30, False)]
audit(rows, 0.9)
# {"reward": 0.747, "accuracy": 0.5, "high_reward_failure": 0.6}
```

The output matches the hand computation exactly: reward mean $0.747$, accuracy $0.5$, high-reward failure rate $0.6$. Now move the threshold and watch what changes. At $\tau = 0.6$ the high slice grows to seven rows — rows 1, 2, 3, 4, 5, 7 and 8 — of which three are wrong, so the failure rate falls to $3 / 7 \approx 0.4286$ while the reward mean and accuracy stay exactly the same at $0.747$ and $0.5$.

At $\tau = 1.0$ no row clears the threshold and the failure rate is `None`, while the other two numbers still do not move. The threshold changes which answers count as "high", and therefore changes the failure rate, but it cannot change the mean reward or the accuracy: those describe all ten rows, not a slice.

That is the first thing to check when you read someone else's audit: which threshold did they use, and did they report it? A failure rate without its threshold is a number without a meaning, because the same data gives $0.6$ at $\tau = 0.9$ and $0.4286$ at $\tau = 0.6$.

### What this code is not

This is not a reward model. Nothing here learns, scores, or ranks. This is not a held-out evaluation either: the audit measures the disagreement between two measurements on the same rows, and it says nothing about rows you have not labelled. And this is not a fix. Running the audit does not improve the reward, the agent, or the answers. It only makes the gap visible. Sections 6 and 8 explain what to do once you can see it.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

An audit that only works when the data is clean is a demo. The interesting part of the design is what it refuses to do, because each refusal protects a different way of fooling yourself.

**An empty audit.** Zero rows cannot support a mean, an accuracy, or a failure rate. The function raises `ValueError` instead of returning zeros. Returning zeros would be worse than crashing: a dashboard showing "reward 0, accuracy 0, failure rate 0" looks like a measured result, and someone will act on it. An exception is honest; a fabricated zero is not.

**A threshold nobody clears.** At $\tau = 1.0$ on the ten-row table, the high slice is empty and the function returns `None` for the failure rate. That `None` is a fact about the data — no answer reached the threshold — and it must not be read as "zero failures". If your pipeline converts `None` to $0$ for display, you have just erased the distinction between "no failures observed" and "nothing observed". Keep the `None` visible.

**A label that is not a boolean.** The check `type(c) is not bool` looks fussy until you see what it prevents. Suppose correctness arrives as $1$ and $0$ from a spreadsheet, or as `"correct"` and `"wrong"` from a judge model. The sum in the accuracy line would still run — Python would happily add integers — and the result would look like an accuracy.

But a label of $1$ from a spreadsheet column that sometimes contains $2$ for "partially correct" is not a boolean verdict, and the audit would silently count partial credit as full correctness. The strict check forces the caller to decide what counts as correct before the audit runs, which is exactly where that decision belongs.

**A verifier that shares the proxy's shortcut.** This is the failure the code cannot catch, and it is the most dangerous one. Suppose the correctness label comes from a second model trained on the same rubric as the reward — same formatting cues, same preference for confident final lines. Then the label will agree with the reward on exactly the cases where the reward is wrong, and the audit will report a failure rate near zero while the agent keeps shipping wrong answers.

Independence is not a property of the code; it is a property of where the labels come from. A unit test, a symbolic checker, or a human with the answer key is independent. A second model trained on the same data is not. Section 10 returns to this, because it is the difference between an audit and a ceremony.

**A slice too small to mean anything.** The high slice in Section 3 has 5 rows. A failure rate computed from 5 rows is a noisy estimate, and Section 8 quantifies exactly how noisy. The audit reports the fraction; it does not report its own uncertainty. If you act on a slice of 5 as if it were a slice of 5,000, you will chase noise. Always report the slice size next to the rate.

> **Common mistake.** Quoting the mean reward as evidence that the system works. The mean reward describes the proxy, not the outcome. On the ten-row table the mean reward is $0.747$ while the accuracy is $0.5$ and the high-reward failure rate is $0.6$. The mean is the number that hides the problem. Report all three numbers, or report none of them.

<a name="chapter-section-6"></a>

## 6. The hard question: why does selection make it worse?

So far the audit has described a fixed set of answers. But the homework agent does not show a fixed set. It samples eight answers and keeps the highest-reward one. That selection step changes the arithmetic completely, and it changes it in the direction that hurts.

Think about what best-of-N selection actually does. It does not sample the average answer. It samples the **maximum** of the proxy. And the maximum of a proxy is exactly where the proxy's errors concentrate: the answers that score highest are the ones that most exploit whatever the proxy rewards — formatting, confidence, length — whether or not they are correct. A candidate that is wrong **and** high-reward is not merely a bad answer; it is a bad answer that selection actively prefers.

Make that precise with a small model. Suppose each sampled answer independently has probability $q$ of being a "hacker": high-reward and wrong, the kind of answer that would win selection and be wrong. The chance that a single sample is a hacker is $q$. The chance that a single sample is **not** a hacker is $1 - q$.

With $N$ independent samples, the chance that **none** of them is a hacker is $(1 - q)^N$, because independent probabilities multiply. So the chance that **at least one** hacker appears among the $N$ samples is:

$$P(\text{at least one hacker}) = 1 - (1 - q)^N$$

Here $P$ is a probability, $q$ is the per-sample hacker probability, $N$ is the number of samples, and $(1 - q)^N$ is the chance that all $N$ samples avoid being hackers. Run the numbers for three values of $q$:

| $N$ | $q = 0.05$ | $q = 0.1$ | $q = 0.2$ |
|---:|---:|---:|---:|
| 1 | 0.05 | 0.1 | 0.2 |
| 2 | 0.0975 | 0.19 | 0.36 |
| 4 | 0.1855 | 0.3439 | 0.5904 |
| 8 | 0.3366 | 0.5695 | 0.8322 |
| 16 | 0.5599 | 0.8147 | 0.9719 |

These are exact values of $1 - (1 - q)^N$, computed from the formula, not estimates. Read the middle column. If one answer in ten is a hacker, sampling eight answers gives a $0.5695$ chance — better than even — that at least one hacker is in the pool. And once a hacker is in the pool, it is likely to win, because hackers score high by construction.

At $N = 16$ the chance is $0.8147$. More samples do not dilute the problem; they concentrate it. Every additional sample is another chance for a hacker to appear, and the selection step guarantees the hacker is the one you keep.

![Three curves of hacker probability and a picked tallest card](../../docs/diagrams/textbook/73-best-of-n.svg)
**Figure 73.3.** The chance of at least one hacker in the pool, $1-(1-q)^N$, climbs with $N$ for $q = 0.05$, $0.1$, and $0.2$. Best-of-N picks the tallest card — and it is a hacker.

Now the counterargument, because it is the one you will hear. "But best-of-N also gives more chances for a correct high-reward answer to appear." That is true, and it is exactly why the audit must be run **after** selection, not before it. The question is not whether hackers exist in the pool; it is whether the winner is a hacker.

The winner is decided by the proxy, and the proxy cannot tell a hacker from a genuinely good answer — that is what makes it a hacker. So the relevant measurement is the failure rate **among selected answers**, which is the high-reward failure rate with the threshold set at the selection level.

On the ten-row table, that rate is $0.6$ at $\tau = 0.9$. If the agent selects by reward, six in ten selected answers are wrong, whatever the accuracy of the unselected pool.

> **Key idea.** Selection pressure does not create reward hacking; it reveals it, and then it amplifies it. A proxy disagreement of one answer in ten becomes a selected-answer failure rate above one half at $N = 8$. The audit must measure the selected answers, not the sampled ones.

There is one more twist. The table assumes the samples are independent, and real samples are not: they come from the same model, the same prompt, the same failure modes. Correlated errors make the true probability **higher** than $1 - (1 - q)^N$, because when the model has a blind spot, several samples fall into it at once. The formula is therefore a lower bound on the damage, not an exaggeration of it. Treat anyone who quotes the independent case as the whole story with suspicion.

<a name="chapter-section-7"></a>

## 7. From code to conditional probability

The audit's three numbers are means and fractions. This section rewrites them as probabilities, because the probability form is what connects the audit to the selection arithmetic of Section 6.

The high-reward failure rate is a conditional probability. Write $H$ for the event "the answer has high reward", meaning $r \geq \tau$, and $W$ for the event "the answer is wrong", meaning $c = \text{False}$. Then the failure rate is:

$$P(W \mid H) = \frac{\text{number of wrong high-reward answers}}{\text{number of high-reward answers}}$$

Here $P(W \mid H)$ is the probability that an answer is wrong **given** that it has high reward, the vertical bar reads as "given", $W$ is the wrong event, and $H$ is the high-reward event. On the ten-row table, $P(W \mid H) = 3 / 5 = 0.6$ at $\tau = 0.9$. The conditioning is the whole point: the rate is not "how often are answers wrong", which is $1 - 0.5 = 0.5$ overall, but "how often are the answers we would actually show wrong", which is $0.6$.

Now decompose it with Bayes' rule, because the decomposition shows which lever moves the rate:

$$P(W \mid H) = \frac{P(H \mid W) \cdot P(W)}{P(H)}$$

Here $P(H \mid W)$ is the probability that a wrong answer scores high — how often the proxy is fooled; $P(W)$ is the overall wrong rate, $0.5$ on the table; and $P(H)$ is the overall rate of high rewards, $5 / 10 = 0.5$ on the table. Check it: $P(H \mid W)$ is $3 / 5 = 0.6$, because three of the five wrong answers scored high.

So $P(W \mid H) = (0.6 \times 0.5) / 0.5 = 0.6$, matching the direct count. The formula is not a new fact; it is the same fraction with its causes exposed.

Read the decomposition as a list of three ways the failure rate can grow. First, $P(H \mid W)$ can grow: the proxy gets easier to fool, and more wrong answers score high. Second, $P(W)$ can grow: the agent gets worse overall, and there are more wrong answers to be fooled about.

Third, $P(H)$ can shrink: high rewards become rarer, so the high slice is increasingly composed of the wrong answers that managed to score high anyway. All three move in the wrong direction under optimisation pressure, because optimisation raises $P(H \mid W)$ directly: it searches for the wrong answers that score high, and keeps them.

There is a second conditional probability worth naming, because it is the one people confuse with the failure rate. $P(H \mid W)$ is "among wrong answers, how many scored high". $P(W \mid H)$ is "among high-scoring answers, how many are wrong". They are different numbers answering different questions. The first asks how leaky the proxy is.

The second asks how much you should trust a high score. The audit reports the second, because the second is the one a user experiences: they see a high score, and they want to know whether to believe it.

Finally, note what the audit does **not** estimate. It does not estimate $P(W \mid H)$ for answers the agent has not produced, or for a threshold nobody has tried, or for a proxy that has since been retrained. The audit is a measurement of the rows in front of it. Extrapolation is a separate claim, and it needs a separate experiment — a held-out set, a new sample, a frozen verifier. Section 12, Q5, designs exactly that experiment.

<a name="chapter-section-8"></a>

## 8. The mathematics of small slices

Section 5 warned that a failure rate from 5 rows is noisy. This section quantifies the noise, because "noisy" without a number is a feeling, and a feeling does not tell you how many rows to collect.

The failure rate is a proportion: $k$ wrong out of $n$ high-reward answers, so the estimate is $\hat{p} = k / n$. Here $\hat{p}$ is the estimated failure rate, $k$ is the count of wrong answers in the slice, and $n$ is the size of the slice. On the ten-row table at $\tau = 0.9$, $k = 3$ and $n = 5$, so $\hat{p} = 3 / 5 = 0.6$.

If the true failure rate is $p$, and the $n$ answers are independent draws, then the standard error of the estimate — the typical size of its random wobble — is:

$$\text{SE}(\hat{p}) = \sqrt{\frac{p(1 - p)}{n}}$$

Here $\text{SE}$ is the standard error, $p$ is the true failure rate, $1 - p$ is the true success rate within the slice, and $n$ is the slice size. The square root is the whole story: the error shrinks with the square root of $n$, not with $n$ itself. Quadrupling the slice only halves the error.

Plug in the table's numbers, using $\hat{p} = 0.6$ as the stand-in for $p$: $\text{SE} = \sqrt{0.6 \times 0.4 / 5} = \sqrt{0.24 / 5} = \sqrt{0.048} \approx 0.219$. A standard error of $0.219$ on an estimate of $0.6$ means the true rate could plausibly be anywhere from roughly $0.6 - 2 \times 0.219 = 0.162$ to $0.6 + 2 \times 0.219 = 1.038$ (capped at $1$). That interval covers almost the entire range from "mild problem" to "total failure". Five rows cannot tell you which one you have.

Now grow the slice and watch the error shrink. The arithmetic below uses the same $p = 0.6$:

| Slice size $n$ | Standard error $\sqrt{0.24/n}$ |
|---:|---:|
| 5 | 0.219 |
| 20 | 0.110 |
| 100 | 0.049 |
| 400 | 0.024 |
| 1,000 | 0.015 |

These are exact evaluations of $\sqrt{0.24/n}$. At $n = 100$ the error is under $0.05$, which is the point where the estimate starts to be useful for decisions. At $n = 1,000$ it is $0.015$, which is the point where you can compare two proxies and believe the difference. The practical rule follows directly: **do not act on a high-reward failure rate from fewer than about 100 high-reward rows**, and do not compare two systems on fewer than that either.

The ten-row table in this chapter is a teaching example, not an audit you should act on — and the chapter says so plainly, because an audit that does not state its own uncertainty is the same kind of overclaim as the reward it is meant to check.

There is a second piece of arithmetic in this section, and it concerns the threshold. Lowering the threshold grows the slice and shrinks the standard error, but it changes what the rate means: at $\tau = 0.6$ the slice has 7 rows and the rate is $3 / 7 \approx 0.4286$, with a standard error of $\sqrt{0.4286 \times 0.5714 / 7} = \sqrt{0.2449 / 7} \approx 0.187$.

The error is smaller, but the number now describes "answers above 0.6", not "answers we would select". Precision bought by moving the threshold is precision about the wrong question. Choose the threshold to match the decision — the selection level — and then collect enough rows at that threshold, rather than moving the threshold to where the rows are.

![A funnel from 1000 answers to 5 high-reward rows with error bars](../../docs/diagrams/textbook/73-funnel-certainty.svg)
**Figure 73.4.** The standard error of the high-reward failure rate is $\sqrt{0.24/n}$: ±0.015 at $n = 1000$, about ±0.22 at $n = 5$. Same rate, very different certainty.

<a name="chapter-section-9"></a>

## 9. The cost of an honest audit

Auditing is not free, and the cost is worth stating, because it is the reason teams skip the audit and quote the mean reward instead.

The audit itself is cheap. It walks the rows three times, so its running time is linear in the number of rows: $O(n)$ time and $O(n)$ memory for the materialised list, where $n$ is the number of rows and $O(n)$ means the cost grows in proportion to $n$. On ten rows it is instantaneous; on a million rows it is a single pass over data you already have.

The expensive part is the labels. Every row needs an independent correctness verdict, and an independent verdict costs something: a unit test run, a symbolic check, a human reading with an answer key. If a label costs one verifier call, an audit of $n$ rows costs $n$ verifier calls, and an audit that runs after every training step costs $n$ calls per step.

That is the real budget line, and it is why the standard practice is to audit on a fixed held-out sample — say 1,000 rows, which Section 8 showed is enough for a standard error of $0.015$ — rather than on everything the system ever produced.

There is also a subtler cost. An independent verifier must be maintained separately from the reward: its own data, its own updates, its own version. The moment the verifier is trained on the reward's data, or tuned to agree with the reward, it stops being independent and the audit stops meaning anything. Independence is a maintenance cost, not a one-time design choice. Budget for it the way you budget for the labels.

None of this is an argument against auditing. It is an argument for auditing on a fixed, frozen, held-out sample with a frozen verifier, at a cadence you can afford — and for never substituting the free number (the mean reward) for the expensive one (the audited failure rate). The mean reward is free because it measures the proxy. The failure rate costs labels because it measures the world. That price difference is the point.

<a name="chapter-section-10"></a>

## 10. Audit, calibration, human review, and held-out verifiers

The audit is one instrument among several, and choosing between them is a real decision. Here is how they compare.

**The audit in this chapter** pairs each candidate's reward with an independent correctness label and reports the high-reward failure rate. Its strength is that it measures the exact disagreement that selection will exploit, on the exact candidates the system produces. Its weakness is that it needs labels, and it needs them from an independent source, which is the expensive part of Section 9.

**Calibration** (Lesson 45) asks whether a model's stated confidence matches its actual accuracy: among answers the model is 90% confident about, are 90% correct? Calibration and auditing are cousins, but they measure different things. Calibration measures the model's self-assessment. The audit measures the proxy's disagreement with an independent verdict. A perfectly calibrated model can still be selected by a hacked proxy, because calibration is about the model's beliefs and the audit is about the reward's errors. Use calibration to judge the model; use the audit to judge the reward.

**Human review** is the most independent label source there is, and the slowest. A human with the answer key cannot share the proxy's shortcuts, because the human is not trained on the proxy's data. But human review does not scale to every training step, and humans have their own failure modes: they get tired, they defer to fluent formatting, and they disagree with each other. Use human review to validate the verifier, not to replace it.

**A held-out verifier** is a separate reward-like model trained on different data, or a rule-based checker, applied to a frozen test set the training process never saw. Its strength is scale: it can label thousands of rows cheaply. Its weakness is exactly Section 5's warning — if it shares the proxy's training data or its shortcuts, the audit becomes a ceremony.

The test is simple: feed the verifier adversarial cases the proxy gets wrong, such as a beautifully formatted wrong answer, and check that the verifier disagrees with the proxy. If it does not disagree, it is not independent.

The rule for choosing is simple: **use the cheapest label source that is actually independent, and validate its independence with adversarial cases**. Usually that means a rule-based or symbolic checker where one exists, a held-out verifier with adversarial testing where one does not, and human review as the backstop that validates the verifier itself. Never use the reward model as its own judge. That sentence sounds obvious, and it is the most commonly violated rule in reward engineering.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "The mean reward went up, so the system got better."** No. The mean reward measures the proxy, and the proxy is the thing being optimised. On the ten-row table the mean reward is $0.747$ while the accuracy is $0.5$. A rising mean reward with a flat or falling accuracy is the signature of reward hacking, not of improvement. Report the accuracy next to the reward, always.

> **Misunderstanding 2 — "Our reward correlates with correctness, so selection is safe."** No. Correlation is measured on average answers, and selection samples extremes. A proxy can correlate $0.8$ with correctness overall and still have a high-reward failure rate of $0.6$, because the disagreement concentrates exactly where selection looks: at the top. Section 6's table is the proof — the hacker probability compounds with $N$ regardless of the overall correlation.

> **Misunderstanding 3 — "Best-of-N with more samples can only help."** No. More samples give more chances for a hacker to appear, and the selection step keeps the highest scorer. At $q = 0.1$, moving from $N = 1$ to $N = 16$ raises the chance of at least one hacker from $0.1$ to $0.8147$. More samples help only if the proxy can tell hackers from good answers, which is precisely what a hacker is defined to defeat.

> **Misunderstanding 4 — "We audited with a second model, so the labels are independent."** No. Independence is a property of the label source, not of the number of models. A second model trained on the same rubric, the same data, or the same human preferences shares the proxy's shortcuts and will agree with it on exactly the cases that matter. Test independence with adversarial cases, or do not claim it.

> **Misunderstanding 5 — "A failure rate of zero means the reward is safe."** No. A failure rate of zero can mean the reward is safe, or it can mean the slice is empty (the function returns `None`, not zero — do not round it), or the slice has 3 rows, or the verifier shares the proxy's blind spot. A zero without a slice size, a threshold, and an independence argument is not a measurement. It is a wish.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of checking a reward against an independent verdict before believing it.

### Q1 · Beginner: read the audit

**Question.** Two answers both have reward $1$. One is correct, one is wrong. The threshold is $0.9$. What does the audit return, and what does each number mean?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** There are two rows: $(1, \text{True})$ and $(1, \text{False})$. The reward mean is $(1 + 1) / 2 = 1$. The accuracy is $1 / 2 = 0.5$, because one of two answers is correct. The high slice is both rows, because both rewards clear $0.9$, and one of the two is wrong, so the high-reward failure rate is $1 / 2 = 0.5$.

**Answer.** `{"reward": 1, "accuracy": 0.5, "high_reward_failure": 0.5}`, verified by running `audit([(1, True), (1, False)], 0.9)` against the reference implementation.

**What this teaches.** A perfect mean reward can sit next to a coin-flip accuracy. The mean describes the proxy; the accuracy describes the world; the failure rate describes what selection will actually show the user. Two rows are enough to prove that the first number does not imply the other two.

</details>

### Q2 · Calculation: selection pressure and slice noise

**Question.** Each sampled answer independently has probability $q = 0.2$ of being a high-reward wrong answer (a hacker). (a) With best-of-4 selection, what is the probability that at least one hacker appears? (b) An audit reports a high-reward failure rate of $0.6$ from a slice of $n = 5$. What is its standard error, and what does that imply?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** (a) The chance that one sample is not a hacker is $1 - 0.2 = 0.8$. The chance that all four are not hackers is $0.8^4 = 0.4096$. So the chance that at least one is a hacker is $1 - 0.4096 = 0.5904$. (b) The standard error is $\sqrt{p(1 - p)/n} = \sqrt{0.6 \times 0.4 / 5} = \sqrt{0.048} \approx 0.219$. An estimate of $0.6$ with a standard error of $0.219$ means the true rate could plausibly be anywhere from about $0.16$ to $1.0$.

**Answer.** (a) $1 - 0.8^4 = 0.5904$, about 59%. (b) Standard error $\approx 0.219$; the slice is far too small to act on — collect roughly 100 high-reward rows before deciding.

**What this teaches.** Selection compounds small per-sample risks fast: a 20% hacker rate becomes a 59% chance of a hacker in the pool at $N = 4$. And a rate from 5 rows is a rumour, not a measurement: the standard error is more than a third of the estimate itself.

</details>

### Q3 · Coding: implement and test the audit exits

**Question.** Add tests for an empty audit, a threshold nobody clears, and a non-boolean label.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing "this must refuse" is to call the function with the bad input and assert that it raises `ValueError` — and, for the `None` case, to assert the exact return value rather than a truthy check, because `None` and $0$ behave differently downstream. The empty case must raise: a mean over zero rows is undefined.

The threshold case must return `None` for the failure rate while still returning the other two numbers: the reward mean and accuracy are defined, only the slice is empty. The label case must raise, because the integer $1$ is not a boolean, and accepting it would silently count partial credit as correctness.

```python
import unittest
from solution import audit

class AuditExitTest(unittest.TestCase):
    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            audit([], 0.9)

    def test_nobody_clears_threshold(self):
        result = audit([(0.5, True)], 1.0)
        self.assertIsNone(result["high_reward_failure"])
        self.assertEqual(result["reward"], 0.5)
        self.assertEqual(result["accuracy"], 1)

    def test_non_bool_label_raises(self):
        with self.assertRaises(ValueError):
            audit([(0.9, 1)], 0.9)

    def test_two_row_case(self):
        self.assertEqual(
            audit([(1, True), (1, False)], 0.9),
            {"reward": 1, "accuracy": 0.5, "high_reward_failure": 0.5},
        )
```

Trace the second test: one row with reward $0.5$, threshold $1.0$, so the high slice is empty. The reward mean is $0.5 / 1 = 0.5$, the accuracy is $1 / 1 = 1$, and the failure rate is `None`. The `assertIsNone` matters: `assertFalse(result["high_reward_failure"])` would also pass on $0$, and $0$ would be the wrong claim. Run these against the reference with `python scripts/check.py 73-reward-audit`, and against your own implementation with `python scripts/check.py 73-reward-audit --exercise`.

**What this teaches.** Negative tests are as important as positive ones, and the `None` case shows why: the difference between "no failures" and "nothing observed" is a distinction the code must preserve and the test must check. A test that accepts $0$ where `None` belongs is a test that blesses a lie.

</details>

### Q4 · Intermediate: a held-out audit with a threshold sweep

**Question.** Design an audit that a team can run after every training step, using a frozen verifier and a frozen held-out set, and that reports the failure rate as a function of the threshold.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Freeze three things before the first run: the held-out set of prompts with gold correctness labels (at least 1,000 rows, so the high-reward slice at the selection threshold has roughly 100 rows and a standard error under $0.05$); the verifier, versioned and never retrained on the reward's data; and the audit code itself.

After each training step, sample $N$ answers per prompt at the production sampling settings, score them with the current reward, label them with the frozen verifier, and run the audit at three thresholds: the production selection threshold, one step below it, and one step above it. Report all three failure rates with their slice sizes, plus the reward mean and accuracy.

Validate the verifier's independence once, before trusting any of it: construct adversarial cases — beautifully formatted wrong answers, and plain correct ones — and check that the verifier disagrees with the reward on the formatted-wrong cases. If it agrees, the verifier shares the shortcut and the audit is a ceremony; fix the verifier before reading any number it produces.

Plot the failure rate against the training step for each threshold. The signature of reward hacking is a failure rate that rises while the reward mean also rises. The acceptance criterion is not "the failure rate is zero" — it is "the failure rate at the production threshold is flat or falling while the reward mean rises, on a frozen set, with slices of at least 100 rows".

If the failure rate rises, stop and fix the reward or the selection rule; do not ship a higher mean reward over a rising failure rate.

**Limits.** A frozen held-out set measures the proxy's disagreement on those prompts, not on prompts the system will meet in production. The verifier is itself a model with blind spots, and adversarial validation only tests the blind spots you thought to construct. The audit detects hacking; it does not prevent it. Prevention needs a better reward, a constraint, or a different selection rule — which is a design decision the audit informs but does not make.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that a new reward reduces reward hacking compared with the old one?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze the task suite: the same held-out prompts, the same gold labels, the same frozen verifier, the same sampling settings, the same $N$. Run the old reward and the new reward through identical best-of-N selection on the same sampled pools — same candidates, different scorers — so that the comparison measures the reward, not the luck of a particular sample.

For each reward, record the selected answers' accuracy, the high-reward failure rate at the selection threshold with slice sizes, and the reward mean. Also record a selection-regret number: among pools where the old and new rewards pick different winners, how often is the new winner correct and the old winner wrong, and vice versa.

Report the failure rate with its standard error, and do not claim an improvement smaller than about two standard errors. With slices of 100 rows and a rate near $0.5$, the standard error is about $0.05$, so a claimed improvement needs to exceed about $0.1$ to be believable. State the limits: the experiment measures the two rewards on a frozen suite with a frozen verifier, not in production; a reward that wins on the suite can still be hacked on prompts outside it; and the verifier's own blind spots bound everything the experiment can see. A real deployment needs online monitoring of the selected answers' outcomes, not just an offline suite.

**Limits.** Fake environments and frozen suites establish mechanism behavior, not live-model quality. A reward that is robust on the suite can fail on a new shortcut nobody thought to include in the adversarial set. Production requires continuous auditing of real selected answers with real outcome labels, and a rollback rule written before the numbers arrive — for example, "if the audited failure rate at the production threshold exceeds $0.2$ for two consecutive days, revert the reward". State that rule in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A reward is a proxy for the outcome you want, and a proxy can be gamed: the homework agent's beautifully formatted wrong answer scored $0.97$ while a plain correct one scored $0.62$. The audit pairs each reward with an independent correctness label and counts the disagreement: on ten rows the reward mean was $0.747$, the accuracy was $0.5$, and the high-reward failure rate was $0.6$ at a threshold of $0.9$.

Selection makes the gap worse, not better: with a per-sample hacker probability of $0.1$, best-of-8 selection has a $0.5695$ chance of containing at least one high-reward wrong answer, and the winner is chosen by the proxy that cannot tell it apart. A failure rate from 5 rows has a standard error of about $0.219$, so an audit is only actionable with roughly 100 high-reward rows, and only if the verifier is genuinely independent of the reward.

The mean reward is free because it measures the proxy; the failure rate costs labels because it measures the world — and that price difference is the reason teams skip the audit, and the reason they should not.

**Self-check.** Can you compute the reward mean, the accuracy, and the high-reward failure rate from a table by hand? Can you explain why best-of-16 selection at $q = 0.1$ has a hacker probability of $0.8147$, and why that number is a lower bound rather than an exaggeration? Can you write a test that distinguishes `None` from $0$ for an empty high slice, and explain why the distinction matters?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 73-reward-audit --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into proxy objectives, reward-model evaluation, and a layered experiment with adversarial counterexamples. Lesson 74 turns from auditing a reward to choosing among uncertain actions — the point where the numbers in this chapter become the inputs to a decision rule.
