# UCB: explore what you are unsure about

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 52 and 71, especially the bandit problem (Lesson 52) and Q-learning (Lesson 71)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have computed a UCB index by hand and in code, and you will know exactly why an arm with a lower average can still be the right choice.

Second pass: Sections 5–9, which explain the failure modes, the logarithmic regret argument, the nonstationary trap, and the cost of counting. The mathematics in Sections 6 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the formulas will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a choice](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the choice](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why logarithmic regret?](#chapter-section-6)
- [7. From code to the exploration schedule](#chapter-section-7)
- [8. The mathematics of the bonus](#chapter-section-8)
- [9. The cost of counting](#chapter-section-9)
- [10. UCB, epsilon-greedy, and Thompson sampling](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a choice

An ad has only a few impressions. How can an exploration bonus put it ahead of an ad with a better observed mean?

![Three-panel example: Well-sampled arm — Mean 0.60 + bonus 0.05 — Index score: 0.65 / Less-sampled arm — Mean 0.50 + bonus 0.20 — Index score: 0.70, selected now / Get more observations — More pulls reduce the bonus — Selection is not proof of superiority](../../docs/diagrams/textbook/74-mobile-example.svg)
**Figure 74.1.** Selection is not proof of superiority.

Imagine you run a small website, and you have two headlines for the same article. Headline A has been shown 90 times and clicked 54 times. Headline B has been shown 10 times and clicked 5 times. Which headline do you show next?

The averages say A is better: $0.6$ against $0.5$. A greedy chooser shows A forever. But look again. A has been tried 90 times, so its average of $0.6$ is solid — the truth is probably close to $0.6$. B has been tried only 10 times, so its average of $0.5$ is a guess built on ten samples. The truth about B could easily be $0.7$, or $0.3$. Showing A forever means never finding out, and if B is actually better, you lose clicks on every future visit.

That tension — exploit what looks best, or explore what you are unsure about — is the exploration-exploitation dilemma, and it is the whole subject of this chapter. The upper confidence bound, UCB, resolves it with one idea: score each option by its average plus a bonus for uncertainty, and pick the highest score.

The bonus is large when an option has been tried rarely, and it shrinks as the evidence accumulates. An option with a lower average can win, if its uncertainty is large enough to make it plausibly the best.

> **Key idea.** Choose optimistically: act as if each option were as good as its evidence allows. The option with the highest plausible value wins — not the highest average, and not the least tried, but the highest sum of the two. If you remember one sentence from this chapter, remember that one.

The rest of this chapter is the engineering that makes that idea exact: how the bonus is computed, why it uses the logarithm of the total pulls, what happens with an untried option, and why the whole argument collapses when the world changes underneath you. No learning rate appears here — the counts are the memory, and the bonus is the exploration.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the index will look like a typo.

### bandit arm

A bandit arm is one option the agent can choose, such as one headline, one prompt, or one tool. Here "arm" is the option, and each pull of an arm returns one reward. The agent's problem is to choose arms over time to earn as much total reward as possible, without knowing any arm's true mean in advance.

### empirical mean

The empirical mean $\bar{r}_i$ of arm $i$ is the average of the rewards observed from that arm so far: $\bar{r}_i = (1 / n_i) \sum r$, where $\bar{r}_i$ is the empirical mean, $n_i$ is the number of times arm $i$ has been pulled, and the sum is over its observed rewards. It is the best point estimate of the arm's true mean, and it is also the greediest possible score — the score UCB improves on.

### UCB index

The UCB index of arm $i$ is $\bar{r}_i + \sqrt{2 \ln t / n_i}$, where $\bar{r}_i$ is the empirical mean, $t$ is the total number of pulls across all arms, $n_i$ is the number of pulls of arm $i$, and $\ln$ is the natural logarithm. The first term exploits what is known; the second term, the exploration bonus, rewards uncertainty. UCB1 picks the arm with the largest index.

### regret

The regret of a run is the difference between the total reward the best arm would have earned and the total reward the agent actually earned. Here "best arm" means the arm with the highest true mean, and the difference is measured over the whole run. Regret is the price of not knowing: zero regret means the agent behaved as if it had known the best arm from the start.

### optimism in the face of uncertainty

Optimism in the face of uncertainty is the principle behind UCB: act as if each arm's true mean were at the top of its plausible range. Here "plausible range" is the confidence interval around the empirical mean, and the top of the range is the UCB index. The principle turns uncertainty into a reason to try something, rather than a reason to avoid it.

Notice what is missing from these definitions. There is no state, no discount factor, no value function. That is deliberate. A bandit is a stateless decision problem: every pull is the same situation, and only the counts change. Lesson 71 needed states because values depend on where the agent is; this chapter removes the state entirely and studies the exploration choice in isolation. The ideas return to stateful problems later — exploration in a gridworld is the same dilemma with more moving parts.

One more distinction, because it prevents a common confusion later: the UCB index is **not a probability**. It can exceed $1$, even when all rewards are between $0$ and $1$. In Section 3, an arm with a mean of $0.5$ and one pull has an index above $2$ when $t = 100$.

That number is not a claim about the arm's true mean — it is a score that adds a mean and a bonus, and the bonus has no upper bound when the counts are small. Treating the index as a probability is the single most common misreading of this chapter.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us compute UCB indices by hand for the two headlines from Section 1, then for the lab's test cases, so every number can be checked against the code.

![Two slot machines: busy A with a small bonus balloon and dusty B with a huge bonus balloon](../../docs/diagrams/textbook/74-two-machines.svg)
**Figure 74.2.** A has the higher mean (0.6 from 90 pulls) but a small bonus (0.32); B has the lower mean (0.5 from 10 pulls) but a huge bonus (0.96). UCB picks B.

**Case 1 — the two headlines.** Arm A has mean $0.6$ from $n_A = 90$ pulls; arm B has mean $0.5$ from $n_B = 10$ pulls; the total is $t = 100$. Here $\bar{r}$ is the empirical mean, $n$ is the pull count, and $t$ is the total pulls. The bonus for A is $\sqrt{2 \ln 100 / 90} = \sqrt{9.210 / 90} \approx 0.320$, so its index is $0.6 + 0.320 = 0.920$.

The bonus for B is $\sqrt{2 \ln 100 / 10} = \sqrt{9.210 / 10} \approx 0.960$, so its index is $0.5 + 0.960 = 1.460$. UCB picks B, the arm with the lower average, because B's uncertainty bonus of $0.960$ is three times A's $0.320$. The greedy choice would pick A and never learn whether B is better. UCB pays one pull to find out.

**Case 2 — a bigger gap.** Keep $t = 100$, $n_A = 90$, $n_B = 10$, but raise A's mean to $0.8$ and B's to $0.6$. The bonuses are unchanged — $0.320$ and $0.960$ — because the bonus depends only on the counts, never on the rewards. The indices are $0.8 + 0.320 = 1.120$ for A and $0.6 + 0.960 = 1.560$ for B. UCB still picks B, even though A now leads by $0.2$ in average.

The bonus for ten pulls is simply larger than a $0.2$ lead. That is the point of the bonus: it is a fixed price for ignorance, and it does not care how good the known arm looks.

**Case 3 — how the bonus shrinks.** Fix $t = 100$ and watch the bonus $\sqrt{2 \ln 100 / n}$ as $n$ grows: at $n = 1$ it is $3.035$; at $n = 2$ it is $2.146$; at $n = 5$ it is $1.357$; at $n = 10$ it is $0.960$; at $n = 20$ it is $0.679$; at $n = 50$ it is $0.429$; at $n = 90$ it is $0.320$.

Here $n$ is the arm's pull count and $t = 100$ is the total pulls. The bonus falls like $1 / \sqrt{n}$: the first few pulls cut it fast, and later pulls cut it slowly. Going from 1 pull to 10 pulls cuts the bonus by more than two thirds; going from 50 to 90 pulls cuts it by only a quarter.

That shape is why UCB explores broadly at first and then settles down — the bonus pays for the first samples generously and for later samples stingily.

| Arm | Mean $\bar{r}$ | Pulls $n$ | Bonus $\sqrt{2 \ln 100 / n}$ | Index |
|---|---|---|---|---|
| A (Case 1) | 0.6 | 90 | 0.320 | 0.920 |
| B (Case 1) | 0.5 | 10 | 0.960 | 1.460 |
| A (Case 2) | 0.8 | 90 | 0.320 | 1.120 |
| B (Case 2) | 0.6 | 10 | 0.960 | 1.560 |

**Case 4 — the lab's test cases.** The tests in [test_lab.py](test_lab.py) check three choices, and all three were verified against the code. First, `choose([[1], []])` returns $1$: the second arm has never been pulled, so it is tried first — an untried arm always wins, whatever its neighbor earned. Second, `choose([[0.5] * 20, [0.5]])` returns $1$: both arms average $0.5$, the total is $t = 21$, and the second arm's bonus $\sqrt{2 \ln 21 / 1} \approx 2.468$ dwarfs the first arm's $\sqrt{2 \ln 21 / 20} \approx 0.552$, so the less-tried arm wins on uncertainty alone.

Third, `choose([[1], [1]])` returns $0$: the indices are equal, and the tie goes to the lowest index — the code's `-i` in the key makes the first arm win ties. A tie is not a coin flip here; it is a deterministic rule, and Section 4 explains it.

**Case 5 — UCB returns to a loser.** Feed the code a fixed history: arm 1 always pays $1$, arm 0 always pays $0$. The first ten picks are $0, 1, 1, 1, 1, 1, 0, 1, 1, 1$. Arm 0 is picked first because it is untried, then arm 1 wins five times in a row — and then, on the seventh pick, arm 0 wins again.

At that moment the total is $t = 6$, arm 0 has mean $0$ from $1$ pull, and arm 1 has mean $1$ from $5$ pulls. Arm 0's index is $0 + \sqrt{2 \ln 6 / 1} \approx 1.893$; arm 1's index is $1 + \sqrt{2 \ln 6 / 5} \approx 1.847$.

The loser wins by $0.046$, because its bonus grew while it sat untried and the total $t$ kept growing. UCB never permanently abandons an arm. It returns to losers on a schedule set by the logarithm, and that schedule is the whole regret argument in Section 6.

Three things in these cases deserve attention.

First, **the bonus depends only on counts, never on rewards**. Cases 1 and 2 share the same bonuses because they share the same counts. That is a feature: the bonus measures ignorance, and ignorance is a function of how many samples you have, not of what they said. An arm that paid $0$ ten times gets the same bonus as an arm that paid $1$ ten times.

Second, **the index can exceed the largest possible reward**. In Case 3, an arm pulled once at $t = 100$ has a bonus of $3.035$, so even a mean of $0$ gives an index of $3.035$ — three times the largest reward of $1$. The index is a score, not an estimate. It says "this arm could plausibly be good", not "this arm is good".

Third, **exploration never stops**. Case 5 shows UCB returning to an arm that has only ever paid $0$. That looks wasteful, and on that one pull it is wasteful — but it is the price of the guarantee in Section 6. An algorithm that stops exploring can be wrong forever about an arm it abandoned early. UCB pays a small, shrinking price to make sure that never happens.

<a name="chapter-section-4"></a>

## 4. Building the choice

Here is the complete teaching implementation. It is short, and you should read every line of it, because there is nothing else hiding behind it — no state, no learning rate, no hidden memory beyond the history you pass in.

```python
def choose(history):
    import math
    if not history or any(not math.isfinite(r) or not 0<=r<=1 for arm in history for r in arm):
        raise ValueError("invalid rewards")
    for i,arm in enumerate(history):
        if not arm:return i
    t=sum(map(len,history))
    return max(range(len(history)),key=lambda i:(sum(history[i])/len(history[i])+math.sqrt(2*math.log(t)/len(history[i])),-i))
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause checks the history before any arithmetic: it must be non-empty, and every reward in it must be finite and between $0$ and $1$ inclusive. Here a reward is one observed payoff, and the interval $[0, 1]$ is the bounded-reward assumption the whole theory rests on. A reward of $2$ is not a large reward here — it is an invalid input, because the bonus formula was derived for rewards in $[0, 1]$ and its guarantees do not survive outside that range. The test in [test_lab.py](test_lab.py) checks exactly this: `choose([[2]])` must raise `ValueError`. Anything failing raises `ValueError("invalid rewards")`.

The untried-arm loop comes next, and its position matters: `for i,arm in enumerate(history): if not arm:return i`. The first arm with an empty reward list is returned immediately, before any index is computed. Here $i$ is the arm's position and `arm` is its list of observed rewards. An untried arm has no mean and no bonus — its index would be a division by zero — so the code handles it as a special case instead of letting the arithmetic fail.

Returning the first untried arm also fixes the order: with two untried arms, the lower-numbered one is tried first. Initialization is not a detail here; it is the rule that every arm gets tried once before any comparison happens.

`t=sum(map(len,history))` counts the total number of pulls across all arms. Here $t$ is the total pulls, and it is the $t$ inside the logarithm of the bonus. Note what $t$ is not: it is not the number of arms, and it is not the time since the run started. It is the count of observations, and it grows by exactly one on every pull.

That growth is what makes the bonus for untried arms grow over time — in Case 5, arm 0's bonus grew because $t$ grew from $1$ to $6$ while arm 0 sat idle.

The return line is the whole algorithm in one expression: `max(range(len(history)),key=lambda i:(..., -i))`. For each arm $i$, the key is a pair: the UCB index $\bar{r}_i + \sqrt{2 \ln t / n_i}$, and $-i$ as a tie-breaker. Here $\bar{r}_i$ is the empirical mean, computed as `sum(history[i])/len(history[i])`, $t$ is the total pulls, $n_i$ is arm $i$'s pull count, and $\ln$ is the natural logarithm.

Python's `max` takes the largest key, and comparing pairs compares the first element first: the arm with the largest index wins, and if two indices are equal, the pair with the larger $-i$ — the smaller $i$ — wins. That is why `choose([[1], [1]])` returns $0$ and not $1$. The tie rule is deterministic, which matters for testing: the same history always gives the same choice.

### Trying it with the worked cases

Run the cases from Section 3 through the function and check that the answers match your hand computation:

```python
assert choose([[1], []]) == 1
assert choose([[0.5] * 20, [0.5]]) == 1
assert choose([[1], [1]]) == 0
assert choose([[0.6] * 90, [0.5] * 10]) == 1
```

These assertions are the contract, written as checks. The fourth one is the two-headline case from Section 3, written with exact reward lists: ninety $0.6$ rewards and ten $0.5$ rewards, choosing arm $1$. If your implementation in [exercise.py](exercise.py) passes them, it agrees with the hand computation. Run them with `python scripts/check.py 74-ucb --exercise`.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A choice rule that only works when the rewards are clean is a demo. The interesting part of the design is the failure modes, because a chooser meets far more confusing histories in production than clean ones. There are five failure modes in this chapter, and one silent danger outside the code.

**Rewards outside $[0, 1]$.** A reward of $2$ raises `ValueError`, and it should. The bonus $\sqrt{2 \ln t / n_i}$ was derived from a concentration inequality for bounded rewards — Hoeffding's inequality, in Section 6 — and the constant $2$ in the formula is tuned to the range $[0, 1]$.

Feed in rewards of $0$ and $100$ and the bonus is far too small relative to the spread, so the algorithm underexplores and can lock onto a mediocre arm forever. If your rewards live on another scale, rescale them into $[0, 1]$ before calling `choose`, and document the rescaling. Do not just widen the guard.

**An empty history.** Calling `choose([])` raises `ValueError`, because there is no arm to choose. That sounds trivial, but it is the check that catches the caller who forgot to pass the arms at all. A chooser that silently returned $0$ for an empty history would send the agent to an arm that does not exist. Fail loudly at the boundary, not silently in the middle of a run.

**A single arm.** With one arm, `choose([[1]])` returns $0$ — the only choice there is. The bonus is $\sqrt{2 \ln 1 / 1} = 0$, because $t = 1$ and $\ln 1 = 0$, so the index is exactly the mean, $1$. There is nothing to explore and nothing to compare, and the formula knows it: with one pull total, the logarithm says there is no uncertainty left to price.

A single-arm bandit is a degenerate case, but the code handles it without a special case, which is a sign the formula is doing the right thing at the boundary.

**Ties resolved by index, not by chance.** Two arms with equal indices always resolve to the lower-numbered arm, because of the `-i` in the key. That determinism is good for testing, but it has a consequence: if two arms are genuinely tied for many rounds, the lower-numbered one is favored systematically.

In the lab's test the tie is exact — both arms have one reward of $1$ — and the answer is $0$. In a real run, exact ties are rare, because the means are averages of different samples. But if your arms are deterministic, with no noise at all, ties can persist, and the tie rule becomes a permanent bias toward low-numbered arms. Know which rule your code uses before you trust its choices.

**Nonstationary rewards.** This is the failure the code cannot detect at all. UCB's bonus shrinks as $n_i$ grows, so an arm that was bad a thousand pulls ago carries a tiny bonus today — even if the world changed yesterday and that arm is now the best. The deep dive's experiment swaps the best arm mid-run, and plain UCB keeps playing the old best arm long after the swap, because its bonus has decayed to almost nothing.

The fix is a sliding window or a discount on old observations, which Section 9 describes. But the fix is a different algorithm: the code in this chapter assumes the world stands still, and it says so nowhere in its interface. That silence is the danger.

> **Common mistake.** Treating the UCB index as an estimate of the arm's true mean and reporting it as one. The index is a mean plus a bonus, and the bonus can be larger than the mean — in Case 3, an arm with mean $0$ has an index of $3.035$. Reporting $3.035$ as "the expected reward" would be false by a factor of three, and it would mislead anyone who acts on the number. Report the mean and the bonus separately, and say which one you are quoting.

**The silent danger: the rewards are not independent.** Nothing in this chapter's code checks whether the rewards from one arm are independent draws from a fixed distribution. If the rewards are correlated — a headline that performs well on weekends and badly on weekdays, or a tool whose latency depends on the time of day — then the empirical mean is a misleading summary and the bonus is miscalibrated.

The theory in Section 6 assumes independent, identically distributed rewards. Real traffic violates that assumption routinely, and the violation shows up as confident wrong choices, not as errors. Check the assumption before you trust the index.

<a name="chapter-section-6"></a>

## 6. The hard question: why logarithmic regret?

So far we have used the bonus formula. Now let us derive where it comes from, because the derivation is where the logarithm stops looking like a magic constant.

![A UCB staircase flattening into a logarithmic curve beside a greedy staircase climbing a straight steep line](../../docs/diagrams/textbook/74-regret-stairs.svg)
**Figure 74.3.** UCB regret climbs steeply at first, then flattens into a logarithmic curve; greedy regret keeps climbing a straight steep line. The flag marks where they separate.

Start with Hoeffding's inequality, the concentration bound for bounded rewards. If an arm's true mean is $\mu_i$ and its empirical mean after $n_i$ pulls is $\bar{r}_i$, then the probability that the empirical mean overestimates the truth by more than $\epsilon$ is at most $\exp(-2 n_i \epsilon^2)$: $P(\bar{r}_i - \mu_i \geq \epsilon) \leq \exp(-2 n_i \epsilon^2)$.

Here $\mu_i$ is the true mean, $\bar{r}_i$ is the empirical mean, $n_i$ is the pull count, $\epsilon$ (epsilon) is the size of the overestimate, $P$ is the probability, and $\exp$ is the exponential function. The bound says large overestimates are exponentially unlikely — but "unlikely" depends on how many chances there have been for one to happen.

Set the right-hand side to a small failure probability that shrinks over time, $1 / t^4$, where $t$ is the total number of pulls. Solving $\exp(-2 n_i \epsilon^2) = 1 / t^4$ for $\epsilon$ gives $\epsilon = \sqrt{2 \ln t / n_i}$ — exactly the UCB bonus. Here $\epsilon$ is the bonus, $t$ is the total pulls, $n_i$ is the arm's pull count, and $\ln$ is the natural logarithm.

The logarithm comes from the $t^4$: we demand a failure probability that falls as the fourth power of time, so that even after summing the failure chance over all rounds, the total stays small. The $2$ comes from Hoeffding's constant for the $[0, 1]$ range. Nothing in the formula is arbitrary; the logarithm is the price of wanting the guarantee to hold at every round simultaneously, not just at one round.

That bonus is what makes the regret logarithmic. The classical result is that UCB1's expected regret after $T$ pulls is $O(\log T)$, where $T$ is the total number of pulls and $O(\log T)$ means the regret grows at most proportionally to the logarithm of $T$. Compare that with the alternatives.

A greedy algorithm that locks onto the wrong arm suffers linear regret, $O(T)$: it loses a fixed amount on every pull, forever. A random chooser also suffers linear regret. An algorithm that explores a fixed fraction $\epsilon$ of the time — $\epsilon$-greedy with constant $\epsilon$ — also suffers linear regret, because it keeps paying the exploration tax on a fixed fraction of pulls.

UCB's bonus shrinks, so its exploration tax shrinks, and the total regret grows only like the logarithm. The logarithm is slow: $\ln 100 \approx 4.6$ and $\ln 10000 \approx 9.2$, so multiplying the horizon by a hundred only doubles the regret bound.

Now the conditions, because they are the whole guarantee. The logarithmic regret result needs rewards that are independent, identically distributed, and bounded in $[0, 1]$, with fixed true means and fixed gaps between the arms. Here a "gap" is the difference between the best arm's mean and another arm's mean.

The proof counts how many times a suboptimal arm can be pulled before its bonus falls below the gap — and that count is logarithmic in $T$ precisely because the bonus contains $\ln t$. Change any condition and the result can fail: nonstationary means break the fixed-gap assumption, correlated rewards break Hoeffding's inequality, and unbounded rewards break the constant $2$.

The logarithm is a theorem about a stationary world. Section 9 says what to do when the world moves.

> **Key idea.** The bonus is a confidence radius, and the logarithm is the cost of confidence over time. UCB explores exactly enough to keep its confidence honest, and that "exactly enough" adds up to logarithmic regret. If you remember one piece of mathematics from this chapter, remember that one.

<a name="chapter-section-7"></a>

## 7. From code to the exploration schedule

Up to now we have talked about UCB as a formula. It is useful to step back and describe it as a schedule — a plan for when each arm gets tried — because the schedule makes the design's promises explicit.

The schedule has two phases that blend into each other. In the beginning, every arm is untried, so the code tries each once in order: arm $0$, then arm $1$, then arm $2$. That is the initialization phase, and it costs exactly one pull per arm. After that, the index rule takes over.

An arm is pulled again when its index rises above the others — which happens when its mean is high, or when its bonus has grown large enough. The bonus grows in two ways: the arm's own count $n_i$ stays fixed while the total $t$ grows, so $\sqrt{2 \ln t / n_i}$ creeps upward; and the leading arm's bonus shrinks as it is pulled more.

Case 5 showed the mechanism: the losing arm sat still while $t$ grew from $1$ to $6$, and its index climbed from below the winner's to $1.893$, above the winner's $1.847$.

Compare that schedule with $\epsilon$-greedy, the usual alternative. Epsilon-greedy explores by coin flip: with probability $\epsilon$ it picks a random arm, and with probability $1 - \epsilon$ it picks the best average. Its exploration is blind — it spends the same effort on an arm that has been tried a thousand times as on one tried twice, and it keeps spending it forever at the same rate.

UCB's exploration is targeted: it spends effort where the uncertainty is, and the effort shrinks as the uncertainty shrinks. That targeting is why UCB's regret is logarithmic while constant- $\epsilon$ greedy's regret is linear. The difference is not the amount of exploration; it is where the exploration goes.

The schedule also explains the tie rule from Section 4. When two arms have exactly equal indices, the code picks the lower-numbered one. In a schedule, that means the lower-numbered arm is the default: it is tried first at initialization, and it wins every exact tie afterwards. For most runs the tie rule is invisible, because exact ties need identical means and identical counts.

But in a deterministic setting with no noise, ties can persist for the whole run, and the schedule quietly becomes "always prefer the lower-numbered arm". A randomized tie-break would fix that bias at the cost of determinism. The teaching code chooses determinism, and the choice is worth knowing about.

<a name="chapter-section-8"></a>

## 8. The mathematics of the bonus

Everything so far has been about the index. Now step back and derive the bonus from scratch, because the derivation shows where each piece comes from — and where the guarantees stop.

Start from the question the bonus answers: how far above its empirical mean could an arm's true mean plausibly be? Hoeffding's inequality gives the answer in probability form. For rewards in $[0, 1]$, after $n$ pulls, $P(\mu - \bar{r} \geq \epsilon) \leq \exp(-2 n \epsilon^2)$, where $\mu$ is the true mean, $\bar{r}$ is the empirical mean, $n$ is the pull count, $\epsilon$ is the gap, $P$ is the probability, and $\exp$ is the exponential function.

In words: the chance that the truth exceeds the estimate by more than $\epsilon$ falls exponentially in $n \epsilon^2$. More samples, or a larger gap, make the event much less likely.

Invert the inequality: choose a failure probability $\delta$ and ask what $\epsilon$ makes the right-hand side equal $\delta$. Setting $\exp(-2 n \epsilon^2) = \delta$ and solving gives $\epsilon = \sqrt{\ln(1 / \delta) / (2 n)}$, where $\epsilon$ is the radius, $\delta$ (delta) is the allowed failure probability, $n$ is the pull count, and $\ln$ is the natural logarithm.

UCB chooses $\delta = 1 / t^4$, a failure probability that shrinks fast as the total pulls $t$ grow. Substituting gives $\epsilon = \sqrt{\ln(t^4) / (2 n)} = \sqrt{4 \ln t / (2 n)} = \sqrt{2 \ln t / n}$ — the bonus in the code. The $4$ in the exponent becomes the $2$ in the formula: that is the whole derivation, and it is three lines long.

Check the numbers. At $t = 100$ and $n = 10$, the bonus is $\sqrt{2 \ln 100 / 10} = \sqrt{0.921} \approx 0.960$, matching Section 3. The failure probability at that point is $\delta = 1 / 100^4 = 10^{-8}$: the interval $\bar{r} \pm 0.960$ is a confidence interval with failure probability one in a hundred million.

That sounds absurdly confident — and it is, deliberately. The algorithm needs the interval to hold at every round, for every arm, so it pays for that simultaneity with a very wide interval. The width is the price of the guarantee, and it is why the bonus looks so large for small $n$.

Now the honest limit. Hoeffding's inequality needs independent rewards, and the inversion above treats $t$ as fixed when it is actually growing — the textbook derivation handles that growth with a union bound over all rounds, which is where the $t^4$ really comes from. The constant $2$ is not the only possible choice: UCB with a smaller constant explores less and can fail the guarantee, while a larger constant explores more and pays more regret.

The value $2$ is the standard UCB1 choice, and this chapter's code uses it exactly. Anyone who tells you the bonus is "just a heuristic" is half right: the shape is forced by the inequality, but the constant is a choice, and different choices trade exploration against regret differently.

![A funnel narrowing around a wobbly empirical mean line, from one sample at the wide mouth to a hundred at the narrow neck](../../docs/diagrams/textbook/74-funnel.svg)
**Figure 74.4.** The wobbly red line is the empirical mean; the funnel narrows as samples pile up at the bottom, from 1 sample at the wide mouth to 100 at the narrow neck. The interval shrinks like 1/√n.

<a name="chapter-section-9"></a>

## 9. The cost of counting

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what choosing costs, and what happens when the world stops standing still.

**Cost per choice.** One call to `choose` scans the history once to validate it, once to find untried arms, and once to compute the indices. If there are $K$ arms and $t$ total pulls, one choice costs $O(t + K)$ operations, where $K$ is the number of arms and $t$ is the total pulls — dominated by the $O(t)$ scan over all recorded rewards.

Memory is $O(t)$: the whole history is stored. That cost grows with every pull, which is fine for a teaching implementation and wasteful at scale. A production implementation stores two numbers per arm — the count $n_i$ and the running sum of rewards — and chooses in $O(K)$ time with $O(K)$ memory.

The teaching code keeps the full history because it makes the lab transparent: every reward is visible, and every index can be recomputed by hand. Transparency is the reason; the cost is the price.

**When the world moves.** The logarithmic regret result assumes fixed true means. When the best arm changes mid-run — a headline that goes stale, a prompt that stops working after a model update — plain UCB is slow to adapt, because the old best arm's count $n_i$ is large and its bonus is small.

Two standard responses exist, and both are honest trade-offs rather than free wins. A sliding window keeps only the most recent $W$ pulls per arm, so old evidence expires — but the window size $W$ is a new parameter to tune, and a small window means noisy means. Discounted UCB weights old rewards by $\gamma^{age}$, where $\gamma$ is a discount factor below $1$ and $age$ is how many pulls ago the reward arrived, so old evidence fades gradually — but the effective sample size shrinks, and the bonus formula needs adjusting to match.

Neither fix restores the logarithmic guarantee in general; both trade the guarantee for adaptation. Say which world you are in before you pick a variant.

**When UCB is not the answer.** UCB is the right tool for a stationary bandit with a small number of arms and bounded rewards. It is the wrong tool when the arms number in the millions — the $O(K)$ choice per round and the one-pull-per-arm initialization become impractical — and when the reward depends on context, such as the user, the time of day, or the conversation so far.

Contextual bandits handle the last case by learning a model of reward given context, and Thompson sampling handles the large-arm case by sampling from a posterior instead of computing a maximum. The index in this chapter is the baseline everything else is measured against, not the final word.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a mechanism that looks like a guarantee — the bonus, the logarithmic regret — turns out to have conditions, and the conditions are where the engineering lives. That is what agent engineering is: the index gives you a rule, and the conditions tell you whether the rule applies.

<a name="chapter-section-10"></a>

## 10. UCB, epsilon-greedy, and Thompson sampling

Three methods sit on the same spectrum, and choosing between them is easier once you have seen the UCB index working. They differ in one thing: how they decide to explore.

**UCB** explores deterministically, by adding a bonus to each arm's mean: the index is $\bar{r}_i + \sqrt{2 \ln t / n_i}$, where $\bar{r}_i$ is the empirical mean, $t$ is the total pulls, and $n_i$ is arm $i$'s pull count. It needs no randomness and no tuning beyond the constant $2$, and its regret is logarithmic under stationary assumptions.

Its weakness is the one this chapter measured: it adapts slowly when the world changes, and it needs one pull per arm before it can compare anything. Use it when the world is stationary, the arms are few, and you want a guarantee you can state.

**Epsilon-greedy** explores by coin flip: with probability $\epsilon$ it picks a random arm, and with probability $1 - \epsilon$ it picks the best average. Here $\epsilon$ (epsilon) is the exploration probability. It is simpler than UCB — one parameter, no logarithms — and it works well enough in practice that many systems use it.

Its weakness is the one Section 7 measured: its exploration is blind, spending the same effort everywhere forever, so its regret is linear with a constant $\epsilon$. Decaying $\epsilon$ over time fixes the linear regret, but the decay schedule is a new parameter to tune, and a bad schedule explores too little too early. UCB is the method you implement first. Epsilon-greedy is the method you compare it against.

**Thompson sampling** explores by sampling: it keeps a posterior distribution over each arm's true mean, samples one plausible mean per arm, and picks the arm with the largest sample. It is Bayesian where UCB is frequentist, and it adapts naturally to priors — if you know one headline is probably good, the prior says so.

Its weakness is that it needs a prior and a posterior update rule, which for non-Bernoulli rewards means more machinery than a mean and a count. In practice it often beats UCB on regret while being harder to explain in a design review. Use it when you have prior knowledge worth encoding, or when the arms number too many for UCB's per-arm initialization.

These three compose in history, not in code: epsilon-greedy is the simple baseline, UCB is the principled deterministic fix, and Thompson sampling is the Bayesian alternative. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Explore where the uncertainty is, not everywhere equally. UCB does it with a bonus, epsilon-greedy does it with a coin, Thompson sampling does it with a posterior — but the question is always the same: which arm's ignorance is worth paying to remove?

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real traffic.

> **Misunderstanding 1 — "The index is the arm's expected reward."** No. The index is a mean plus a bonus, and the bonus can exceed the mean several times over — an arm with mean $0$ and one pull has an index of $3.035$ at $t = 100$. Report the mean and the bonus separately. The index is a decision score, not an estimate.

> **Misunderstanding 2 — "UCB picks the best arm."** No. UCB picks the arm with the highest plausible value, which is often not the best arm — that is the point. In Section 3, UCB picks arm B with mean $0.5$ over arm A with mean $0.6$, because B might be better and A is already well understood. Picking the best-known arm is the greedy policy, not UCB.

> **Misunderstanding 3 — "Exploration stops once the best arm is found."** No. Exploration never stops under UCB: the bonus for an untried arm grows with $\ln t$, so every arm is revisited on a logarithmic schedule. Case 5 showed UCB returning to an arm that had only ever paid $0$. An algorithm that stops exploring can be wrong forever about the arm it abandoned.

> **Misunderstanding 4 — "Logarithmic regret means small regret."** No. Logarithmic regret is a growth rate, not a size. It says the regret grows slowly with the horizon; it does not say the regret is small at any particular horizon, and the constant factors hidden in the $O(\log T)$ notation can be large when the gaps between arms are small. A small gap means the arms are hard to tell apart, and UCB pays many pulls to tell them apart. Quote the gaps alongside the rate.

> **Misunderstanding 5 — "UCB works for any rewards."** No. The bonus was derived for independent, identically distributed rewards in $[0, 1]$ with fixed means. Nonstationary means, correlated rewards, and unbounded rewards each break a different piece of the derivation. The code enforces only the $[0, 1]$ bound; the independence and stationarity are the caller's responsibility, and nothing in the interface says so.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing an index by hand before trusting code.

### Q1 · Beginner: compute two indices

**Question.** At $t = 100$, arm A has mean $0.6$ from $90$ pulls and arm B has mean $0.5$ from $10$ pulls. Compute both UCB indices and say which arm UCB picks. Here $t$ is the total pulls, the mean is the empirical average, and the index is $\bar{r}_i + \sqrt{2 \ln t / n_i}$.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The bonus for A is $\sqrt{2 \ln 100 / 90} \approx 0.320$, so its index is $0.6 + 0.320 = 0.920$. The bonus for B is $\sqrt{2 \ln 100 / 10} \approx 0.960$, so its index is $0.5 + 0.960 = 1.460$. UCB picks B, the arm with the lower mean, because its bonus is three times A's.

**Answer.** A: $0.920$. B: $1.460$. UCB picks B.

**What this teaches.** The index is a mean plus a bonus, and the bonus can overturn a lead in the mean. If you picked A, you computed the greedy choice, not the UCB choice — and the difference between the two is the whole chapter.

</details>

### Q2 · Calculation: how the bonus shrinks

**Question.** At $t = 100$, what is the exploration bonus for an arm pulled $1$, $10$, and $90$ times? How many times must the $1$-pull arm be pulled before its bonus falls below $1$? Here $t$ is the total pulls and the bonus is $\sqrt{2 \ln t / n}$.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The bonuses are $\sqrt{2 \ln 100 / 1} \approx 3.035$, $\sqrt{2 \ln 100 / 10} \approx 0.960$, and $\sqrt{2 \ln 100 / 90} \approx 0.320$. For the bonus to fall below $1$, solve $\sqrt{2 \ln 100 / n} < 1$, which gives $n > 2 \ln 100 \approx 9.21$, so $n \geq 10$ pulls.

Note the subtlety: this holds $t$ fixed at $100$ while $n$ grows, which is a teaching calculation — in a real run $t$ grows with every pull, so the bonus falls more slowly than this calculation suggests.

**Answer.** Bonuses: $3.035$, $0.960$, $0.320$. The bonus falls below $1$ at $10$ pulls (with $t$ held fixed).

**What this teaches.** The bonus falls like $1 / \sqrt{n}$: fast at first, slow later. The first ten pulls buy most of the uncertainty reduction, which is why UCB explores broadly early and settles down later — and why holding $t$ fixed is a simplification you must flag when you quote the numbers.

</details>

### Q3 · Coding: implement and test the choice

**Question.** Implement `choose(history)` and add tests for an untried arm, a tie, and an invalid reward.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): validate the rewards, return the first untried arm, then pick the largest index with the lowest arm number winning ties. The tests in [test_lab.py](test_lab.py) check the untried arm, the less-tried arm, the tie, and the invalid reward. Add a test for a reward above $1$ of your own: `choose([[1.5]])` must raise `ValueError`, because the bonus was derived for rewards in $[0, 1]$ and the code's guard enforces that range.

```python
def test_reward_above_one(self):
    with self.assertRaises(ValueError):
        choose([[1.5]])
```

**What this teaches.** The guard clause is part of the contract, not decoration. A test that only checks correct choices cannot catch an implementation that silently accepts rewards of $100$ — an implementation that runs, returns an arm, and explores far too little because its bonus is miscalibrated for the scale.

</details>

### Q4 · Intermediate: UCB returns to a loser

**Question.** Arm 1 always pays $1$ and arm 0 always pays $0$. After the picks $0, 1, 1, 1, 1, 1$, which arm does UCB pick next, and what are the two indices? Here the history is `[[0], [1, 1, 1, 1, 1]]` and the total is $t = 6$.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Arm 0's index is $0 + \sqrt{2 \ln 6 / 1} \approx 1.893$. Arm 1's index is $1 + \sqrt{2 \ln 6 / 5} \approx 1.847$. UCB picks arm 0, the arm that has only ever paid $0$, because its bonus of $1.893$ beats arm 1's bonus of $0.847$ by more than the $1$ gap in the means.

Verify against the code: feeding the history `[[0], [1, 1, 1, 1, 1]]` to `choose` returns $0$, and the full ten-pick run from Section 3 is $0, 1, 1, 1, 1, 1, 0, 1, 1, 1$.

**Answer.** UCB picks arm 0. Indices: $1.893$ versus $1.847$.

**What this teaches.** UCB never permanently abandons an arm. The bonus grows with $\ln t$ while an arm sits idle, so every arm is revisited on a schedule — and that schedule, not any single choice, is what the logarithmic regret result is about.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that UCB actually beats epsilon-greedy, rather than merely choosing differently?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Fix seeded Bernoulli arms with known means — for example, three arms with means $0.7$, $0.5$, and $0.3$ — and run UCB, epsilon-greedy with $\epsilon = 0.1$, and random choice for the same number of pulls and the same seeds. Report the cumulative pseudo-regret against the oracle mean, the pull counts per arm, and the interval of regret across seeds.

Then swap the best arm mid-run — change the means so the $0.3$ arm becomes $0.8$ — and repeat, comparing plain UCB with a sliding-window variant. If plain UCB's regret grows linearly after the swap while the windowed variant's flattens, say so; if the windowed variant's regret is worse before the swap, say that too. Do not extrapolate the stationary logarithmic result to the drifting run.

**Limits.** Seeded Bernoulli arms establish mechanism behavior, not production performance. They have fixed means, independent rewards, and no context. Real traffic has drifting means, correlated rewards, and context that changes which arm is best. State these limits in the report, alongside the results, and do not present simulator numbers as evidence about a live website. This is a reference experiment design, not a claim that it was run.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

UCB scores each arm by its empirical mean plus an exploration bonus $\sqrt{2 \ln t / n_i}$, and picks the largest score — optimistically acting as if each arm were as good as its evidence allows. An arm with a lower mean can win, as arm B's index of $1.460$ beats arm A's $0.920$ at $t = 100$, and an untried arm always wins, because its bonus would be a division by zero and the code tries it first instead.

The bonus falls like $1 / \sqrt{n}$, so exploration is generous early and stingy later, and it never stops: UCB returns to an arm that only ever paid $0$ once its bonus grows past the winner's. The bonus comes from inverting Hoeffding's inequality at failure probability $1 / t^4$, which is why the logarithm is there, and why the regret is logarithmic — $O(\log T)$ — under stationary, independent, bounded rewards.

The guarantees fail when the world moves, the rewards correlate, or the scale leaves $[0, 1]$, and the code enforces only the scale. And the index is a decision score, not an estimate: it can reach $3.035$ for an arm whose mean is $0$, so report the mean and the bonus separately.

**Self-check.** Can you compute the UCB index for mean $0.6$, $n = 90$, $t = 100$ without looking at the table? Can you derive the bonus from Hoeffding's inequality, including where the $2$ and the $\ln t$ come from? Can you explain why UCB returns to a losing arm, and what breaks when the best arm changes mid-run?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 74-ucb --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into the regret argument, the sliding-window variant for drifting rewards, and a seeded comparison against epsilon-greedy.
