# Best-of-N: pick the best, and pay for the picker's mistakes

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 62 and 75, especially pass@k (Lesson 62) and self-consistency (Lesson 75)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have selected from a scored list by hand and in code, and you will know why the budget caps what the selector ever sees. Second pass: Sections 5–9, then read the [deep dive](DEEP_DIVE.md) and change one variable at a time.

The mathematics in Sections 6 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the winner's curse will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a judge](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the selector](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: what does the oracle buy?](#chapter-section-6)
- [7. From code to order statistics](#chapter-section-7)
- [8. The mathematics of the winner's curse](#chapter-section-8)
- [9. The cost of more candidates](#chapter-section-9)
- [10. Best-of-N, pass@k, and self-consistency](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a judge

Candidate A is right but scores 0.70. Will sampling two more answers necessarily improve the result?

![Three-panel example: One candidate — A: right, score 0.70 — The selector can only choose A. / Two more candidates — B: wrong, 0.95; C: right, 0.65 — B gets the highest score. / The result worsens — A loses to B — More samples do not ensure correctness.](../../docs/diagrams/textbook/76-mobile-example.svg)
**Figure 76.1.** More samples do not ensure correctness.

Imagine you ask a model to write four different versions of an email, and you ask a second model — a verifier — to score each one from 0 to 1. The scores come back: 0.2, 0.9, 0.7, 0.85. You ship the one that scored 0.9. That is best-of-N: generate $N$ candidates, score them all, and keep the highest score.

It feels like the obvious thing to do. More candidates mean more chances that one of them is good, and the verifier's job is to find it. The method is the deployable version of pass@k: where pass@k asks whether a correct candidate exists in the pile, best-of-N actually picks one and ships it.

But the shipped candidate is not the best candidate. It is the candidate the verifier liked most. Those are two different things, and the gap between them is the whole chapter. A verifier that loves long answers will pick the longest wrong answer over a short right one. A verifier that is fooled by confident phrasing will pick the most confident mistake. And as $N$ grows, the verifier gets more chances to be fooled: the maximum of $N$ noisy scores grows even when the true quality does not.

> **Key idea.** Best-of-N optimizes the verifier's score, not the truth. The selector can only be as good as the judge, and a bigger $N$ gives the judge more opportunities to be wrong with confidence. If you remember one sentence from this chapter, remember that one.

The method needs three things: candidates, a verifier, and a budget. The budget is the part people forget, and it is the part this chapter's code enforces. Without a budget, "generate more and pick the best" has no stopping rule, and the cost grows without bound. With a budget, the question becomes precise: given $N$ candidates and one verifier, what do you actually get?

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the selection will look like an optimization.

### candidate

A candidate is one sampled output for one problem, paired with its verifier score: a pair $(\text{answer}, \text{score})$. Here the answer is the output itself — text, code, anything — and the score is a finite number the verifier assigned to it. The code never inspects the answer. It only compares scores.

### verifier

A verifier is a function that assigns a score to a candidate. Here the score is a number, higher meaning better according to the verifier, and the verifier is treated as a black box: it can be a reward model, a test suite, a second model, or a hand-written rule. The chapter never assumes the verifier is right. Its errors are the subject of Section 8.

### budget

The budget, written $N$ or `budget`, is the maximum number of candidates the selector is allowed to consider. Here the budget is a positive integer, and the selector examines at most the first `budget` candidates in the stream, in order. Candidates beyond the budget are never seen, never scored, and never selected — even if one of them is the best in the whole stream.

### selection

Selection is the act of returning the candidate with the highest score among the candidates considered. Here "highest" means strictly greater than every other score seen, with ties broken by first position: the earliest candidate with the maximum score wins. Selection is deterministic: the same candidates in the same order always give the same winner.

### oracle

The oracle is a hypothetical selector that knows the true label of every candidate and always picks a correct one if a correct one exists. Here "oracle" is not a system you can build. It is an upper bound: no real verifier can beat it, and the gap between the oracle and your verifier is the measure of what selection is costing you. That gap has a name, regret, and Section 8 defines it.

Notice what is missing from these definitions. There is no claim that the highest score is the best answer, no claim that more candidates are always better, and no claim about what the score means. That is deliberate. Best-of-N is a selection procedure, not a quality guarantee. You can understand all of it with four slips of paper with numbers written on them. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: the budget caps **consideration**, not **generation**. The selector looks at the first `budget` candidates. Whether those candidates were generated before selection or streamed in one by one is an engineering choice the code does not care about. What the code guarantees is that nothing beyond the budget is ever examined — which is what makes the cost bounded.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us select by hand. Two candidates, with scores:

```python
[("a", 0.2), ("b", 0.9)]
```

Here `"a"` scored $0.2$ and `"b"` scored $0.9$. Walk through the selection slowly, because every later section refers back to this example.

With a budget of 1, the selector considers only the first candidate. It sees `("a", 0.2)`, and that is the best it has seen — because it is the only one it has seen. It returns `("a", 0.2)`. The better candidate, `"b"`, was never examined. The budget, not the quality, decided the outcome.

With a budget of 2, the selector considers both. It sees `("a", 0.2)` first and holds it as the best. Then it sees `("b", 0.9)`, which is strictly greater than $0.2$, so the best becomes `("b", 0.9)`. It returns `("b", 0.9)`. Same candidates, same scores, different budget, different answer.

![Two doors, budget 1 and budget 2: the second door reveals the winning candidate](../../docs/diagrams/textbook/76-budget-doors.svg)
**Figure 76.2.** With budget 1 only candidate a (0.2) is ever seen; with budget 2, b (0.9) appears and wins. Same scores, different budget, different answer.

Now the details that make this example worth studying. The first detail is the tie rule. With `[("a", 1), ("b", 1)]` and a budget of 2, both candidates score $1$, and the selector returns `("a", 1)` — the first one. The comparison is strict: a new candidate replaces the best only when its score is strictly greater. An equal score never displaces the incumbent. That is why the winner is deterministic, and why the earliest maximum wins.

The second detail is the empty stream. With `[]` and a budget of 1, there is nothing to consider, and the selector returns `None`. Here `None` means "no candidate was selected", not "a candidate scored zero". Downstream code must check for `None` before using the answer, or it will treat "nothing was considered" as a selection.

The third detail is that the budget is a cap on examination, and examination stops early. With `[("a", 0.5), ("b", 0.8), ("c", 0.7)]` and a budget of 2, the selector sees `"a"` and `"b"`, returns `("b", 0.8)`, and never looks at `"c"` — even though `"c"` exists in the stream. The candidate beyond the budget is invisible to the selector, which is exactly what a budget is for.

Three more runs, to fix the contract in your mind:

| Candidates | Budget | Selected |
|---|---|---|
| `[("a", 0.2), ("b", 0.9)]` | 1 | `("a", 0.2)` |
| `[("a", 0.2), ("b", 0.9)]` | 2 | `("b", 0.9)` |
| `[]` | 1 | `None` |
| `[("a", 1), ("b", 1)]` | 2 | `("a", 1)` |
| `[("a", 0.5), ("b", 0.8), ("c", 0.7)]` | 2 | `("b", 0.8)` |

Read the first two rows together: the only difference is the budget, and the budget flips the answer. Read the fourth row: a tie goes to the first candidate, not to the last, not to a random one. Read the fifth row: `"c"` scores $0.7$, which would not have beaten `"b"` anyway — but the selector never even checked, because the budget stopped it first.

<a name="chapter-section-4"></a>

## 4. Building the selector

Here is the complete reference implementation. It is eight lines long, and you should read every one of them, because there is nothing else hiding behind it — no model, no verifier, no hidden state.

```python
def select(candidates,budget):
    import math,itertools
    if type(budget) is not int or budget<1:raise ValueError("invalid budget")
    best=None
    for a,s in itertools.islice(candidates,budget):
        if not math.isfinite(s):raise ValueError("invalid score")
        if best is None or s>best[1]:best=(a,s)
    return best
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause checks the budget before any candidate is examined. `type(budget) is not int` rejects anything that is not a genuine integer — including booleans, because `type(True) is not int` in Python, and floats like $2.0$, because a budget of $2.0$ is a caller error, not a count. Then `budget<1` rejects zero and negative budgets: a budget of 0 would consider nothing and always return `None`, which is a caller error disguised as an answer.

Anything failing these checks raises `ValueError("invalid budget")` before a candidate is ever seen. Note what the guard does not check: it does not validate the candidates at all. The answers can be anything, and the scores are checked one at a time, as they arrive.

`best=None` initializes the incumbent. Here `None` means "nothing selected yet", which is also the return value for an empty stream. The variable holds the best pair seen so far, or `None` if nothing has been seen.

The loop is the heart of the function:

```python
for a,s in itertools.islice(candidates,budget):
```

`itertools.islice(candidates, budget)` takes at most the first `budget` items from the stream, in order, and stops. This is the budget, expressed as code. If `candidates` is a generator, `islice` consumes only `budget` items from it and never touches the rest — the unseen candidates are never generated, never scored, and cost nothing.

If `candidates` is a list longer than the budget, the tail is simply never visited. The loop variable unpacks each item into `a`, the answer, and `s`, the score. An item that does not unpack into exactly two values raises Python's own `ValueError` from the unpacking, not the custom message — a different failure, with a different meaning.

Inside the loop, the score is validated before it is compared: `if not math.isfinite(s):raise ValueError("invalid score")`. Here "finite" means the score is a real number, not infinity and not `NaN`. An infinite score would beat every real score and win by construction, and a `NaN` score would poison every comparison, because `NaN` is neither greater than nor less than anything.

The guard rejects both, loudly, before either can affect the selection. But notice the scope of the guard: it checks only the scores the loop actually visits. A non-finite score beyond the budget is never seen and never raises. With `[("a", 1.0), ("b", float("nan"))]` and a budget of 1, the function returns `("a", 1.0)` without complaint, because the `NaN` was never examined. The budget limits the validation as well as the selection.

The comparison is the selection itself: `if best is None or s>best[1]:best=(a,s)`. A candidate replaces the incumbent in two cases: when there is no incumbent yet, or when its score is strictly greater than the incumbent's. The strict `>` is the tie rule from Section 3: an equal score never displaces the incumbent, so the earliest maximum wins.

The comparison is also the only place the answer `a` is ever touched — it is carried along with its score and returned, but never inspected, never compared, never validated. The selector is blind to content by design.

`return best` ends the function. It returns the best pair seen, or `None` if the stream was empty or the budget allowed nothing through. That `None` is honest: it says "nothing was selected", not "the best candidate scored zero".

### Trying it with the worked example

Run the values from Section 3 through the function and check that the answers match your hand computation:

```python
assert select([("a", 0.2), ("b", 0.9)], 1) == ("a", 0.2)
assert select([("a", 0.2), ("b", 0.9)], 2) == ("b", 0.9)
assert select([], 1) is None
assert select([("a", 1), ("b", 1)], 2) == ("a", 1)
```

These assertions are the contract, written as checks. Note the third one: it uses `is None`, not `== None`, because the return value is the absence of a selection, and identity is the precise check. If your implementation in [exercise.py](exercise.py) passes these, it agrees with the hand computation. Run them with `python scripts/check.py 76-best-of-n --exercise`.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A selector that only works when the inputs are clean is a demo. The interesting part of the design is the failure modes, because a selection pipeline meets far more confusing inputs in production than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**Invalid budgets.** A budget of 0, a negative budget, a float like $2.0$, or a boolean like `True` all raise `ValueError("invalid budget")` before any candidate is examined. Here a budget of 0 would consider nothing and always return `None`, which is a caller error disguised as a selection, and a float budget is a caller confused about what a count is. The guard uses `type(budget) is not int`, which rejects booleans as well: `select(candidates, True)` raises, because `True` is not an integer budget even though `True == 1` in Python.

**Non-finite scores.** An infinite score or a `NaN` score raises `ValueError("invalid score")` when the loop reaches it. Here infinity would win by construction, and `NaN` would poison every comparison, because `NaN > x` is `False` for every $x$ and `x > NaN` is also `False`. The guard exists so that a broken verifier fails loudly at the selector, instead of quietly returning a candidate that won by arithmetic accident.

But remember the scope: the guard only checks scores within the budget. A `NaN` beyond the budget is never seen, which is correct behavior — the selector cannot vouch for what it never examined.

**The empty stream.** With no candidates, the function returns `None`. Here `None` means "nothing was selected", and it is the correct answer, not a failure. But it is worth pausing on: a `None` return is not a low score, and downstream code that treats it as one will ship an absence as if it were an answer. Check for `None` explicitly, and decide what "no candidate" means for your system before it happens in production.

**Ties that look like wins.** A tie goes to the first candidate, and the winner's score is the maximum — but the maximum of a tied pair is not evidence that the winner is better. With `[("a", 1), ("b", 1)]`, the selector returns `("a", 1)`, and nothing in the return value says `"b"` was equally good.

A report that quotes the selected score without the margin hides the tie, and a tie with a margin of zero is a very different situation from a clear win. If your system cares about ties, count them; the selector will not tell you.

> **Common mistake.** Treating the selected score as the quality of the answer. The score is the verifier's opinion, and the selection returns the highest opinion, not the highest quality. A candidate that scored $0.9$ and is wrong is still wrong, and the selector has no way to know. The score is evidence about the verifier, not about the answer. Section 8 makes this precise.

**The silent danger: the verifier's errors.** Nothing in this chapter's code checks whether the verifier is right. A verifier that scores verbosity will prefer long incorrect answers over concise correct ones. A verifier that shares the generator's blind spots will approve the generator's characteristic mistakes. A verifier trained on the same data as the generator can share its errors entirely, so that selection adds nothing but cost.

The selector compares scores. It cannot tell you whether the scores mean anything. That is a verifier problem, and it is invisible to the selection code.

<a name="chapter-section-6"></a>

## 6. The hard question: what does the oracle buy?

So far we have used the selector. Now let us derive what selection can possibly achieve, because the derivation is where the ceiling stops looking like a promise.

Start with the oracle from Section 2: a selector that knows the true label of every candidate and picks a correct one whenever a correct one exists. If each candidate is independently correct with probability $p$, the oracle succeeds when at least one of $N$ candidates is correct. The probability of that is:

$$P(\text{oracle succeeds}) = 1 - (1-p)^N$$

Here $p$ is the per-candidate probability of being correct, $N$ is the number of candidates, and $1 - p$ is the per-candidate failure probability. The expression $(1-p)^N$ is the probability that all $N$ candidates are wrong, and subtracting from 1 gives the probability that at least one is right. This is the same arithmetic as pass@k with replacement, and the same as Lesson 62's ceiling: the oracle is pass@k, made into a selector.

Work it out for numbers you can feel. Take $p = 0.3$ and $N = 4$. The oracle succeeds with probability $1 - 0.7^4 = 1 - 0.2401 = 0.7599$. A single candidate is correct 30 percent of the time; the oracle, given four candidates, finds a correct one 75.99 percent of the time.

The ceiling is high. Now consider a verifier that always selects the first candidate. It succeeds with probability $0.3$ — the same as a single sample. The gap between the oracle and the first-candidate selector is $0.7599 - 0.3 = 0.4599$. That gap is the whole game: it is everything a verifier could possibly recover, and no verifier can recover more than it.

![The oracle judge and the first-candidate judge, 0.4599 apart](../../docs/diagrams/textbook/76-oracle-floor.svg)
**Figure 76.3.** The oracle finds a correct candidate whenever one exists (0.7599); picking the first candidate scores 0.3. The 0.4599 gap is everything a verifier could recover.

Now watch the oracle ceiling grow with $N$, for $p = 0.3$:

| $N$ | Oracle success | Gain over previous $N$ |
|---|---|---|
| 1 | 0.3 | — |
| 2 | 0.51 | 0.21 |
| 3 | 0.657 | 0.147 |
| 4 | 0.7599 | 0.1029 |
| 5 | 0.8319 | 0.072 |
| 6 | 0.8824 | 0.0505 |
| 7 | 0.9176 | 0.0352 |
| 8 | 0.9424 | 0.0248 |

All eight values are computed from $1 - 0.7^N$, not measured. The first extra candidate buys $0.21$. The eighth buys $0.0248$ — about eight times less. By $N = 8$ the ceiling is $0.9424$, and the remaining headroom to $1.0$ is only $0.0576$. The oracle curve has the same diminishing shape as pass@k in Lesson 62, because it is the same arithmetic.

Two more values worth memorizing, because they show the two extreme shapes of the ceiling. With $p = 0.1$ and $N = 10$, the oracle reaches $1 - 0.9^{10} = 1 - 0.3486784401 = 0.6513215599$ — ten tries lift a 10 percent model to 65 percent, which looks impressive until you remember that the oracle is doing the picking and your verifier is not.

With $p = 0.5$ and $N = 4$, the oracle reaches $1 - 0.5^4 = 1 - 0.0625 = 0.9375$ — four tries lift a coin flip to nearly certain success, again for the oracle only.

> **Key idea.** The oracle gap is the budget for everything selection can do. If the gap between the oracle and your selector is large, the problem is selection: the correct candidate is in the pile and your verifier cannot find it. If the oracle itself is low, the problem is generation: no selector will save a pool with nothing correct in it. Measure both numbers, or you will fix the wrong one.

There is one more subtlety, and it is the reason the word "oracle" needs care in this chapter. The oracle formula assumes the candidates are independent, each correct with probability $p$. When the candidates share a latent failure mode — the same wrong approach five times — the effective pool is smaller than $N$, and the oracle ceiling is optimistic.

The deep dive simulates this with a shared-latent model. The honest statement is: the oracle bounds what selection could do on this pool, under the assumption that the pool's diversity is representative. If the pool is five copies of one idea, the ceiling is about that idea, not about the model.

<a name="chapter-section-7"></a>

## 7. From code to order statistics

The oracle formula from Section 6 has a name in probability theory, and the name is worth knowing because it connects this chapter to the study of extremes. The maximum of $N$ independent draws is an **order statistic**: the largest value in a sample, and its distribution is what best-of-N actually optimizes.

The oracle calculation is the simplest order statistic: the maximum of $N$ binary outcomes, where the maximum is 1 when at least one candidate is correct. The formula $1 - (1-p)^N$ is the probability that the maximum equals 1. But the same idea applies to continuous scores, and that is where the winner's curse lives. When the verifier's score is a number, selection takes the maximum of $N$ numbers, and the maximum of $N$ noisy numbers grows with $N$ even when the underlying quality does not.

Check the oracle curve's shape against the table in Section 6. For $p = 0.3$, the ceiling rises from $0.3$ at $N = 1$ to $0.7599$ at $N = 4$ and $0.9424$ at $N = 8$. It rises, but it rises slowly at the end, and it is still below 1 at $N = 8$.

The curve bends toward its limit, and the limit is 1 only at infinity. In practice, the oracle buys a lot for the first few candidates and little for the last few, and the honest question is whether the generation cost of the next candidate is worth the shrinking gain. Section 9 prices it.

The order-statistic view also gives the exact shape of the selection bias. The maximum of $N$ draws is always at least as large as the maximum of $N - 1$ draws, because adding a draw can only raise the maximum or leave it unchanged. That monotonicity is the trap: the selected score rises with $N$ by construction, so a rising selected score says nothing about rising quality.

A report that shows "best score by $N$" curving upward is showing the arithmetic of maxima, not the improvement of the system. The only number that matters is the true quality of the selected candidate, and the selector never measures it.

One more quantity the order-statistic view makes visible: the chance that the best-scoring candidate is actually the best candidate. With noisy scores, the argmax of the scores and the argmax of the true quality are different random variables, and they agree only when the noise is small relative to the quality gaps. As $N$ grows, the number of competitors grows, and the chance that some mediocre candidate gets a lucky high score grows with it. That is the winner's curse, and Section 8 measures it.

<a name="chapter-section-8"></a>

## 8. The mathematics of the winner's curse

Everything so far has been about the ceiling. Now step back and measure what selection actually does to a noisy score, because the measurement is where the method's cost becomes visible.

Model the verifier's score as quality plus noise: $\text{score} = \text{quality} + \text{noise}$. Here quality is the candidate's true value, noise is the verifier's error on that candidate, and the score is the sum the selector sees. The selector picks the maximum score. When the noise is independent across candidates, the maximum score is the maximum of $N$ draws of quality plus noise — and the maximum of noisy draws is biased upward, because the winner is the candidate whose noise was largest, not necessarily whose quality was highest.

The cleanest case makes the point with no quality at all. Suppose every candidate has true quality $0$, and the verifier's noise is standard normal: mean $0$, standard deviation $1$. The selector picks the candidate with the highest noise, and the expected value of that maximum grows with $N$. A quick simulation — seed $0$, $20{,}000$ trials, pure Python, no model involved — gives:

| $N$ | Expected maximum noise |
|---|---|
| 1 | 0.005 |
| 2 | 0.568 |
| 4 | 1.028 |
| 8 | 1.437 |
| 16 | 1.767 |

All five values are measured outputs of that simulation, not analytic claims: the expected maximum of $N$ standard normal draws, estimated over $20{,}000$ trials with seed $0$. At $N = 1$ the expected maximum is about $0$, as it should be — one draw from a symmetric distribution has mean $0$.

At $N = 16$ it is $1.767$: the selector reports a score of $1.767$ for a candidate whose true quality is $0$. The score is pure noise, and selection manufactured it. That is the winner's curse in one table: **the maximum of noise grows with $N$, and the selector cannot tell noise from quality**.

Now add real quality back in. Suppose candidate quality varies, and the verifier's score is quality plus independent noise with standard deviation $\sigma$. Here $\sigma$ is the noise scale: small $\sigma$ means the verifier mostly sees quality, large $\sigma$ means it mostly sees noise. The winner is the candidate maximizing quality plus noise, and the winner's curse is the gap between the winner's score and the winner's quality.

That gap grows with $\sigma$ and with $N$, because more candidates mean more chances for a large noise draw, and larger $\sigma$ means larger noise draws. The deep dive simulates this sweep: at fixed quality gaps, doubling $\sigma$ costs more accuracy than doubling $N$ buys. The lesson is qualitative and worth memorizing: **selection amplifies the verifier's errors exactly as voting amplifies the generator's errors**. The noise you select on is the noise you get.

That is also why the verifier must be independent of the generator, and why independence matters more than accuracy. A verifier that shares the generator's blind spots will score the generator's characteristic mistakes highly, because it cannot see them as mistakes. A verifier trained on the same data, with the same architecture, on the same objective, shares the same errors — and selection over its scores adds cost without adding signal.

The useful verifier is the one whose errors are different from the generator's, even if its raw accuracy is lower. Diversity of error beats accuracy of score.

The second mathematical question is regret: how far is the selector from the oracle? Define **verifier regret** as the oracle's success rate minus the selector's success rate, measured on the same pool with the same budget. Here the oracle's success rate is the fraction of problems where a correct candidate exists in the pool, and the selector's success rate is the fraction where the selected candidate is correct.

Regret is measured offline, with labels, on a frozen pool — never in production, where the labels do not exist. A regret of $0$ means the verifier finds the correct candidate whenever one exists. A regret of $0.4599$ means the verifier is no better than picking the first candidate, as in Section 6.

Report regret alongside the selected accuracy, or the selection number is uninterpretable: a selected accuracy of $0.6$ is excellent when the oracle is $0.62$ and terrible when the oracle is $0.94$.

![Noisy scores on top, true quality below; the tallest score wins with quality 0](../../docs/diagrams/textbook/76-noise-wins.svg)
**Figure 76.4.** The tallest noisy score (1.7) sits over a candidate of quality 0 and wins, while the highest-quality candidate scores modestly. Selection amplifies the verifier's noise.

<a name="chapter-section-9"></a>

## 9. The cost of more candidates

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what extra candidates cost, and what they buy.

The cost has two parts, and both grow with $N$. Generation costs $N$ samples: each candidate costs one generation, in tokens, time, and money. Scoring costs $N$ verifier calls: each candidate must be scored before it can be selected, and a verifier call is itself a model call, often as expensive as the generation it judges.

Best-of-N with $N = 8$ costs 8 generations plus 8 scorings, and the scoring is frequently the larger term — a reward model that reads a long answer costs as much as writing it. A budget that caps generation but not scoring is not a budget at all.

The benefit is the shrinking oracle gain from Section 6: the first extra candidate buys $0.21$ of ceiling at $p = 0.3$, the eighth buys $0.0248$. And the realized gain is smaller still, because the verifier recovers only part of the ceiling — the rest is regret. The rational question is not "how high can best-of-N go" but "how much is the next $0.01$ of selected accuracy worth, after the verifier's cut".

A system that reports best-of-16 accuracy without the generation count, the scoring count, and the oracle is hiding the price of the number.

The code itself is cheap, and that cheapness is a design feature worth noticing. The selector streams: `itertools.islice` takes at most `budget` items, the loop holds one incumbent pair, and the memory is $O(1)$ regardless of how long the stream is. Here $O(1)$ means the memory does not grow with the number of candidates.

The time is $O(\text{budget})$, one comparison per candidate considered. The selector never stores the stream, never sorts it, never revisits it. That streaming property is what makes the budget a real bound: the selector cannot accidentally examine a candidate beyond the budget, because it never holds more than one.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a number that looks like a property of the system — the selected score, the best-of-N accuracy — turns out to depend on the verifier's noise and the size of the budget, and the honest report states both. That is what selection engineering is: the selector gives you a winner, and the context tells you whether the win means anything.

<a name="chapter-section-10"></a>

## 10. Best-of-N, pass@k, and self-consistency

Three methods sit on the same shelf, and choosing between them is easier once you have seen the selector working. They differ in one thing: what they need to know about the candidates.

**pass@k**, Lesson 62, asks whether a correct sample exists among $k$ tries. It needs a test suite or an oracle to know which samples are correct, and it reports availability: $1 - \binom{n-c}{k}/\binom{n}{k}$, where $n$ is the pool size, $c$ is the correct count, and $k$ is the tries kept. It is the ceiling: the best any selector could do on the pool. Its weakness is that it is not deployable without ground truth. Use it to learn what sampling can offer.

**Self-consistency**, Lesson 75, asks what the most common answer is among $k$ samples. It needs no tests and no oracle — only a normalizer that can say whether two answers are the same — and it reports the plurality winner and its support. It is deployable where pass@k is not, because it never needs to know which answer is right. Its weakness is the one Lesson 75 proved: correlated errors make the majority wrong with confidence, and the vote cannot detect that from the ballots alone.

**Best-of-N**, this chapter, asks which sample a verifier scores highest. It needs a verifier — a reward model, a test suite, or a second model — and it reports the selected sample. It is the deployable version of pass@k: pass@k is the oracle ceiling, best-of-N is what a real selector achieves, and the gap between them is the verifier's regret. Its weakness is selection bias: as $N$ grows, the verifier sees more chances to be fooled by a high-scoring wrong answer, and the winner's curse grows with $N$.

These three compose in a pipeline, not in competition: sample $n$ candidates, measure pass@k to learn the ceiling, then choose between majority vote and a verifier to actually pick one. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Use the vote when you have no verifier and the answers can be normalized reliably. Use a verifier when you have one and its errors are different from the generator's. Measure pass@k in both cases, so you know how far your selector is from the ceiling — and whether the ceiling itself is the problem.

The common failure is the reverse: scaling $N$ to 16 or 32 to chase a rising selected score, without noticing that the selected score rises by construction and the true quality has stopped improving — or was never measured at all. A best-of-N without an oracle number is a claim without a ceiling.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real deployments.

> **Misunderstanding 1 — "The highest score is the best answer."** No. The highest score is the answer the verifier liked most. At $N = 16$ with pure noise, the selector reports a score of $1.767$ for a candidate whose true quality is $0$. The score is the verifier's opinion, and the selection returns the highest opinion, not the highest quality.

> **Misunderstanding 2 — "More candidates always help."** No. More candidates raise the oracle ceiling, but they also raise the winner's curse: more chances for a mediocre candidate to get a lucky high score. The oracle gain shrinks with every added candidate — $0.21$ for the second, $0.0248$ for the eighth at $p = 0.3$ — while the selection bias grows. Past some $N$, the extra candidates cost accuracy rather than buying it.

> **Misunderstanding 3 — "Best-of-N accuracy is the system's accuracy."** No. Best-of-N accuracy is the accuracy of the selected candidate, and it is bounded by the oracle and reduced by the verifier's regret. A best-of-4 accuracy of $0.6$ is excellent when the oracle is $0.62$ and terrible when the oracle is $0.94$. Quote the oracle beside the selection, or the number is uninterpretable.

> **Misunderstanding 4 — "The budget only caps generation."** No. The budget caps consideration: the selector examines at most the first `budget` candidates, and a candidate beyond the budget is never seen, never scored, and never selected — even if it is the best in the whole stream. A budget of 1 on `[("a", 0.2), ("b", 0.9)]` returns `("a", 0.2)`. The budget is a hard cap on what the selector can know.

> **Misunderstanding 5 — "A good verifier fixes a bad generator."** No. A verifier can only select among the candidates it is given. If the pool contains nothing correct, the oracle is $0$ and no verifier can help. Selection is bounded by generation, and the gap between the oracle and the selector is the only thing the verifier controls. Fix the pool first, then the picker.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a selection by hand before trusting code.

### Q1 · Beginner: count the selection

**Question.** Candidates are `[("a", 0.2), ("b", 0.9)]`. What does `select` return with a budget of 1, and with a budget of 2? Why do the answers differ?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** With a budget of 1, `islice` yields only the first candidate, `("a", 0.2)`. It becomes the best because it is the only one seen, and the function returns `("a", 0.2)`. With a budget of 2, both candidates are seen: `("a", 0.2)` becomes the best, then `("b", 0.9)` has a strictly greater score, so the best becomes `("b", 0.9)`, and the function returns `("b", 0.9)`. The answers differ because the budget decides what the selector ever sees, not because the scores changed.

**Answer.** Budget 1: `("a", 0.2)`. Budget 2: `("b", 0.9)`.

**What this teaches.** The budget is a hard cap on consideration. A selector that never sees the best candidate cannot select it, and the return value will not tell you what you missed.

</details>

### Q2 · Calculation: the oracle gap

**Question.** Each candidate is independently correct with probability $p = 0.3$, and $N = 4$. What is the oracle success rate? If a verifier always selects the first candidate, what is its success rate, and what is the regret? Here $p = 0.3$ is the per-candidate success probability and $N = 4$ is the number of candidates.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The oracle succeeds when at least one of the four candidates is correct: $1 - (1 - 0.3)^4 = 1 - 0.7^4 = 1 - 0.2401 = 0.7599$. A verifier that always selects the first candidate succeeds exactly when the first candidate is correct, which has probability $0.3$. The regret is the oracle's rate minus the selector's rate: $0.7599 - 0.3 = 0.4599$. That $0.4599$ is everything any verifier could possibly recover on this pool — and no verifier can recover more.

**Answer.** Oracle $0.7599$; first-candidate selector $0.3$; regret $0.4599$.

**What this teaches.** The oracle gap is the budget for selection. If the gap is large, the problem is the picker. If the oracle itself is low, the problem is the pool. Measure both before fixing either.

</details>

### Q3 · Coding: implement and test the selector

**Question.** Implement `select(candidates, budget)` and add tests for the worked values plus one invalid input.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): validate the budget, stream at most `budget` candidates with `islice`, reject non-finite scores as they arrive, keep the strictly-greatest pair, and return `None` for an empty stream. The tests in [test_lab.py](test_lab.py) check `select([("a", 0.2), ("b", 0.9)], 1) == ("a", 0.2)`, `select([("a", 0.2), ("b", 0.9)], 2) == ("b", 0.9)`, `select([], 1) is None`, and `select([("a", 1), ("b", 1)], 2) == ("a", 1)`.

Add a test of your own for the invalid-budget guard: `select([("a", 0.2)], 0)` must raise `ValueError`, because a budget of 0 considers nothing and is a caller error.

```python
def test_zero_budget(self):
    with self.assertRaises(ValueError):
        select([("a", 0.2)], 0)
```

**What this teaches.** The guard clause is part of the contract, not decoration. A test that only checks correct values cannot catch an implementation that silently accepts impossible inputs. Negative tests — tests that something *must* fail — are how you prove the guard works.

</details>

### Q4 · Intermediate: the score beyond the budget

**Question.** Candidates are `[("a", 1.0), ("b", float("nan"))]` and the budget is 1. What does `select` return, and why does the `NaN` not raise? What changes with a budget of 2? Here `float("nan")` is a not-a-number score, and the budget is the number of candidates considered.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** With a budget of 1, `islice` yields only `("a", 1.0)`. The score $1.0$ is finite, it becomes the best, the loop ends, and the function returns `("a", 1.0)`. The `NaN` is never visited, because the budget stopped the loop first — and the `isfinite` guard only checks scores the loop actually reaches.

With a budget of 2, the loop reaches `("b", float("nan"))`, the guard sees a non-finite score, and the function raises `ValueError("invalid score")` before any comparison happens. Verify by running it: `select([("a", 1.0), ("b", float("nan"))], 1)` returns `("a", 1.0)`, and the same call with budget 2 raises.

**Answer.** Budget 1 returns `("a", 1.0)`; budget 2 raises `ValueError`.

**What this teaches.** The budget limits validation as well as selection. A selector cannot vouch for what it never examined, and a `NaN` beyond the budget is not the selector's problem — until the budget grows and it becomes one.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that best-of-N actually helps on your task, rather than merely raising the selected score?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a task set and a fixed candidate pool per task, generated with a fixed seed. For each $N$ in $1, 2, 4, 8$, run the verifier over the first $N$ candidates, record the selected accuracy against true labels, the oracle accuracy on the same pool, the regret, and the generation plus scoring cost.

Then repeat with a second seed and check that the ranking across $N$ is stable. Add a noise probe: shuffle the verifier's scores within each pool and re-run selection — if the shuffled selection is nearly as accurate as the real one, the verifier is contributing little beyond chance. Compare against majority vote on the same pools at matched cost, and report both.

**Limits.** This experiment measures selection on a frozen pool with labels, not live-model quality. A verifier fitted on the test pool will show optimistic regret, correlated candidates make the oracle optimistic, and a shuffled-score probe measures the verifier's marginal value only on this pool. State these limits in the report, alongside the results, and do not present a selected accuracy without the oracle, the regret, and the cost beside it.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Best-of-N generates $N$ candidates, scores them with a verifier, and keeps the highest score, considering at most the first `budget` candidates in the stream. The oracle — a selector that always finds a correct candidate when one exists — succeeds with probability $1 - (1-p)^N$, which is $0.7599$ at $p = 0.3$ and $N = 4$, and the gap between the oracle and your selector is the verifier's regret.

Ties go to the first candidate, an empty stream returns `None`, and a non-finite score raises only if the loop reaches it within the budget. The winner's curse is real and measurable: with pure noise, the expected maximum score grows from $0.005$ at $N = 1$ to $1.767$ at $N = 16$, so the selected score rises by construction while the true quality stands still.

Selection is bounded by generation — a pool with nothing correct has an oracle of $0$ — and the selector is blind to content by design. And the honest report states the selected accuracy, the oracle, the regret, and the cost together, or the number is uninterpretable.

**Self-check.** Can you trace `select` on `[("a", 0.2), ("b", 0.9)]` with budgets 1 and 2 and explain why the answers differ? Can you compute the oracle success rate for $p = 0.3$ and $N = 4$, and the regret of a first-candidate selector? Can you explain why a `NaN` beyond the budget never raises?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 76-best-of-n --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into order statistics, verifier selection bias, and a layered experiment. Lesson 77 turns from picking among candidates to searching through a graph — the point where selection stops being a single comparison and becomes a path.
