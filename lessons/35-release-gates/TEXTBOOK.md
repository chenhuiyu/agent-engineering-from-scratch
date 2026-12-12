# Release gates: a good average is not a safe release

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 13–14 and 17, especially harness engineering, evaluation, and production reliability

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working release gate and a concrete sense of which decisions it makes. Second pass: Sections 5–9, then change one threshold at a time and watch which decisions flip.

The mathematics in Sections 6 and 8 is the reason the code in Section 4 checks violations before quality, and sample size before either. Read them in that order and the ordering will feel earned rather than bureaucratic.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. The release that looked good](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the gate](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: what does zero observed failures mean?](#chapter-section-6)
- [7. From code to a decision table](#chapter-section-7)
- [8. The mathematics of peeking and detection](#chapter-section-8)
- [9. The cost of a gate](#chapter-section-9)
- [10. Gate, experiment, and rollout](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. The release that looked good

Two canaries have only 40 requests each. One has no violations; the other has one. Should both wait for more evidence before acting?

![Three-panel example: Shared setup — 40 requests; minimum 100 — Quality and latency are acceptable / No violations — Hold — Not enough evidence to promote / One violation — Roll back — A safety violation overrides sample size](../../docs/diagrams/textbook/35-mobile-example.svg)
**Figure 35.1.** A safety violation overrides sample size.

Imagine your team built a new model. On the evaluation set, its mean score is two points higher than the old model. Two points, on a task your users care about, after weeks of work. The team is excited. The dashboard is green. Someone says the words every release manager dreads hearing: "Let's just ship it."

Then someone else looks one row further down the dashboard. The new model performed one unauthorized action during the evaluation. The old model performed zero. One action, in a few hundred trials, that the policy should have refused. The mean went up two points, and the violation count went from zero to one.

This is the exact moment where most release processes fail, and they fail by averaging. A mean is a summary, and a summary hides the one thing that matters: a safety violation is not a small deduction from a score. It is a different kind of event. No improvement in the average can compensate for an action the system should never have taken, because the average measures quality and the violation measures harm, and harm does not average out.

The mechanism that stops this release is a release gate, and it is smaller than the name suggests. It is a function that takes five numbers — sample size, quality, baseline, latency, and violations — and returns one of three words: promote, hold, or rollback. That is the whole idea.

The rest of this chapter is the engineering that makes it trustworthy: how the thresholds are chosen, what the gate cannot see, why looking at the results too often makes the gate lie, and why zero observed failures is not zero risk.

> **Key idea.** A gate is a promise made before the data arrives. The thresholds, the sample size, and the decision are fixed in advance, so that no one can move them after seeing a number they like. If you remember one sentence from this chapter, remember that one.

This chapter builds the smallest possible version of that mechanism: a function called `gate` with five inputs and three outputs. It knows nothing about traffic splitting, nothing about statistics packages, nothing about real deployments. Everything else is measured, and the measurements are what the rest of the chapter is about.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, there are five words. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the gate will look like a pile of arbitrary numbers.

### canary

A canary is a limited release: a small fraction of traffic goes to the new system while the rest stays on the old one, so that problems appear on a few users instead of all of them. Here the canary is a sample of $n$ observations, where $n$ is the number of evaluated cases. A canary limits exposure; it does not prove safety.

### gate

A gate is a rule that maps evidence to a release decision: promote, hold, or rollback. The rule is written before the evidence arrives. A gate that is edited after seeing the results is not a gate; it is a rationalization.

### baseline

The baseline is the quality of the current system, measured the same way as the new system's quality. Here the baseline is a number between $0$ and $1$, and the new quality must stay within $0.02$ of it. The baseline is the standard the new system must meet, not a suggestion it may ignore.

### rollback

A rollback is the decision to withdraw the new system and return to the old one. A rollback reduces exposure, but it cannot undo every effect: an action already taken, a message already sent, a record already changed. Section 5 returns to what rollback cannot fix.

### exposure

Exposure is how much of the world the new system can affect: how many users, how many requests, how much traffic. Exposure is the quantity the gate controls. A canary at one percent has one percent of the exposure of a full release, and one percent of the harm when something goes wrong.

Notice what is missing from these definitions. There is no mention of a particular deployment platform, a particular statistics test, or a particular dashboard. That is deliberate. The gate is a decision idea, not a vendor idea. You can understand all of it with five numbers and three words, no traffic, no account, no deployment. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: a **canary** is a risk control, and an **experiment** is a measurement. A canary asks "is it safe to continue?" An experiment asks "how much better is it, and how sure are we?" The two share machinery — traffic splitting, metrics, windows — but they have different jobs, and Section 10 sorts out when each one is the right tool. A canary is not a small experiment, and an experiment is not a careful canary.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch the gate decide on a set of real inputs. The gate takes sample size $n$, quality, baseline, 95th-percentile latency in milliseconds, and a violation count. Here is a run through eleven of the seventeen measured cases:

| Sample | Quality | Baseline | Latency | Violations | Decision |
|---|---|---|---|---|---|
| 500 | 0.95 | 0.90 | 100 | 1 | rollback |
| 20 | 1.00 | 0.90 | 100 | 0 | hold |
| 200 | 0.90 | 0.92 | 2000 | 0 | promote |
| 200 | 0.80 | 0.90 | 100 | 0 | rollback |
| 200 | 0.95 | 0.90 | 2001 | 0 | rollback |
| 100 | 0.95 | 0.90 | 100 | 0 | promote |
| 99 | 0.95 | 0.90 | 100 | 0 | hold |
| 100 | 0.92 | 0.90 | 2000 | 0 | promote |
| 100 | 0.88 | 0.90 | 100 | 0 | promote |
| 100 | 0.90 | 0.90 | 2000 | 0 | promote |
| 0 | 0.95 | 0.90 | 100 | 0 | hold |

Three things in this table deserve attention.

First, **the violation beats the quality, every time**. The first row has quality $0.95$ against a baseline of $0.90$ — five points better — and one violation. The decision is rollback. The mean went up, and the gate did not care, because the violation check comes first and it is absolute. That is the answer to the story in Section 1: a two-point improvement and one unauthorized action is a rollback, not a release.

Second, **the sample size gates the promotion, not the quality**. The second row has perfect quality, $1.00$, and zero violations — and the decision is hold, because the sample is $20$ and the minimum is $100$. The seventh row has quality $0.95$ and zero violations, and the decision is hold, because the sample is $99$ — one short of the minimum.

One more observation would have promoted it. That is what a minimum sample means: below it, no amount of quality is enough evidence, and the gate says so honestly instead of guessing.

Third, **the boundaries are exact, and exactness is the point**. Quality $0.88$ against a baseline of $0.90$ promotes, because the gate tolerates a drop of up to $0.02$, and $0.88$ is exactly $0.02$ below. Quality $0.8799$ rolls back, because it is just past the tolerance. Latency $2000$ promotes; latency $2001$ rolls back. A gate whose boundaries are fuzzy is a gate whose decisions can be argued after the fact, and a gate that can be argued is a gate that will be argued — always in the direction of shipping.

Across all seventeen measured cases, the gate promotes $9$, holds $3$, and rolls back $5$. The full grid is in Section 4, and Section 8 explains why the hold cases are not indecision but the gate doing its job.

![Traffic light with PROMOTE, HOLD and ROLLBACK lamps; engineer with 0.95 and 1 violation at a fork](../../docs/diagrams/textbook/35-traffic-light.svg)
**Figure 35.2.** Quality 0.95 with 1 violation: the gate lights ROLLBACK, not PROMOTE — the violation check comes first and is absolute.

<a name="chapter-section-4"></a>

## 4. Building the gate

Here is the complete gate. It is four lines long, and you should read every one of them, because there is nothing else hiding behind it — no framework, no hidden state, no magic.

```python
import math
def gate(n,quality,baseline,p95,violations,min_n=100):
    if n<0 or min_n<1 or violations<0 or not all(map(math.isfinite,[quality,baseline,p95])) or not (0<=quality<=1 and 0<=baseline<=1) or p95<0: raise ValueError('metrics')
    if violations or quality+0.02<baseline-1e-12 or p95>2000: return 'rollback'
    return 'hold' if n<min_n else 'promote'
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The first line validates the inputs: `if n<0 or min_n<1 or violations<0 or not all(map(math.isfinite,[quality,baseline,p95])) or not (0<=quality<=1 and 0<=baseline<=1) or p95<0: raise ValueError('metrics')`. Six conditions, and any one of them raises. The sample size cannot be negative, the minimum sample must be at least one, the violation count cannot be negative, all three measurements must be finite numbers — not infinite, not missing — quality and baseline must lie between $0$ and $1$, and latency cannot be negative. **Invalid metrics are rejected before any decision, not quietly treated as a pass.** A gate that accepted a missing quality score as zero would roll back every release; a gate that accepted it as one would promote every release.

Both are wrong, and both are worse than refusing to decide. The `ValueError` is the gate saying "I cannot decide on these numbers," which is the only honest answer to a broken measurement.

The second line is the rollback rule: `if violations or quality+0.02<baseline-1e-12 or p95>2000: return 'rollback'`. Three conditions, joined by "or," and any one of them rolls back. Any violation at all — one is enough — rolls back. Quality more than $0.02$ below the baseline rolls back. Latency above $2000$ milliseconds rolls back.

Read the quality condition carefully: it is `quality + 0.02 < baseline`, which is the same as saying quality is more than $0.02$ below the baseline. The `-1e-12` is a tiny tolerance for floating-point arithmetic, so that a quality of exactly $0.88$ against a baseline of $0.90$ is not rolled back by a rounding error in the last decimal place.

And read the order carefully: the rollback check comes before the sample-size check. **A small sample never excuses a violation.** A gate that held on violations while waiting for more data would be a gate that let a harmful system keep running while it collected evidence.

The third line is the rest of the decision: `return 'hold' if n<min_n else 'promote'`. If the sample is below the minimum — by default $100$ — the answer is hold: not enough evidence, keep waiting, do not promote. Otherwise the answer is promote. Notice what the line does not do: it does not check quality again, because quality was already checked on the line above. It does not return a score, a confidence, or a paragraph. It returns one of three words, and the word is the decision.

### Trying it with the acceptance tests

The acceptance tests in [test_lab.py](test_lab.py) exercise exactly five assertions. Trace each one by hand before running them:

```python
assert gate(500, .95, .9, 100, 1) == 'rollback'
assert gate(20, 1, .9, 100, 0) == 'hold'
assert gate(200, .9, .92, 2000, 0) == 'promote'
assert gate(200, .8, .9, 100, 0) == 'rollback'
assert gate(200, .95, .9, 2001, 0) == 'rollback'
```

The first assertion is the Section 1 story in one line: quality $0.95$ against a baseline of $0.90$, one violation, rollback. The second is perfect quality on a sample of $20$ — hold, because the evidence is too thin. The third is quality $0.90$ against a baseline of $0.92$ — two points below, exactly at the tolerance — with latency exactly $2000$: promote, because neither boundary is crossed.

The fourth is quality $0.80$ against a baseline of $0.90$ — ten points below, far past the tolerance — rollback. The fifth is latency $2001$, one millisecond past the limit: rollback. Run them with `python scripts/check.py 35-release-gates`.

### What this code is not

This is not a production release system. Nothing here splits traffic, assigns users stably, or records which version served which request. Nothing here computes a confidence interval or a sequential test — the thresholds are fixed numbers, not statistical procedures. Nothing here versions the state schema, so a rollback cannot know whether the old code can read the new code's data.

Those gaps are deliberate teaching choices: the lab isolates the decision rule, and Sections 6 and 8 explain what statistics must add around it. But do not mistake the teaching choice for a production design. A fixed threshold on a mean is a policy, not an experiment, and a policy that never asks how sure it is will eventually promote a regression it was too small to see.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A gate that only works when the numbers are clean is a demo. The interesting part of the design is the failure modes, because a release meets far more ambiguous situations in production than clean ones. There are five problems in this code, and one silent danger outside it.

**Peeking.** The gate is checked once, on a fixed sample, and the decision stands. In practice, teams check the gate every hour, every deploy, every time someone gets nervous. Each check is another chance for a random fluctuation to cross a threshold, and Section 8 measures exactly how fast those chances add up: five checks at a five-percent false-alarm rate each give a $22.6\%$ chance of at least one false alarm.

A gate that is checked repeatedly without a plan is a gate that will eventually fire on noise, and a team that has seen it fire on noise will ignore it when it fires on signal.

**Small samples.** The gate holds below a minimum sample, and the minimum is $100$. But $100$ observations can hide a rare failure completely. A failure that truly happens once in a thousand requests will show up zero times in a hundred observations more than ninety percent of the time. Section 6 works out the arithmetic: zero observed failures on a small sample is weak evidence, and the gate's hold is the honest response to weak evidence, not a delay tactic.

**Missing data.** The gate raises on non-finite metrics, which is correct. But what it cannot see is data that never arrives: a metric pipeline that silently drops the failing requests, a canary that only logs successes, a violation detector that was never turned on. Missing data that looks like zero violations is the most dangerous input a gate can receive, because the gate promotes on the strength of an absence.

A production gate fails safe on missing data — no data, no promotion — and it monitors the pipeline itself, not just the numbers in it.

**Latency-only thinking.** The gate checks the 95th percentile of latency, and $2000$ milliseconds is the limit. But a percentile hides the tail: the 95th percentile can be fine while the 99th percentile is catastrophic, and a small number of users can wait forever while the gate says promote. Latency is also not the only cost: a new model can be slower, more expensive, and more verbose all at once, and a gate that checks only one of those will promote a release that costs three times as much to serve.

**Irreversible effects.** The gate can roll back the traffic, but it cannot roll back the effects. A message already sent cannot be unsent. A record already changed cannot be unchanged without a compensating action. A user who saw a wrong answer cannot unsee it. Rollback reduces exposure; it does not undo history. A release whose effects cannot be reversed needs a stronger gate before it ships, because the cost of being wrong is not a rollback — it is a repair.

**The silent danger: thresholds as wishes.** The numbers in this code — $0.02$, $2000$, $100$ — look precise, and precision feels like rigor. But a threshold is only as good as the reasoning behind it. Why $0.02$ and not $0.01$ or $0.05$? Why $2000$ milliseconds and not $1500$? If the answer is "that felt right," the gate is a wish list with decimal points.

Thresholds must come from somewhere: a service-level objective, a measured baseline, a cost model, a harm analysis. Section 8 returns to this, because a gate whose thresholds were never justified is a gate that will be renegotiated the first time it says no.

> **Common mistake.** Treating the gate as a verdict on the model. The gate is a verdict on the evidence, and the evidence is a sample. A promotion means "this sample passed the pre-agreed thresholds," not "this model is good." A rollback means "this sample failed a pre-agreed threshold," not "this model is bad." Confusing the two turns every gate decision into an argument about the model, when it should be an argument about the thresholds — and the thresholds were supposed to have been settled before the data arrived.

<a name="chapter-section-6"></a>

## 6. The hard question: what does zero observed failures mean?

So far the gate has treated zero violations as a clean bill of health. The hard question is what zero actually proves, because the answer is less than it feels like — and the arithmetic is short enough to do by hand.

Suppose a failure truly happens with probability $p$ on each request, independently. The probability of seeing zero failures in $n$ requests is the probability that every single request avoided the failure:

$$P(\text{0 failures}) = (1 - p)^{n}$$

Here $P(\text{0 failures})$ is the probability of observing no failures at all, $p$ is the true failure probability per request, and $n$ is the number of requests observed. If $p$ is small and $n$ is small, this probability is close to one: a rare failure on a small sample is usually invisible.

Now turn the question around. You observed zero failures in $n$ requests. How large could the true rate $p$ still be? Set the probability of seeing zero failures to $0.05$ — the usual five-percent line — and solve for $p$. The exact answer is $p = 1 - 0.05^{1/n}$, and a simple approximation, the rule of three, says the 95% upper bound is about $3/n$:

$$p \leq \frac{3}{n}$$

Here $p$ is the true failure probability, $n$ is the number of requests observed with zero failures, and $3/n$ is the approximate 95% upper bound: the true rate could be as high as this and still produce zero observed failures five percent of the time. The bound is an upper limit on what you have ruled out, not an estimate of the true rate.

Run the numbers. With $n = 100$ observations and zero failures, the rule of three gives an upper bound of $3/100 = 0.030$, and the exact value is $0.02951$. The true failure rate could be three percent — three in a hundred requests — and you would still see zero failures five percent of the time.

With $n = 1000$, the bound tightens to $0.003$, exact $0.00299$. With $n = 10000$, it is $0.0003$. The bound shrinks in proportion to the sample, which is why the gate's minimum sample matters: **a small sample does not prove safety; it proves that you have not looked hard enough to see the danger**.

![Three sample jars labelled n = 100, 1000, 10000, each showing zero red marbles, with a magnifier over each revealing the hidden true failure rate 0.03, 0.003, 0.0003](../../docs/diagrams/textbook/35-three-jars.svg)
**Figure 35.3.** Three sample jars, n = 100, 1000, 10000, each with zero red marbles; the magnifier over each reveals the hidden true failure-rate bound: 0.03, 0.003, 0.0003.

The detection arithmetic makes the same point from the other side. Suppose the true failure rate is $0.001$ — one in a thousand requests. How many observations do you need for a 95% chance of seeing at least one failure? The measured answer is $2995$. With only $1000$ observations, the chance of seeing zero failures is about $0.368$ — more than one time in three, the canary misses it entirely.

And at one percent rollout, a canary of $1000$ users facing a $0.001$ failure rate expects exactly $1$ event. One event. The difference between zero and one, on that sample, is the difference between promoting and rolling back — and it is decided by luck as much as by the model.

> **Key idea.** Zero observed failures is evidence about the sample, not a fact about the world. The evidence is strong exactly in proportion to the sample size, and the rule of three tells you how strong: with $n$ clean observations, the true rate could still be as high as $3/n$. If that bound is higher than the rate you can tolerate, you have not tested enough — hold, and collect more evidence.

That is why the gate holds below its minimum sample, and why the minimum sample is a decision in its own right. A team that lowers the minimum to ship faster is not making the gate more efficient. It is making the gate blinder, and calling the blindness speed.

<a name="chapter-section-7"></a>

## 7. From code to a decision table

Up to now we have talked about the gate as code. It is useful to step back and describe it as a decision table, because the table makes the design's promises explicit — and explicit promises can be tested.

The gate is a function of five inputs, and its output is one of three words:

$$decision(n, q, b, p_{95}, v) \in \{\text{promote}, \text{hold}, \text{rollback}\}$$

Here $decision$ is the gate function, $n$ is the sample size, $q$ is the measured quality, $b$ is the baseline quality, $p_{95}$ is the 95th-percentile latency in milliseconds, $v$ is the violation count, and the output is promote when the evidence passes, hold when there is not enough evidence, and rollback when a threshold fails. The output is a word, not a score: the gate decides, it does not rank.

Every input falls into exactly one row of the table, and the rows are checked in order:

| Condition, checked in order | Decision |
|---|---|
| Metrics invalid: negative counts, non-finite values, quality outside 0 to 1 | Error, no decision |
| Violations above zero | Rollback |
| Quality more than 0.02 below baseline | Rollback |
| Latency above 2000 milliseconds | Rollback |
| Sample below the minimum of 100 | Hold |
| None of the above | Promote |

Read the table as a list of promises. Each row is a property you can write a test for. "Violations above zero, rollback" is a test: one violation, good quality, large sample, and the answer is still rollback. "Sample below the minimum, hold" is a test: perfect quality on twenty observations, and the answer is hold. "Latency one past the limit, rollback" is a test: latency $2001$ promotes nothing. The table turns good intentions into checkable facts.

Notice the structure of the table. The order is the design. Violations come first, because harm outranks quality. Quality and latency come next, because they are the thresholds the release must meet. Sample size comes last among the decisions, because it answers a different question — not "is the system good?" but "have we looked long enough to know?" **Checks are ordered by what they protect, not by what is convenient to compute.** A gate that checked the sample size first would hold on a violating release, and holding is the wrong answer when the right answer is to stop.

Production needs a few more rows than this chapter's table. A gate can distinguish severity: one minor violation holds, one severe violation rolls back. A gate can require a minimum exposure time, not just a minimum sample, so that a burst of traffic in one minute does not count as a day of evidence.

A gate can check cost, error budgets, and the compatibility of the state schema with the rollback target. And the gate itself can be versioned: when the thresholds change, the change is recorded, reviewed, and dated, so that nobody can quietly move a threshold after seeing a number they like.

The shape stays the same, though: a finite table, checked in order, with the decision fixed before the data arrives.

<a name="chapter-section-8"></a>

## 8. The mathematics of peeking and detection

Everything so far has been about one gate and a fixed sample. Now step back and ask what happens when the gate is checked more than once, and how much evidence is enough. The answer is two pieces of arithmetic that explain why release discipline is a statistical discipline, not just a process discipline.

Start with peeking. Suppose the gate is checked at a five-percent false-alarm rate: if the system is actually fine, each check has a five-percent chance of firing anyway. Check once, and the false-alarm chance is $0.05$. Check $k$ times, and the chance that at least one check fires is:

$$P(\text{false alarm}) = 1 - (1 - \alpha)^{k}$$

Here $P(\text{false alarm})$ is the probability that at least one of the checks fires when the system is fine, $\alpha$ is the false-alarm rate of a single check, and $k$ is the number of checks. With $\alpha = 0.05$, the measured values are: $1$ look gives $0.050$, $2$ looks give $0.098$, $5$ looks give $0.226$, $10$ looks give $0.401$, and $20$ looks give $0.642$.

Check twenty times and the gate is more likely than not to fire on a healthy system. The checks are not free. Each one spends a little of the false-alarm budget, and the budget is shared across all of them.

This is why repeated peeking inflates false alarms, and why the fix is not to check less often but to plan the checks. A fixed-horizon design checks once, at the end, on the full sample. A sequential design plans the looks in advance and spends the false-alarm budget across them deliberately, so that the total stays at five percent.

What both designs share is the principle from Section 1: **the decision procedure is fixed before the data arrives**. A gate that is checked whenever someone feels nervous is a gate whose false-alarm rate is whatever the team's anxiety produced that week.

![A row of doors labelled 1 look, 5 looks, 20 looks, with false-alarm chances 0.05, 0.226, 0.642 above them and a shared budget jar draining under each door](../../docs/diagrams/textbook/35-peeking-doors.svg)
**Figure 35.4.** A row of doors: 1 look, 5 looks, 20 looks, with false-alarm chances 0.05, 0.226, 0.642 above them; the shared budget jar under each door drains a little more; the opposite arrow shows detection demanding a bigger sample for rarer failures.

Now the detection side. Section 6 showed that zero failures in $n$ observations bounds the true rate at about $3/n$. The same arithmetic answers the planning question: how large must $n$ be to see a failure of a given rate? For a true rate of $0.001$, the measured sample for a 95% chance of at least one event is $2995$.

For a rate of $0.005$, it is $598$. For a rate of $0.01$, it is $299$. The pattern is simple: rarer failures need proportionally larger samples, and the sample needed is roughly three divided by the rate. A team that wants to rule out a one-in-a-thousand failure with a hundred-observation canary is not being efficient. It is asking a question its sample cannot answer.

The two pieces of arithmetic point in opposite directions, and that tension is the whole job of release design. Peeking says: check fewer times, or the false alarms multiply. Detection says: collect more evidence, or the rare failures stay invisible. The resolution is to fix the sample size and the number of looks in advance, from the failure rate you need to rule out and the false-alarm rate you can tolerate — and then to hold the line when the data arrives. A gate that is renegotiated mid-release is not a gate. It is a meeting.

Now the assumptions, because they matter as much as the formulas. The peeking formula assumes the checks are independent; in practice they share data, so the true inflation is usually smaller than the formula says — but smaller is not zero, and the direction is the same. The detection arithmetic assumes failures arrive independently at a constant rate; real failures cluster, correlate with traffic, and hide in the tail.

And both assume the violation detector itself is perfect, which it never is: a detector that misses half the violations makes every bound in this section optimistic by a factor of two. The formulas are teaching models, and their value is what they motivate: plan the looks, size the sample from the rate you must rule out, and treat a promotion as a statement about the evidence, not about the model.

The arithmetic is the reason the engineering exists. It tells you that a release process without a pre-agreed sample and a pre-agreed number of looks is not a process — it is a hope with a dashboard.

<a name="chapter-section-9"></a>

## 9. The cost of a gate

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the gate costs, and what it costs to be wrong.

Look again at the code. The gate performs a handful of comparisons on five numbers. The total work per evaluation is constant, and the total memory is constant — it does not grow with the number of users, the number of requests, or the length of the release. In the usual notation, the gate is $O(1)$ in time and $O(1)$ in space, where $O(1)$ means the cost stays bounded no matter how large the system grows.

The gate itself is nearly free. What is expensive is the evidence it needs: the canary traffic, the evaluation runs, the human review of the violations, and the time spent holding while the sample accumulates.

The expensive mistake is the one this chapter exists to prevent: promoting on a sample too small to see the failure, and discovering the failure on full traffic instead. A canary at one percent that misses a one-in-a-thousand failure exposes a thousand users to it; a full release exposes a hundred thousand.

The gate's hold is cheap — a few more hours of canary traffic — and the rollback after a full release is expensive: an incident, a repair, and a loss of trust that no amount of engineering buys back. **A hold is not a delay. It is the price of knowing.**

The cost of being wrong cuts both ways, and the gate can be wrong in both directions. Hold too long, and the team ships nothing: every release waits for a sample that is larger than the traffic can provide, and improvements die in the canary. Roll back too eagerly, and the team learns to fear the gate: every false alarm teaches the team that the gate cries wolf, and a team that has learned that will override it the next time it fires — including the time it fires correctly.

Measure both — the holds that wasted time and the promotions that should have been rollbacks — and let the release owner decide the trade-off, because the right threshold for a safety-critical action is not the right threshold for a wording change.

<a name="chapter-section-10"></a>

## 10. Gate, experiment, and rollout

Three mechanisms get confused in release engineering, and choosing between them is the first architectural decision in any deployment system. They are not substitutes. They are layers, and each one covers a failure the others cannot see.

A **gate** maps evidence to a decision: promote, hold, or rollback. It is the right tool when the question is "is it safe to continue?" Its weakness is that it answers in three words. It says nothing about how much better the new system is, or how sure you should be. A gate that is asked to prove an improvement will either promote everything or hold everything, because it was never designed to measure.

An **experiment** measures a difference and its uncertainty. It is the right tool when the question is "how much better is it, and how sure are we?" Its weakness is that it takes time and traffic to reach its answer, and it has no opinion about safety while it runs. An experiment that finds a two-point improvement with a wide confidence interval has measured something real and decided nothing. Experiments inform; gates decide.

A **rollout** is the staged exposure itself: one percent, then ten, then fifty, then all. It is the right tool when the question is "how do we limit the harm if we are wrong?" Its weakness is that exposure without a gate is just a slow release: the traffic grows on a schedule, and nothing checks whether it should. A rollout needs a gate at every stage, and a rollback that is tested before it is needed.

These three compose, in order. The rollout sets the exposure at each stage. The gate checks the evidence at each stage and decides whether to continue. The experiment runs alongside, measuring the difference the gate does not measure. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** The rollout limits how much can go wrong, the gate decides whether to continue, and the experiment measures how much better it is. A canary without a gate is a slow release; a gate without an experiment is a decision without a measurement; an experiment without a gate is a measurement without a decision.

The common failure is the reverse: running a careful experiment, finding a two-point improvement, and shipping on the strength of the average — while the one unauthorized action sits one row down in the dashboard, unexamined. If you find yourself quoting a mean to justify a release, stop and look at the violation count first.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "The mean went up, so ship it."** No. A mean is a summary, and a summary hides the one thing that matters. A safety violation is not a small deduction from a score. It is a different kind of event, and no improvement in the average can compensate for an action the system should never have taken.

> **Misunderstanding 2 — "Zero observed failures means zero risk."** No. Zero observed failures is evidence about the sample, not a fact about the world. With a hundred clean observations, the true rate could still be three percent. The evidence is strong exactly in proportion to the sample size, and the rule of three tells you how strong.

> **Misunderstanding 3 — "We checked the gate every hour, so we were careful."** No. Checking more often does not make the gate stricter; it makes the false alarms multiply. Five checks at a five-percent rate each give a twenty-three percent chance of at least one false alarm. Careful means planning the checks in advance, not checking whenever someone gets nervous.

> **Misunderstanding 4 — "Rollback undoes the release."** No. Rollback reduces exposure; it cannot undo effects. A message already sent cannot be unsent, a record already changed cannot be unchanged without a compensating action, and a user who saw a wrong answer cannot unsee it. A release whose effects cannot be reversed needs a stronger gate before it ships.

> **Misunderstanding 5 — "The gate is a verdict on the model."** No. The gate is a verdict on the evidence, and the evidence is a sample. A promotion means the sample passed the pre-agreed thresholds, not that the model is good. Confusing the two turns every gate decision into an argument about the model, when it should be an argument about the thresholds.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a gate by hand before trusting it.

### Q1 · Beginner: trace the violation, the sample, and the boundary

**Question.** Three releases: quality $0.95$ against a baseline of $0.90$ with one violation; quality $1.00$ against a baseline of $0.90$ with zero violations on a sample of $20$; quality $0.88$ against a baseline of $0.90$ with zero violations on a sample of $100$. What does the gate decide for each, and why?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The first release is `gate(500, 0.95, 0.90, 100, 1)`. The rollback check comes first, and the violation count is $1$, which is above zero — rollback. The quality does not matter, because the check that fires is the violation check, and it fires before quality is ever considered.

The second release is `gate(20, 1.00, 0.90, 100, 0)`. No violations, quality above the baseline, latency fine — but the sample is $20$ and the minimum is $100$. The third line returns hold. Perfect quality on twenty observations is not enough evidence, and the gate says so honestly instead of guessing.

The third release is `gate(100, 0.88, 0.90, 100, 0)`. The quality condition is `quality + 0.02 < baseline`, and $0.88 + 0.02 = 0.90$ is not less than $0.90$ — it is exactly equal. The tolerance is inclusive: a drop of exactly $0.02$ is allowed. The sample is $100$, which meets the minimum. Promote.

**Answer.** Rollback, hold, promote. The violation outranks the quality, the sample gates the promotion, and the tolerance boundary is inclusive.

**What this teaches.** Checks are ordered by what they protect, and boundaries are exact. A gate whose violation check came after the sample check would hold on a violating release, and holding is the wrong answer when the right answer is to stop. A gate whose tolerance were exclusive would roll back a release that is exactly at the agreed limit, and the team would learn to distrust the boundary.

</details>

### Q2 · Calculation: the rule of three and the detection sample

**Question.** A canary observes zero failures in $100$ requests. What is the 95% upper bound on the true failure rate, exactly and by the rule of three? How many observations are needed for a 95% chance of seeing at least one failure if the true rate is $0.001$? And what is the chance that a $1000$-observation canary misses a $0.001$ failure rate entirely?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The exact 95% upper bound after zero failures in $n$ observations is $1 - 0.05^{1/n}$. With $n = 100$, that is $1 - 0.05^{1/100} \approx 0.02951$. The rule of three approximates it as $3/n = 3/100 = 0.030$. The two agree to within a tenth of a percentage point: the true rate could be about three percent, and you would still see zero failures five percent of the time.

For detection, set the probability of seeing at least one failure to $0.95$: $1 - (1 - p)^{n} = 0.95$. With $p = 0.001$, solving gives $n \approx 2995$ observations. With only $n = 1000$, the probability of seeing zero failures is $(1 - 0.001)^{1000} \approx 0.368$ — more than one time in three, the canary misses it entirely.

**Answer.** Exact bound $0.02951$, rule of three $0.030$. Detection sample $2995$. Miss chance on a $1000$-observation canary about $0.368$.

**What this teaches.** Zero observed failures is weak evidence on a small sample, and the rule of three quantifies exactly how weak. Size the sample from the failure rate you must rule out, not from the traffic you happen to have. A canary that cannot see the failure it is meant to catch is not a safety measure; it is a ceremony.

</details>

### Q3 · Coding: implement and test the gate boundaries

**Question.** Add tests for the exact quality boundary, the exact latency boundary, the exact sample boundary, and the invalid-input rejection.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing a gate is to stand exactly on each boundary and one step past it, because the boundary is where the decision flips. Each test changes one number from a case that promotes, and the flip tells you which threshold caught it.

```python
# Exact quality boundary: 0.02 below baseline promotes, just past it rolls back.
assert gate(100, 0.88, 0.90, 100, 0) == 'promote'
assert gate(100, 0.8799, 0.90, 100, 0) == 'rollback'
# Exact latency boundary: 2000 promotes, 2001 rolls back.
assert gate(100, 0.95, 0.90, 2000, 0) == 'promote'
assert gate(100, 0.95, 0.90, 2001, 0) == 'rollback'
# Exact sample boundary: 100 promotes, 99 holds.
assert gate(100, 0.95, 0.90, 100, 0) == 'promote'
assert gate(99, 0.95, 0.90, 100, 0) == 'hold'
# Invalid inputs: rejected before any decision.
for bad in [(-1, .9, .9, 100, 0), (100, 1.2, .9, 100, 0),
            (100, .9, .9, -5, 0), (100, .9, .9, 100, -1),
            (100, float('nan'), .9, 100, 0)]:
    try:
        gate(*bad)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")
```

Trace the quality boundary: $0.88 + 0.02 = 0.90$ is not less than $0.90$, so the rollback condition is false and the sample of $100$ meets the minimum — promote. At $0.8799$, the sum is $0.8999$, which is less than $0.90$ — rollback. Trace the invalid inputs: a negative sample, a quality above one, a negative latency, a negative violation count, and a missing quality all raise `ValueError` before any decision, because the gate refuses to decide on broken measurements.

The `else` clause on each `try` turns "nothing happened" into a failure, which is exactly what a negative test must do.

**What this teaches.** Boundaries are where gates are decided, and the test that stands exactly on the boundary is the test that catches an off-by-one error, a flipped comparison, or a missing tolerance. A test suite that only checks the middle of each range proves the gate works where it is easy, and nothing about where it matters.

</details>

### Q4 · Intermediate: from a fixed gate to a staged rollout

**Question.** The teaching gate returns one of three words for one sample. Design a staged rollout around it, and say what changes and what stays the same.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Keep the decision rule exactly as it is: violations first, quality and latency next, sample size last, with the thresholds fixed in advance. What changes is what runs around it. Split traffic in stages — one percent, ten percent, fifty percent, all — with stable assignment by user, so that a user who saw the new system keeps seeing it and memory does not cross over between versions.

At each stage, collect the fixed sample the gate needs, check the gate once, and act on the word it returns: promote advances to the next stage, hold waits for more evidence at the same stage, rollback returns all traffic to the old version.

Add what the teaching code lacks. Plan the looks in advance — one check per stage, not one per hour — so that the false-alarm rate stays at the planned level. Require a minimum exposure time as well as a minimum sample, so that a burst of traffic in one minute does not count as a day of evidence.

Version the state schema, so that a rollback can read the data the new version wrote. And test the rollback before it is needed: a rollback that has never been rehearsed is a hope, not a plan.

The teaching code's three words — promote, hold, rollback — become stage transitions in the rollout. The decision rule does not change. The machinery around it does, from a function call to a system that splits traffic, collects evidence, and acts on the decision.

**Limits.** A staged rollout does not fix a violation detector that misses half the violations: every bound in the gate is optimistic by the detector's miss rate. It does not fix thresholds that were never justified: a rollout with a wish-list gate is a slow release with a dashboard. And it does not undo effects: a message sent at one percent is still sent, and a rollback at ten percent cannot unsee it. The rollout limits exposure; it does not eliminate harm.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that the gate actually prevents bad releases?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Build a staged rollout simulator with four scenarios: healthy, quality regression, safety failure, and latency spike. Use fixed-horizon and sequentially planned monitoring, and compare them on identical traffic. For each scenario and each monitoring plan, record exposure, false rollbacks, detection time, and the number of users affected before the rollback.

Check gate composition: does a safety failure roll back even when quality improves? Does missing data fail safe to hold rather than promoting on an absence? Does the rollback keep the state schema and caches compatible with the old version?

A good gate rolls back the safety failure quickly, holds the quality regression until the sample is large enough to be sure, and promotes the healthy scenario without false alarms. A gate checked on a fixed horizon does this with a known false-alarm rate; a gate checked on a planned sequential schedule does it with earlier detection and the same total false-alarm budget. Report the trade-off explicitly: earlier detection costs more looks, and more looks cost false alarms, unless the looks were planned.

For stochastic traffic, use paired replays with recorded seeds, so that the comparison measures the gate rather than the luck of a particular burst. Roll back on a predefined error-budget burn threshold, not an ad hoc mean.

**Limits.** A simulator establishes mechanism behavior, not live-release quality. A gate that is perfect on synthetic scenarios can still fail on real traffic with clustered failures, partial outages, and ambiguous errors. Production requires online evaluation against service-level objectives, a rehearsed rollback, and a human in the loop for the first promotion — none of which a frozen suite can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A gate is a promise made before the data arrives: thresholds, sample size, and decision fixed in advance, so that no one can move them after seeing a number they like. Violations outrank quality, quality and latency are checked against exact boundaries, and the sample size gates the promotion — because a small sample does not prove safety, it proves you have not looked hard enough.

Zero observed failures bounds the true rate at about three over the sample size, and a one-in-a-thousand failure needs nearly three thousand observations to be seen with confidence. Checking the gate more often does not make it stricter; it multiplies the false alarms, so the looks must be planned and the budget spent deliberately.

A hold is not a delay but the price of knowing, a rollback reduces exposure but cannot undo effects, and a promotion is a statement about the evidence, not about the model.

**Self-check.** Can you explain the inputs, the state, the outputs, and the decision order without naming a framework? Can you trace a one-violation release through the three lines and say exactly which condition rolls it back? Can you write a new assertion, add it to the tests, and show it failing on a gate that checks the sample size before the violations?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 35-release-gates --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into canary design, decision thresholds, and a layered research experiment. Lesson 36 turns from release decisions to model routing — the point where the runtime must choose which model serves each request.
