# How to tell whether an agent actually improved

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** L5 · **Suggested time:** 60–120 minutes with the exercises · **Prerequisites:** Lessons 06 (the agent loop) and 13 (harness engineering)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-11)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working bootstrap and a concrete sense of what a confidence interval can and cannot say. Second pass: Sections 5–9, then run the research experiment in [research.py](research.py) and change one variable at a time. The mathematics in Sections 6 and 8 is the reason the engineering in Sections 7 and 9 exists. Read them in that order and the formulas will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs pairing](#chapter-section-1)
- [2. Six words that do all the work](#chapter-section-2)
- [3. One complete worked example](#chapter-section-3)
- [4. Building the bootstrap](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Reading the interval](#chapter-section-5)
- [6. Why pairing works: the covariance arithmetic](#chapter-section-6)
- [7. What breaks a paired comparison](#chapter-section-7)
- [8. The exact test for paired binary data](#chapter-section-8)
- [9. Freeze before you measure](#chapter-section-9)
- [10. Five misunderstandings](#chapter-section-10)

**Practice and mastery**

- [11. Worked exercises with full solutions](#chapter-section-11)
- [12. Summary and next step](#chapter-section-12)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs pairing

Both agents pass seven of ten tasks. Does that mean they pass the same seven? Align results by task before comparing versions.

![Three-panel example: Matching outcomes — 6 both pass; 2 both fail — Eight outcomes did not change / Changed outcomes — 1 improvement; 1 regression — The changes cancel each other / Headline score — 7/10 → 7/10 — A zero gain can hide a regression](../../docs/diagrams/textbook/33-mobile-example.svg)
**Figure 33.1.** A zero gain can hide a regression.

Imagine you changed one line in a prompt. You run the old agent and the new agent on 100 questions. The old one solves 80. The new one solves 82. Is the new one better?

Your first instinct says yes: 82 is bigger than 80. But that instinct is answering the wrong question. It compares two totals. It never asks whether the *same* questions improved, whether the difference is larger than the noise in the measurement, or whether these 100 questions resemble the questions the agent will meet tomorrow.

Consider a second possibility. The new agent fixed 5 questions the old one failed — and broke 3 questions the old one solved. The net is still +2. But the story is different: the change helped in one place and hurt in another. A report that says only "+2 points" hides the 3 regressions. If one of those 3 was a safety check, the "+2" is not an improvement at all. It is a trade, and a bad one.

Now consider a third possibility. The 100 questions are not 100 independent questions. Perhaps 20 of them are five rewordings each of 4 underlying tasks. Then a single lucky change counts five times, and the "100 questions" are really 4 questions wearing disguises. The totals look solid. The evidence is thin.

This chapter is about the discipline that separates "the number went up" from "the agent got better." It has three parts, and they fit in one sentence: **compare on identical tasks, count wins and losses separately, and put an honest interval around the difference.**

![Freeze tasks, pair results, resample pairs](../../docs/diagrams/textbook/33-concept.svg)

**Figure 33.2.** Freeze the task set, run both versions on the same tasks, pair the results per task, and resample the pairs. Each step protects the comparison from a different kind of self-deception.

<a name="chapter-section-2"></a>

## 2. Six words that do all the work

Before any formula, any code, or any interval, there are six words. Learn them properly and the rest of the chapter is variations on a theme. Rush past them and every later section will feel mysterious.

### paired evaluation

A paired evaluation runs two versions of an agent on the *same* task set, with the *same* task IDs, and compares the results task by task. The pairing is the point: each task serves as its own control.

### delta (Δ)

Delta is the mean per-task difference: for each task, subtract the old result from the new result, then average. With binary scores (1 for correct, 0 for wrong), delta is the change in accuracy — but it is computed from the differences, not from the two totals.

$$\Delta = \frac{1}{n} \sum_{i=1}^{n} d_i$$

Here $\Delta$ is the mean improvement (the delta), $n$ is the number of tasks, $d_i$ is the per-task difference on task $i$ (new score minus old score: $+1$ for a win, $-1$ for a loss, $0$ for agreement), and the sum runs over all tasks from $i = 1$ to $i = n$.

### discordant pair

A discordant pair is a task where the two versions disagree: one succeeds and the other fails. Only discordant pairs carry information about which version is better. Tasks where both succeed or both fail tell you about difficulty, not about the difference.

### bootstrap

A bootstrap estimates uncertainty by resampling the observed data with replacement, many times, and watching how much the estimate wobbles. Here, the unit resampled is the *pair* — both scores from the same task, together — never one version's scores alone.

### confidence interval (CI)

A 95% confidence interval is a range produced by a procedure that, under its assumptions, covers the true value in about 95% of repeated experiments. It is a statement about the procedure, not a 95% probability that this particular interval contains the truth.

### cluster

A cluster is a group of tasks that are not independent: paraphrases of the same question, questions from the same user, tasks sharing one source document. When tasks come in clusters, the cluster — not the individual task — is the unit that must be resampled.

Notice what is missing from these definitions. There is no mention of a p-value, a significance test, or a particular statistics package. That is deliberate. The comparison is a design idea, not a library call. You can understand all of it with a hundred 0s and 1s, no GPU, no API key, no account. That is exactly what this chapter does.

One more distinction, because it prevents the most common confusion later: **delta is not the difference of two accuracies computed separately.** It is the mean of the per-task differences. The two numbers happen to be equal — the mean of differences equals the difference of means — but only the per-task version lets you see wins, losses, and regressions. The totals hide them. Section 3 makes this concrete.

<a name="chapter-section-3"></a>

## 3. One complete worked example

Let us work one example all the way through by hand, because every later section refers back to these numbers. Two versions of an agent, 100 tasks, binary scores.

Here is the full picture, in a two-by-two table. Read it as four groups of tasks:

|  | New correct | New wrong | Row total |
|---|---|---|---:|
| **Old correct** | 77 | 3 | 80 |
| **Old wrong** | 5 | 15 | 20 |
| **Column total** | 82 | 18 | 100 |

Four numbers do all the work:

- **77 tasks where both succeed.** These tasks are easy for both versions. They tell you the task set is partly easy. They tell you nothing about which version is better.
- **15 tasks where both fail.** These tasks are hard for both versions. They tell you the task set has a hard core. They also tell you nothing about which version is better.
- **5 tasks where only the new version succeeds.** These are the **wins**. The change helped here.
- **3 tasks where only the old version succeeds.** These are the **losses**, or regressions. The change hurt here.

![Both succeed 77, 5 improved and 3 regressed, both fail 15](../../docs/diagrams/textbook/33-worked.svg)

**Figure 33.3.** The 100 tasks split into four groups. Only the 8 discordant tasks — 5 wins and 3 losses — carry information about the difference. The other 92 measure difficulty, not improvement.

Now compute delta. Each task contributes a difference $d_i = B_i - A_i$, where $B_i$ is the new version's score on task $i$ (1 for correct, 0 for wrong) and $A_i$ is the old version's score on the same task: $+1$ for a win, $-1$ for a loss, 0 for the other 92 tasks. The sum is 5 − 3 = 2. Divide by 100 tasks:

> $$\Delta = \frac{5 - 3}{100} = 0.02$$
>
> The new version is 2 points better on average — 5 wins against 3 losses. Here 5 is the number of wins, 3 is the number of losses, and 100 is the number of tasks.

That is the whole calculation, and it already contains the chapter's first lesson: **the totals (80 and 82) never appear in it.** Delta comes from the 8 discordant tasks alone. The 92 tasks where both versions agree cancel out exactly. If you only reported "80 vs 82", you would know the delta but not the wins, not the losses, and not whether the change broke anything.

Two more things deserve attention before we move on.

First, **the discordant count is small: 8 out of 100.** That matters more than the delta itself. A difference built on 8 tasks is a difference built on little evidence. If those 8 tasks had split 4–4 instead of 5–3, the delta would be exactly zero. One task flipping sides moves the delta by 0.01 — half its size. Keep that fragility in mind; Section 5 quantifies it.

Second, **the regressions are not a footnote.** Three tasks that used to work now fail. Before shipping this change, someone should look at those 3 tasks and ask what they have in common. If they share a pattern — say, all three involve a refusal, or a date, or a tool with a side effect — the change has a systematic weakness, and the +2 average is the wrong headline. A launch decision needs wins, losses, and the interval. Never just the delta.

<a name="chapter-section-4"></a>

## 4. Building the bootstrap

Delta is a point estimate: one number, 0.02, from one run of 100 tasks. But a different 100 tasks would give a different delta. How much would it wobble? That is what the bootstrap answers — by pretending the 100 tasks you have are the whole world, and re-drawing new task sets from them.

Here is the complete research code. It is short, and you should read every line of it, because there is nothing else hiding behind it — no statistics library, no hidden assumption, no magic.

```python
import random, statistics

def interval(old, new, paired, draws=2000):
    if len(old) != len(new) or not old:
        raise ValueError("unpaired")
    rng = random.Random(42)
    n = len(old)
    values = []
    for _ in range(draws):
        i = rng.choices(range(n), k=n)
        j = i if paired else rng.choices(range(n), k=n)
        values.append(statistics.mean(new[b] - old[a] for a, b in zip(i, j)))
    values.sort()
    return [values[int(.025 * draws)], values[min(draws - 1, int(.975 * draws))]]

def experiment():
    old = [1] * 80 + [0] * 20
    new = [1] * 77 + [0] * 3 + [1] * 5 + [0] * 15
    d = [b - a for a, b in zip(old, new)]
    return {"delta": statistics.mean(d), "wins": d.count(1), "losses": d.count(-1),
            "paired_ci": interval(old, new, True),
            "independent_ci": interval(old, new, False)}
```

Run it from the repository root — no API key or GPU is needed:

```bash
python lessons/33-paired-evals/research.py
```

Or [run the notebook in Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/33-paired-evals/research.ipynb). Run the original, save the output, change one variable, and compare.

Let us take `interval` apart line by line.

`rng = random.Random(42)` fixes the seed. The same code always produces the same interval. That is not a detail; it is what makes the experiment reproducible. Anyone who runs this code gets the same numbers, and anyone who changes the seed can measure how much the interval wobbles from Monte Carlo noise alone. Section 5 does exactly that.

`i = rng.choices(range(n), k=n)` draws n task indices **with replacement**. Some tasks appear twice, some three times, some not at all. That is the whole trick: each draw is a new imaginary task set of the same size, built only from the tasks you actually observed. Duplicates are expected. A task that appears twice counts twice, because in the imaginary world it was sampled twice.

Then comes the line that decides whether the comparison is honest:

- **Paired branch: `j = i`.** The same index list is reused for both versions. Task 7's old score is always compared with task 7's new score. The pairing survives the resampling. This is the correct branch for a paired evaluation.
- **Independent branch: `j = rng.choices(range(n), k=n)`.** A *second*, independent index list is drawn for the new version. Task 7's old score might be compared with task 41's new score. The pairing is destroyed. This branch is deliberately wrong for paired data — it is included so you can see how much the answer changes when you break the pairing.

Each draw computes one mean difference, `statistics.mean(new[b] - old[a] for a, b in zip(i, j))`. After 2,000 draws there are 2,000 plausible deltas. Sorting them and taking the 2.5th and 97.5th percentiles gives the interval: the middle 95% of the plausible values.

![One bag pairs, two bags break the pairing](../../docs/diagrams/textbook/33-paired-bags.svg)

**Figure 33.4.** Drawing both scores from one bag keeps task 7's old score paired with task 7's new score; drawing from two bags compares old task 7 against new task 41, and the pairing is destroyed.

`experiment` builds the fixture from Section 3. Look at how `new` is constructed: `[1]*77 + [0]*3 + [1]*5 + [0]*15`. The four blocks are the four cells of the table — 77 both succeed, 3 only old, 5 only new, 15 both fail — laid out in the same order as `old = [1]*80 + [0]*20`.

The order is arbitrary but the alignment is not: position 78 in `old` is 0 and position 78 in `new` is 1, a win; position 81 is 1 in `old` and 0 in `new`, a loss. If you shuffle one list without shuffling the other, the pairing breaks and every number downstream is garbage. That alignment is the entire content of "paired."

One more line deserves a second look: the guard at the top. `if len(old) != len(new) or not old: raise ValueError("unpaired")`. It refuses to compare lists of different lengths, or empty lists, because a paired comparison without pairs is meaningless. It fails loudly instead of silently computing a number from mismatched data. That is the same honesty as the loop in Lesson 06 refusing to pretend a budget-exhausted run succeeded.

### Trying it with the lab function

The research code is the experiment. The lab function in [solution.py](solution.py) is the tool you will reuse, and your implementation in [exercise.py](exercise.py) must match its contract:

```python
import math, random

def bootstrap(base, candidate, draws=1000, seed=0):
    if not base or len(base) != len(candidate) or draws < 1 or \
            any(v not in (0, 1) for v in [*base, *candidate]):
        raise ValueError('samples')
    d = [b - a for a, b in zip(base, candidate)]
    n = len(d)
    rng = random.Random(seed)
    samples = sorted(sum(rng.choice(d) for _ in range(n)) / n for _ in range(draws))
    q = lambda p: samples[max(0, math.ceil(p * draws) - 1)]
    return sum(d) / n, (q(.025), q(.975))
```

Three differences from `interval` are worth noticing, because each is a design decision:

- **It resamples the differences, not the pairs.** Once `d` is computed, the old and new lists are never touched again. Resampling `d` directly is equivalent to resampling pairs — the difference of a resampled pair is a resampled difference — and it is simpler. But it only works because the pairing was already baked into `d`. If you resampled `old` and `new` separately and then subtracted, you would be back in the independent branch.
- **It validates the inputs strictly.** Empty lists, mismatched lengths, fewer than one draw, or any score that is not exactly 0 or 1 all raise `ValueError`. A score of 0.5 is not a binary outcome, and silently accepting it would produce an interval for a quantity nobody defined.
- **It uses nearest-rank quantiles.** `q(.025)` picks `samples[ceil(0.025 * draws) - 1]` — the 25th smallest of 1,000 sorted draws. That is a choice, not a law. Other quantile definitions would give slightly different endpoints, which is one more reason intervals from different tools differ in the second decimal place.

Run it on the fixture and on the tiny example from the core lesson:

```python
bootstrap([0, 1, 0], [1, 1, 0])          # (0.333..., (0.0, 1.0))
bootstrap([1]*80 + [0]*20,
          [1]*77 + [0]*3 + [1]*5 + [0]*15)  # (0.02, (-0.04, 0.07))
```

The first line is the three-task example: old `[0, 1, 0]`, candidate `[1, 1, 0]`, delta 1/3, interval `(0.0, 1.0)` — the widest possible interval, because three tasks can say almost nothing. The second line is our 100-task fixture. Note that its interval, `(-0.04, 0.07)`, is close to but not identical to the one `research.py` reports.

That is not a bug. `research.py` uses 2,000 draws with seed 42; `bootstrap` uses 1,000 draws with seed 0. Different Monte Carlo draws, slightly different endpoints. The difference itself is information: it tells you how much of the interval is sampling noise in the bootstrap, as opposed to signal in the data.

<a name="chapter-section-5"></a>

## 5. Reading the interval

Run `research.py` and you get this output:

```json
{
  "delta": 0.02,
  "wins": 5,
  "losses": 3,
  "paired_ci": [-0.03, 0.08],
  "independent_ci": [-0.09, 0.13]
}
```

Read it slowly, because the two intervals are the whole chapter in miniature.

The **paired interval is $[-0.03, 0.08]$**. Its width is $0.08 - (-0.03) = 0.11$. The **independent interval is $[-0.09, 0.13]$**. Its width is $0.13 - (-0.09) = 0.22$ — exactly twice as wide. Same data, same delta, same 100 tasks. The only difference is whether the resampling preserved the pairing. Breaking the pairing doubled the uncertainty, because it threw away the information that the two versions ran on the same tasks.

Both intervals contain zero. That is the most important fact in the output, and the easiest to misread. Here is what it does and does not mean:

- **It does mean the data are consistent with no improvement.** A true delta of 0 sits comfortably inside $[-0.03, 0.08]$. A true delta of $-0.02$ (the new version slightly worse) is also inside it. So is $+0.05$.
- **It does not mean the new version is no better.** "Consistent with zero" is not "equal to zero." The interval also contains $+0.08$, a respectable improvement. The data cannot distinguish those possibilities at this sample size.
- **It does not mean the two versions are equivalent.** Equivalence is a much stronger claim, and it needs a different design: a pre-chosen equivalence margin and enough tasks to show the whole interval fits inside it. Section 9 returns to this.

![Paired bootstrap hill is half as wide](../../docs/diagrams/textbook/33-bootstrap-hills.svg)

**Figure 33.5.** The paired bootstrap piles 2,000 deltas into a narrow hill, 0.02 with interval [−0.03, 0.08]; the independent bootstrap spreads the same dots twice as wide.

![Old accuracy 0.80, new accuracy 0.82](../../docs/diagrams/textbook/33-quantitative.svg)

**Figure 33.6.** The two marginal accuracies, 0.80 and 0.82, as bars. The gap between them is the delta, 0.02 — but the bars alone cannot show the wins, the losses, or the width of the interval around the gap.

There is a second way to see the same uncertainty, and it is worth knowing because it explains *why* the interval has the width it does. The per-task differences $d_i$ have a standard deviation $\sigma_d$, and the standard error of their mean is

$$\text{SE} = \frac{\sigma_d}{\sqrt{n}}$$

Here $\sigma_d$ is the standard deviation of the per-task differences (how much individual tasks' differences scatter around the mean), and $n$ is the number of tasks. A rough 95% interval is then $\Delta \pm 1.96 \times \text{SE}$, where $1.96$ is the multiplier for 95% coverage under a normal approximation, and $\text{SE}$ is the standard error above.

For our fixture, $\sigma_d = \sqrt{0.0796} \approx 0.282$, so $\text{SE} \approx 0.282 / \sqrt{100} = 0.028$, and the rough interval is $0.02 \pm 1.96 \times 0.028$, or about $[-0.035, 0.075]$ — close to the bootstrap's $[-0.03, 0.08]$. The bootstrap and the formula agree, which is reassuring: two different routes to the same uncertainty.

But the formula needs the normal approximation, and the bootstrap does not. When the differences are lopsided or the sample is small, trust the bootstrap.

One more number from the run deserves attention: in the paired bootstrap, **28.75% of the 2,000 resampled deltas were zero or negative**. In the independent bootstrap it was 37.7%. Read that plainly: even under the honest paired calculation, more than one resample in four says the new version is no better or worse. That is not a rounding error. That is a change you should not ship on this evidence alone.

> **Key idea.** An interval that contains zero is not a verdict of "no effect." It is a verdict of "not enough evidence." The fix is not a louder claim — it is more tasks, a bigger effect, or a better design. Section 9 covers all three.

<a name="chapter-section-6"></a>

## 6. Why pairing works: the covariance arithmetic

Section 5 showed that pairing halves the interval width. This section shows *why*, with the actual numbers from the fixture. The reason is one term in one formula: the covariance.

Write $A_i$ for the old version's score on task $i$ and $B_i$ for the new version's score on the same task. Both are 0 or 1. The per-task difference is $d_i = B_i - A_i$. The variance of a difference obeys

$$\mathrm{Var}(B - A) = \mathrm{Var}(B) + \mathrm{Var}(A) - 2\,\mathrm{Cov}(A, B)$$

Here $\mathrm{Var}(B)$ is the variance of the new version's scores across tasks (how much they scatter), $\mathrm{Var}(A)$ is the variance of the old version's scores, and $\mathrm{Cov}(A, B)$ is the covariance between the two versions' scores on the same task (how much they move together: positive when tasks that are easy for one version are easy for the other).

Now plug in the fixture's numbers. The old accuracy is 0.80, so $\mathrm{Var}(A) = 0.80 \times 0.20 = 0.16$. The new accuracy is 0.82, so $\mathrm{Var}(B) = 0.82 \times 0.18 = 0.1476$. Both versions succeed together on 77 of 100 tasks, so $\mathrm{E}[AB] = 0.77$, and the covariance is $\mathrm{Cov}(A, B) = 0.77 - 0.80 \times 0.82 = 0.77 - 0.656 = 0.114$. Therefore:

$$\mathrm{Var}(B - A) = 0.1476 + 0.16 - 2 \times 0.114 = 0.0796$$

The covariance term subtracts $0.228$ — it removes almost three-quarters of the raw variance. That is the entire benefit of pairing, expressed as arithmetic: **when two versions agree on most tasks, their shared difficulty cancels out of the difference, and only the disagreements remain.**

Compare the two standard errors:

- **Paired:** $\text{SE} = \sqrt{0.0796 / 100} \approx 0.028$. Interval width about $0.11$.
- **Independent (pairing broken):** $\text{SE} = \sqrt{(0.16 + 0.1476) / 100} \approx 0.055$. Interval width about $0.22$.

The independent calculation keeps the full $\mathrm{Var}(A) + \mathrm{Var}(B)$ and drops the covariance term — exactly what the independent branch of `interval` does by drawing two separate index lists. It answers a different question: how uncertain would the difference be if the two versions had run on *different* task sets? That is a legitimate question, but it is not the question you asked. You ran them on the same tasks. Use the paired answer.

When does pairing *not* help? When the covariance is near zero — when the two versions' successes are unrelated. That happens if the versions are so different that they succeed on unrelated tasks, or if the task set is so easy or so hard that almost every task is a 1–1 or 0–0 agreement with no pattern... actually, agreement is exactly what creates covariance.

The precise statement is: **pairing helps in proportion to the covariance, and the covariance is large exactly when the versions agree on which tasks are hard.** In practice, two versions of the same agent almost always agree a lot, so pairing almost always helps. But the help is not free: it depends on running both versions on identical tasks, with identical prompts, identical tools, and identical evaluation.

Change any of those between the runs and the pairing is broken in fact even if the task IDs match.

A final consequence, because it drives real decisions: the standard error shrinks with $\sqrt{n}$. Quadrupling the task set from 100 to 400 halves the standard error, from about $0.028$ to about $0.014$, and the rough interval narrows from $[-0.035, 0.075]$ to about $[-0.008, 0.048]$. Still contains zero — because the effect, 0.02, is small relative to the noise. **Small effects need large samples, and no amount of statistical cleverness substitutes for that.** If the true improvement is 2 points and the noise per task is what it is, the honest options are more tasks or a bigger improvement, not a fancier interval.

<a name="chapter-section-7"></a>

## 7. What breaks a paired comparison

A paired bootstrap is a precise instrument with narrow assumptions. Break an assumption and the interval is still a number — it is just no longer an honest one. There are four ways to break it, and each has a concrete symptom.

**Unpaired comparison.** Running the two versions on different task sets, or shuffling one list without the other, destroys the pairing. The symptom is an interval twice as wide as it should be — Section 5's $[-0.09, 0.13]$ instead of $[-0.03, 0.08]$ — and a comparison that cannot see regressions at all, because there is no per-task difference to count.

The fix is procedural, not statistical: freeze one task list, run both versions on it, align by task ID, and check the alignment before computing anything. The `ValueError("unpaired")` guard in `research.py` catches mismatched lengths. It cannot catch a silent shuffle. Only a check of the IDs can.

**Correlated tasks.** The bootstrap assumes the resampled units are independent. Paraphrases of the same question are not. Suppose your "100 tasks" are 20 users with 5 paraphrases each, and one user's paraphrases all flip together. Resampling rows treats those 5 flips as 5 independent pieces of evidence. They are one.

Here is the sharpest demonstration, and you can run it yourself:

```python
bootstrap([0]*5, [1]*5)   # (1.0, (1.0, 1.0))
```

Five paraphrases of a single task, all wins. The row bootstrap returns a delta of 1.0 with an interval of $(1.0, 1.0)$ — perfect certainty, zero width — from what is really one observation. Now spread the same 5 wins over 5 independent tasks in a 100-task set:

```python
bootstrap([0]*100, [1]*5 + [0]*95)   # (0.05, (0.01, 0.09))
```

Same 5 wins, honest interval, width 0.08. The difference between the two calls is not the data — it is what the resampling unit pretends the data are. **When tasks come in clusters, resample the clusters.** Draw whole users (or whole source documents, or whole question families) with replacement, and take all their tasks together. The interval will get wider, and the wider interval is the honest one. The deep dive's intermediate exercise asks you to build exactly this: five paraphrases per user, bootstrap the users, watch the interval widen.

![Resample the person, not the balloon](../../docs/diagrams/textbook/33-resample-people.svg)

**Figure 33.7.** Each person holds five same-coloured balloons — their paraphrases. Plucking single balloons tears the bunches apart; grabbing whole people keeps every bunch intact. Resample the cluster, not the item.

**Repeated tuning on the same set.** Every time you look at the test set, change something, and look again, the test set stops being a neutral judge. The best-looking change after twenty tries is partly the change and partly the luck of those particular tasks. The interval does not know about the nineteen tries that came before it, so it reports the certainty of one comparison, not twenty.

The symptom is a delta that looks real on the tuning set and vanishes on fresh tasks. The fix is a holdout: a task set nobody tunes against, evaluated once, at the end. Section 9 makes this a launch gate.

**Small samples and rare events.** The three-task example from Section 4 returns an interval of $(0.0, 1.0)$ — the whole range. That is the bootstrap being honest: three tasks cannot support a claim. The four-task example from the deep dive is nearly as stark: old $[1, 1, 0, 0]$, new $[1, 0, 1, 1]$, delta $0.25$, interval $(-0.75, 1.0)$.

A 25-point improvement with an interval that spans almost the entire range is not an improvement. It is a rumor. And when the discordant count is tiny — say 2 wins and 0 losses — the percentile interval can collapse to a point or behave oddly at the boundary, because resampling a handful of nonzero differences produces only a handful of distinct means.

For small discordant counts, prefer the exact test in Section 8, and say plainly that the sample is too small.

> **Common mistake.** Treating the bootstrap interval as a guarantee about the next deployment. It is a statement about the estimation procedure on tasks like these, under the assumption that the tasks are representative and independent (or correctly clustered). If the deployment tasks differ — new users, new topics, new tools — the interval says nothing about them. Representativeness is a property of the task set, not of the statistics.

<a name="chapter-section-8"></a>

## 8. The exact test for paired binary data

The bootstrap is approximate: it leans on resampling and on percentiles of resampled means. For paired binary outcomes there is also an exact test, and it is worth knowing, because it needs no resampling at all and it is the right tool when the discordant count is small.

The test is McNemar's exact test. It looks only at the discordant pairs — the 5 wins and 3 losses — and asks: if the two versions were truly equal, how surprising is a split this lopsided or more? Under equality, each discordant pair is a fair coin flip: win or loss with probability $1/2$ each. With $n_d$ discordant pairs and $m$ in the minority direction, the two-sided exact p-value is

$$p = 2 \times \frac{\sum_{k=0}^{m} \binom{n_d}{k}}{2^{n_d}}$$

Here $n_d$ is the number of discordant pairs (tasks where the versions disagree), $m$ is the smaller of the win and loss counts (the minority side), $\binom{n_d}{k}$ is the binomial coefficient "choose $k$ from $n_d$" (the number of ways $k$ of the discordant pairs can fall on one side), $2^{n_d}$ is the total number of possible win/loss splits, and the factor of 2 makes the test two-sided (it counts lopsided splits in either direction).

For our fixture, $n_d = 8$ and $m = 3$:

$$p = 2 \times \frac{\binom{8}{0} + \binom{8}{1} + \binom{8}{2} + \binom{8}{3}}{2^8} = 2 \times \frac{1 + 8 + 28 + 56}{256} = \frac{186}{256} \approx 0.727$$

A p-value of about 0.73. Read it plainly: if the versions were truly equal, a split as lopsided as 5–3 (or more) would happen about 73% of the time. That is not surprising at all. It is the ordinary outcome of a fair coin flipped 8 times. **The 5–3 split is noise, and the exact test says so without any resampling.**

Notice what the test ignores: the 77 both-succeed and 15 both-fail tasks. Like delta, it uses only the discordant pairs. That is not a weakness; it is the logic of pairing. Concordant tasks cannot distinguish the versions, so they carry no evidence about the difference, and a test that counted them would be answering a different question.

When to use which:

- **Bootstrap interval** when you want the size of the difference and its uncertainty — the usual case, and the one this chapter's lab implements. It also generalizes beyond binary scores: the same resampling works for graded scores, latencies, or costs, as long as the unit resampled is the pair.
- **McNemar exact test** when the discordant count is small (roughly below 25) and you want a p-value without relying on resampling or normal approximations. It answers "is there any difference?" — not "how big is it?" — so report it alongside the interval, never instead of it.
- **Neither** when the tasks are clustered and you have not resampled clusters, or when the set has been tuned against repeatedly. Both methods inherit the broken assumption silently.

One more caution, because it is the most misread number in statistics: **a p-value of 0.73 is not the probability that the versions are equal.** It is the probability of seeing a split this lopsided *if* they were equal. And a small p-value would not be the probability that the new version is better, either. If you want a decision — ship or not — use the interval, the wins and losses, and a pre-chosen minimum effect from Section 9. The p-value is a check, not a verdict.

<a name="chapter-section-9"></a>

## 9. Freeze before you measure

Everything so far assumed the comparison was designed before it was run. In practice, that assumption is the first thing to break, and the breakage is usually invisible. This section turns the assumptions into a checklist you complete *before* evaluating — because a gate decided after seeing the results is not a gate.

Freeze these before the first run:

- **The task set and its IDs.** One list, versioned, identical for both versions. Any task added, removed, or reworded after the freeze invalidates the pairing for that task.
- **The prompts, model versions, tools, and evaluator.** A comparison between "old prompt on model X" and "new prompt on model Y" measures two changes at once. Freeze all but the one thing under test.
- **The minimum meaningful effect, $\delta_{\min}$.** The smallest improvement worth shipping — say, 3 points, or a specific reduction in regressions. Here $\delta_{\min}$ is the pre-chosen threshold for a meaningful improvement, stated in the same units as delta. If the interval's lower end is below $\delta_{\min}$, the change has not earned its launch, even if the delta is positive.
- **The launch rule.** Write it as a sentence: "Ship if the paired interval excludes zero, the lower end exceeds $\delta_{\min}$, and regressions are at most 1% of tasks." A rule written after the results is a rationalization, not a rule.
- **The holdout.** A task set reserved for the final check, never used for tuning. If the tuning set says +2 and the holdout says −1, believe the holdout.

Then report these, every time, without exception:

- **Wins and losses separately**, not just the delta. A +2 built from 5 wins and 3 losses is a different change from a +2 built from 20 wins and 18 losses — the second has far more churn, and churn is risk. (At fixed marginals of 0.80 and 0.82, the maximum discordance is 20 wins against 18 losses, with a per-task variance of $0.3796$ and a standard error of about $0.062$ — more than double the $0.028$ of our 5–3 fixture. Same delta, twice the noise.)
- **The interval and how it was computed**: paired bootstrap, number of draws, seed, and whether clusters were resampled.
- **The regressions, inspected.** Look at the actual tasks that regressed. Name the pattern, or state that no pattern was found.
- **The limits.** Sample size, task-set coverage, and anything tuned against the set.

> **Key idea.** A confidence interval is not proof of equivalence, and a positive delta is not proof of improvement. The proof is a frozen design, a pre-chosen threshold, an interval that clears it, and a holdout that agrees. Anything less is a number looking for a decision it has not earned.

<a name="chapter-section-10"></a>

## 10. Five misunderstandings

If you take only one section of this chapter into a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real launches.

> **Misunderstanding 1 — "82 vs 80 means the new version is better."** No. It means the totals differ by 2. The paired delta is also 0.02, but the interval is $[-0.03, 0.08]$, the wins are 5 against 3 losses, and 28.75% of bootstrap resamples say zero or worse. "Better" is a claim about the difference and its uncertainty, not about two totals.

> **Misunderstanding 2 — "The interval contains zero, so the versions are equivalent."** No. The interval contains zero, +0.05, and −0.02. Equivalence means the whole interval fits inside a pre-chosen margin around zero — and nobody chose a margin here. Absence of evidence is not evidence of absence.

> **Misunderstanding 3 — "A narrower interval is always better."** No. An interval can be narrow because the method is wrong: resampling rows instead of clusters, or tuning until the interval looks good, both shrink the interval while destroying its meaning. A narrow interval from a broken assumption is worse than a wide honest one.

> **Misunderstanding 4 — "The bootstrap proves the new version will do better in production."** No. The bootstrap describes uncertainty over tasks like the ones in the set, assuming they are representative. Production tasks differ — new users, new phrasing, new edge cases — and the interval says nothing about them. Representativeness is earned by the task set, not by the statistics.

> **Misunderstanding 5 — "More tasks always fix a weak result."** No. More tasks shrink the interval, but they do not fix a broken pairing, clustered tasks treated as independent, or a set tuned against twenty times. More data under a broken design is more confident error. Fix the design first; then add tasks.

<a name="chapter-section-11"></a>

## 11. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of counting wins and losses before believing a delta.

### Q1 · Beginner: compute the delta

**Question.** 100 tasks: both correct 77, only old 3, only new 5, both fail 15. Compute the delta and explain its significance.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Build the difference for each task: +1 for the 5 wins, −1 for the 3 losses, 0 for the other 92. The sum is $5 - 3 = 2$. Divide by the number of tasks:

$$\Delta = \frac{5 - 3}{100} = 0.02$$

**Answer.** Delta is 0.02, from 5 wins against 3 losses. The paired bootstrap interval is $[-0.03, 0.08]$, which contains zero, and the exact McNemar p-value is about 0.727. The effect is small, the evidence is thin, and the correct statement is "not enough evidence," not "no improvement" and not "improvement."

**What this teaches.** Delta comes from the discordant pairs alone. The 92 concordant tasks cancel out. And a delta without an interval is a rumor with a decimal point.

</details>

### Q2 · Calculation: the regression that the average hides

**Question.** Old $[1, 1, 0, 0]$, new $[1, 0, 1, 1]$. Compute the differences, the delta, and the bootstrap interval. What does the average hide?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The differences are $d = [0, -1, 1, 1]$: task 1 unchanged, task 2 regressed, tasks 3 and 4 improved. The mean is $\Delta = (0 - 1 + 1 + 1) / 4 = 0.25$. Run the lab function:

```python
bootstrap([1, 1, 0, 0], [1, 0, 1, 1])   # (0.25, (-0.75, 1.0))
```

**Answer.** Delta is 0.25, interval $(-0.75, 1.0)$. The average hides a regression: one task that used to succeed now fails. A report saying "+25 points" conceals it completely. And the interval spans nearly the whole range — four tasks cannot support a claim of any size.

**What this teaches.** Always report wins and losses separately. The delta is a net; nets hide what they catch. And tiny samples produce intervals so wide that the point estimate is decoration.

</details>

### Q3 · Coding: implement and test the bootstrap

**Question.** Implement `bootstrap(base, candidate, draws=1000, seed=0)` from [exercise.py](exercise.py), and add tests for the contract: identical inputs give a zero interval, results are reproducible for a fixed seed, and invalid inputs raise `ValueError`.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The implementation is [solution.py](solution.py), traced line by line in Section 4. The tests are the interesting part, because two of them test properties rather than values:

```python
# Identical inputs: every difference is 0, so every resample mean is 0.
assert bootstrap([0, 1], [0, 1]) == (0, (0, 0))
assert bootstrap([1, 0], [1, 0]) == (0, (0, 0))

# Reproducibility: same seed, same result, twice.
a = bootstrap([0, 1, 0], [1, 1, 0], 100, 42)
assert a == bootstrap([0, 1, 0], [1, 1, 0], 100, 42)
assert a[0] == 1 / 3

# Invalid inputs raise.
for bad in ([], [0, 1, 2], [0.5]):
    try:
        bootstrap(bad, bad)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")
```

The first test is a degenerate case with a sharp meaning: if the two versions agree on every task, the paired delta is zero in *every* resample, not just on average. The interval collapses to a point, $(0, 0)$ — and that point is honest, because there is genuinely no variation to measure.

Contrast this with Section 7's cluster example, where the interval also collapsed to a point but the collapse was a lie: there the resampling unit was wrong. Same shape, opposite meanings. The difference is whether the unit resampled was actually independent.

**What this teaches.** Test the degenerate cases: they are where a wrong implementation most often looks right. And a zero-width interval is a claim of certainty — always ask what earned it.

</details>

### Q4 · Intermediate: clusters and tuning

**Question.** Your task set has 20 users with 5 paraphrases each. How do you bootstrap it, and what goes wrong if you bootstrap rows instead? How do you protect the comparison from repeated tuning?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Resample the users, not the rows. Draw 20 users with replacement; for each drawn user, take all 5 of their paraphrases together. Compute the delta on the resampled rows. Repeat 1,000 or 2,000 times and take the 2.5th and 97.5th percentiles. The interval will be wider than the row bootstrap — that width is the price of honesty, and it is the interval you should report.

Row bootstrapping instead treats 5 paraphrases of one user's question as 5 independent pieces of evidence. Section 7 showed the extreme: 5 paraphrases of one task, all wins, row-bootstrapped to $(1.0, (1.0, 1.0))$ — perfect certainty from one observation. With 20 users the distortion is subtler but the direction is the same: the interval is too narrow, and a change can look significant when the evidence is really one user's phrasing.

Against repeated tuning, freeze a holdout before tuning starts and evaluate it once, at the end. Record the number of tuning rounds and the minimum effect $\delta_{\min}$ in advance. If the tuning set and the holdout disagree, believe the holdout and say so in the report.

**What this teaches.** The resampling unit must be the independent unit. Everything else — the draws, the percentiles, the seed — is mechanics. Get the unit wrong and the mechanics produce confident nonsense.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that a new agent version is genuinely better than the old one?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a task suite that covers immediate success, multi-step work, malformed proposals, slow polling, permanently pending jobs, and tool exceptions — the failure modes from Lessons 06 and 13, not just the happy path. For each task, record the expected environment state, the allowed tools, and the budgets.

Run both versions on the same task IDs, the same prompts, and the same evaluator. Report the paired delta, the bootstrap interval with draws and seed, wins and losses separately, the inspected regressions, and the McNemar p-value as a check. Pre-register $\delta_{\min}$ and the launch rule before running anything. Evaluate a holdout once at the end.

For stochastic models, fix the model versions and seeds, and run each version on the same tasks so the comparison measures the version rather than the luck of a particular sample. If tasks are clustered by user or source, resample clusters. If the interval clears $\delta_{\min}$ on the tuning set, confirm it on the holdout before shipping.

**Limits.** A frozen suite establishes mechanism behavior, not live-model quality: a detector that is perfect on deterministic fixtures can still fail on a real service with variable latency and ambiguous errors. Task sets drift from production traffic, and no interval covers that drift. State these limits in the report, alongside the results. Simulated results are not production measurements.

</details>

<a name="chapter-section-12"></a>

## 12. Summary and next step

The chapter in six sentences.

Compare versions on identical tasks, because only the per-task difference can show wins, losses, and regressions — the totals cannot. Delta is the mean of the differences, $(5 - 3) / 100 = 0.02$ in our fixture, and it comes from the 8 discordant tasks alone. The bootstrap measures the delta's wobble by resampling whole pairs with replacement; breaking the pairing doubles the interval width, from $0.11$ to $0.22$, because it discards the covariance that pairing exploits.

The interval $[-0.03, 0.08]$ contains zero, which means "not enough evidence," not "no effect" and not "equivalent." Clusters must be resampled as clusters, tuning needs a holdout, and a launch needs a frozen design with a pre-chosen minimum effect. And the exact McNemar test, $p \approx 0.727$ for a 5–3 split, says the same thing as the interval without any resampling: eight discordant pairs cannot settle a 2-point claim.

**Self-check.** Can you explain why the paired interval is half the width of the independent one, using the covariance term? Can you compute delta, wins, and losses from a two-by-two table without looking at the totals? Can you write a new assertion, add it to the tests, and show it failing on an incorrect implementation — for example, one that resamples the two versions independently?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 33-paired-evals --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into clustered resampling and a layered research experiment. Lesson 34 turns evaluation into a continuous practice — the point where a single comparison becomes a system that watches every release.
