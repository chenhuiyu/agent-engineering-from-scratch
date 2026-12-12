# Sampling: turning scores into choices without blowing up

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 04–05, especially model outputs and tool calling

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have computed a stable distribution by hand and in code, and you will know exactly why the naive version overflows. Second pass: Sections 5–9, then run the extension in [DEEP_DIVE.md](DEEP_DIVE.md) and change one variable at a time.

The mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the subtraction of the maximum will feel earned rather than arbitrary.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A model that is sure, and a program that crashes](#chapter-section-1)
- [2. Six words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the distribution](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: does temperature change what the model knows?](#chapter-section-6)
- [7. From code to geometry](#chapter-section-7)
- [8. The mathematics of stable softmax](#chapter-section-8)
- [9. The cost of choosing](#chapter-section-9)
- [10. Greedy, top-k, top-p, and temperature](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A model that is sure, and a program that crashes

Two tokens have logits 0 and 2. If temperature doubles, does the favored token change? What about its probability?

![Three-panel example: Baseline temperature — T = 1: higher logit ≈ 88% — The logit gap is 2. / Double the temperature — T = 2: higher logit ≈ 73% — The effective logit gap shrinks to 1. / Compare the outcomes — Same rank; flatter distribution — The higher logit gets less probability.](../../docs/diagrams/textbook/18-mobile-example.svg)
**Figure 18.1.** The higher logit gets less probability.

Imagine you run a small chatbot. A user asks a question, and the model answers one token at a time. At each step the model produces a score for every possible next token. The scores are just numbers. One token scores `1000`, another scores `1001`. The second token is slightly ahead, and the program must turn those two scores into probabilities: how likely is each token to be picked next?

The obvious move is to exponentiate. Probabilities must be positive and must add up to one, and the exponential function does both jobs at once. So the program computes the exponential of each score and divides by the total. On paper, that works. In a real program, it crashes.

The reason is scale. The exponential of `1000` is a number with more than four hundred digits. A standard floating-point number cannot hold it. Python raises `OverflowError: math range error` when you ask for `math.exp(1000)`, and it raises the same error for `math.exp(710)`. The largest exponential a double can hold is around `math.exp(709)`, which is about $8.22 \times 10^{307}$. Anything larger is not a big number. It is an error.

- **The scores are not the problem.** Logits of `1000` and `1001` are perfectly ordinary outputs. A model can produce them without anything being wrong.
- **The exponential is the problem.** Exponentiating raw scores turns a harmless difference of `1` into numbers no computer can store.
- **The fix is smaller than the problem.** Subtract the largest score before exponentiating, and the biggest exponential you ever compute is the exponential of zero, which is `1`.

That fix is the whole chapter, stated in advance. The rest of the chapter is about why the fix is mathematically legal, what temperature does to the result, how to measure the uncertainty that remains, and how greedy decoding, top-k, and nucleus sampling each change the choice without changing what the model knows.

> **Key idea.** Subtract the maximum before you exponentiate. The probabilities come out identical, and the overflow disappears. If you remember one sentence from this chapter, remember that one.

<a name="chapter-section-2"></a>

## 2. Six words that do all the work

Before any formula, there are six ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every sampling parameter will look like a magic dial.

### logit

A logit is an unnormalized log score for one candidate. Here "unnormalized" means the logits do not add up to one and are not probabilities yet. A logit of `1001` does not mean a probability of `1001`, and it does not mean anything at all until it is compared with the other logits.

### softmax

Softmax turns logits into a probability distribution. For logits $z_1, z_2, \ldots, z_n$, the probability of candidate $i$ is $p_i = \frac{\exp(z_i)}{\sum_j \exp(z_j)}$. Here $z_i$ is the logit of candidate $i$, $\exp$ is the exponential function, $p_i$ is the resulting probability, and the sum in the denominator runs over all candidates $j$. Every $p_i$ is positive, and all the $p_i$ values add up to $1$.

### temperature

Temperature, written $T$, rescales the differences between logits before softmax. The tempered probability is $p_i = \frac{\exp(z_i / T)}{\sum_j \exp(z_j / T)}$. Here $T$ is a positive number, $z_i$ is the logit of candidate $i$, and $p_i$ is the resulting probability. A low $T$ sharpens the distribution, and a high $T$ flattens it. The lab requires $T > 0$.

### entropy

Entropy, written $H$, measures how spread out a distribution is. For probabilities $p_1, p_2, \ldots, p_n$, it is $H = -\sum_i p_i \log p_i$. Here $p_i$ is the probability of outcome $i$, $\log$ is the natural logarithm, and the sum runs over all outcomes. Entropy is measured in nats. A distribution concentrated on one outcome has entropy near zero, and a uniform distribution has the highest entropy. Entropy measures uncertainty, not truth.

### greedy decoding

Greedy decoding always picks the candidate with the largest logit, which is the same as the candidate with the largest probability. It is deterministic: the same logits always give the same token. It is reproducible, and it is also the least diverse choice possible.

### nucleus sampling

Nucleus sampling, also called top-p sampling, keeps the smallest set of most likely candidates whose probabilities add up to at least $p$, and samples from that set after renormalizing. Here $p$ is a threshold between zero and one, such as $p = 0.8$. Top-k sampling is the simpler cousin: it keeps a fixed number $k$ of most likely candidates, whatever their probabilities add up to.

![Three probability bars of heights 0.6, 0.3, and 0.1 with a bracket gathering the first two, whose mass 0.9 clears p = 0.8, and the third bar crossed out](../../docs/diagrams/textbook/18-nucleus.svg)
**Figure 18.2.** Three bars, one cut by mass: the bracket gathers the first two, mass 0.9, which clears p = 0.8 — keep them, renormalize to [2/3, 1/3]; the third bar, 0.1, is crossed out. Section 2.

Notice what is missing from these definitions. There is no mention of a particular model, a particular vocabulary, or a particular generation trick. That is deliberate. Sampling is an operation on numbers, not on models. You can understand all of it with three logits and a calculator, no GPU, no API key, no account. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: **sampling changes the distribution, not the model's knowledge**. Temperature, top-k, and top-p all reshape the probabilities before a token is drawn. None of them changes the logits, none of them teaches the model anything new, and none of them makes a wrong answer right. A sharp distribution over a wrong token is still wrong. Section 6 returns to this, because it is the most expensive confusion in the chapter.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us compute a distribution by hand for three cases. Work each one slowly, because every later section refers back to these numbers.

**Case 1 — the overflow case.** The logits are `[1000, 1001]` and the temperature is $T = 1$. Here the first logit is $z_1 = 1000$, the second is $z_2 = 1001$, and $T = 1$ means no rescaling. The naive computation asks for $\exp(1000)$ and $\exp(1001)$, and both overflow: Python raises `OverflowError` for each.

The stable computation subtracts the maximum first. The maximum is $1001$, so the shifted logits are $[1000 - 1001, 1001 - 1001]$, which is $[-1, 0]$. The weights are $\exp(-1) \approx 0.3679$ and $\exp(0) = 1$. Their sum is $1 + 0.3679 = 1.3679$. Dividing gives $p_1 = \frac{0.3679}{1.3679} \approx 0.2689$ and $p_2 = \frac{1}{1.3679} \approx 0.7311$.

The reference implementation returns `[0.2689414213699951, 0.7310585786300049]`, which matches the hand computation to ten decimal places. The test in [test_lab.py](test_lab.py) checks the second value against `0.7310585786` with a tolerance of $10^{-8}$.

**Case 2 — the temperature sweep.** The logits are `[0, 1, 2]`. At $T = 1$, the weights are $1$, $e \approx 2.7183$, and $e^2 \approx 7.3891$. Their sum is $1 + 2.7183 + 7.3891 = 11.1073$. Dividing gives probabilities of about `[0.0900, 0.2447, 0.6652]`. The reference implementation returns `[0.09003057317038046, 0.24472847105479764, 0.6652409557748218]`.

Now change only the temperature. At $T = 0.5$, the same logits give `[0.0159, 0.1173, 0.8668]`: the top token now holds almost 87 percent of the mass. At $T = 2$, they give `[0.1863, 0.3072, 0.5065]`: the distribution is visibly flatter. The logits never changed. Only $T$ changed, and the probabilities moved a long way.

| Logits | $T$ | $p_1$ | $p_2$ | $p_3$ | Entropy $H$ in nats |
|---|---|---|---|---|---|
| `[0, 1, 2]` | $0.5$ | $0.0159$ | $0.1173$ | $0.8668$ | $0.4411$ |
| `[0, 1, 2]` | $1$ | $0.0900$ | $0.2447$ | $0.6652$ | $0.8324$ |
| `[0, 1, 2]` | $2$ | $0.1863$ | $0.3072$ | $0.5065$ | $1.0202$ |

Three things in this table deserve attention.

First, **the top probability falls as $T$ rises**. It goes from $0.8668$ to $0.6652$ to $0.5065$. Temperature is a dial on concentration, and turning it up spreads the mass out.

Second, **the entropy rises as $T$ rises**. It goes from $0.4411$ to $0.8324$ to $1.0202$ nats. The maximum possible entropy for three outcomes is $\log 3 \approx 1.0986$ nats, which is the uniform distribution. At $T = 2$ the distribution is already close to that ceiling. Entropy is the number that makes "flatter" precise.

Third, **the ordering never changes**. In every row, the third token is the most likely and the first token is the least likely. Temperature rescales the gaps between logits. It never reorders them. If a token is ahead at $T = 1$, it is ahead at every $T$.

**Case 3 — the two-token temperature check.** The logits are `[0, 2]`. At $T = 1$, the top probability is $0.8808$. At $T = 0.5$, it is $0.9820$. At $T = 2$, it is $0.7311$. At $T = 10$, it is $0.5498$, barely above a coin flip. The gap between the logits is $2$, and the odds in favour of the top token are $\exp(2 / T)$.

Here $\exp$ is the exponential function and $2 / T$ is the gap divided by the temperature. At $T = 0.5$ the odds are $\exp(4) \approx 54.5982$ to one. At $T = 10$ the odds are $\exp(0.2) \approx 1.2214$ to one. Same logits, same gap, and the odds collapse from about fifty-five to one down to barely above even.

That collapse is what temperature does, and the odds form is the clearest way to see it.

> **Key idea.** Temperature divides the gaps, not the logits. A gap of $2$ at $T = 2$ behaves exactly like a gap of $1$ at $T = 1$. If you remember one arithmetic fact from this chapter, remember that one.

<a name="chapter-section-4"></a>

## 4. Building the distribution

Here is the complete teaching implementation. It is seven lines long, and you should read every one of them, because there is nothing else hiding behind it — no model, no vocabulary, no hidden state.

```python
import math
def distribution(logits, temperature=1):
    if not logits or not math.isfinite(temperature) or temperature <= 0 or not all(map(math.isfinite, logits)):
        raise ValueError('invalid distribution')
    m=max(logits); w=[math.exp((x-m)/temperature) for x in logits]; s=sum(w)
    return [x/s for x in w]
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause checks the inputs before any arithmetic happens. `not logits` rejects an empty list: with no candidates there is no distribution to return. `not math.isfinite(temperature)` rejects an infinite or not-a-number temperature. `temperature <= 0` rejects zero and negative temperatures: dividing by zero is undefined, and a negative temperature would reverse the ordering of the logits. `not all(map(math.isfinite, logits))` rejects any logit that is infinite or not-a-number, because a single non-finite logit would silently poison every probability.

Anything failing these checks raises `ValueError('invalid distribution')` before a number is ever returned. The test in [test_lab.py](test_lab.py) checks three of these: an empty list, a temperature of zero, and a not-a-number logit must all raise `ValueError`.

`m=max(logits)` finds the largest logit. That one number is the whole numerical-stability trick. Everything after it is measured relative to the maximum, so the largest shifted logit is always zero.

`w=[math.exp((x-m)/temperature) for x in logits]` computes one weight per logit. For each logit $x$, it forms $(x - m) / T$, where $m$ is the maximum logit and $T$ is the temperature. Because $x$ is never larger than $m$, the value $(x - m)$ is never positive, so $(x - m) / T$ is never positive either, and the exponential of it is never larger than $1$.

The largest weight is exactly $\exp(0) = 1$. No weight can overflow, whatever the logits are. For the logits `[1000, 1001]` at $T = 1$, the weights are $\exp(-1) \approx 0.3679$ and $\exp(0) = 1$.

`s=sum(w)` adds the weights. The sum is at least $1$, because one weight is exactly $1$, and it is at most the number of candidates, because no weight exceeds $1$. The sum can neither overflow nor vanish.

`return [x/s for x in w]` divides each weight by the sum. The results are positive, and they add up to $1$. That is the distribution. For `[1000, 1001]` it returns `[0.2689414213699951, 0.7310585786300049]`, and for `[5, 5]` it returns `[0.5, 0.5]`, exactly as the test asserts.

### Trying it with the worked cases

Run the cases from Section 3 through the function and check that the answers match your hand computation:

```python
assert abs(distribution([1000, 1001])[1] - 0.7310585786) < 1e-8
assert distribution([5, 5]) == [0.5, 0.5]
assert distribution([0, 1], 0.1)[1] > 0.99
```

Trace the third assertion by hand. At $T = 0.1$, the shifted, scaled logits are $[0, 10]$. The weights are $1$ and $\exp(10) \approx 22026.4658$. The sum is $22027.4658$, and the second probability is $\frac{22026.4658}{22027.4658} \approx 0.9999546$, which is indeed greater than $0.99$. A temperature of $0.1$ turns a logit gap of $1$ into an effective gap of $10$, and the distribution becomes almost deterministic. These assertions are the contract, written as checks. Run them with `python scripts/check.py 18-sampling --exercise`.

### What this code is not

This is not a sampler. It returns probabilities. It never draws a token. Drawing a token from the distribution — with a seed, reproducibly — is a separate step, and the extension in [DEEP_DIVE.md](DEEP_DIVE.md) asks you to build it. This is also not a model. Nothing here learns, and nothing here knows which token is correct.

It is arithmetic on scores, and keeping that boundary clear is what makes the later chapters easier: the model proposes scores, and this code turns scores into a distribution. The choice of token happens after that, and it is a policy decision, not an arithmetic one.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A distribution function that only works when the inputs are clean is a demo. The interesting part of the design is the failure modes, because a generation loop meets far more confusing inputs in production than clean ones. There are five failure modes in this chapter, and one silent danger outside the code.

**Empty logits.** An empty list has no maximum, no weights, and no distribution. The guard rejects it with `ValueError` before `max` is ever called. Without the guard, `max([])` would raise a different error anyway, but the explicit check makes the contract clear: an empty candidate set is an invalid distribution, not an empty result.

**Zero or negative temperature.** A temperature of zero would divide by zero, and a negative temperature would invert the ranking: the worst logit would become the most likely token. Both are rejected. Note the boundary: $T = 0$ is not "greedy decoding". Greedy decoding is a separate convention — pick the largest logit directly — and it must be implemented as its own branch, not by passing zero into this function.

The test checks `distribution([1], 0)` raises `ValueError`, and it also checks that a single logit `[1]` at a valid temperature would be fine, which is why the temperature, not the list, is the problem in that call.

**Non-finite logits.** A logit of infinity would make its weight infinite after shifting, and a logit of not-a-number would make every comparison meaningless. The guard rejects both, and the test checks the not-a-number case explicitly. A non-finite logit means an earlier computation already failed, and the right response is to fail loudly here rather than to return a distribution that looks normal and is not.

**Overflow in the naive version.** The naive formula exponentiates the raw logits. For `[1000, 1001]` it asks for $\exp(1000)$ and $\exp(1001)$, and Python raises `OverflowError` for both. The stable version never asks for either. This is the one failure mode the subtraction exists to fix, and it is worth testing directly: compute the naive weights in a scratch script, watch them overflow, and then watch the stable version return `[0.2689414213699951, 0.7310585786300049]`.

**Underflow to zero, and why it does not break the sum.** A very negative shifted logit gives a weight that underflows to exactly `0.0` in floating point. That sounds alarming, but it is harmless here: the weight of the maximum logit is always exactly $1$, so the sum is always at least $1$, and dividing by it always works.

A token whose weight underflowed to zero simply has probability zero for practical purposes. The danger would be if all weights underflowed at once, and the maximum subtraction is exactly what prevents that.

> **Common mistake.** Subtracting the mean, or the first logit, instead of the maximum. Subtracting any constant gives the same probabilities in exact arithmetic, so the mistake is easy to make and hard to spot in a test with small logits. But only the maximum guarantees that every exponent is at most zero and every weight is at most one. Subtracting the mean leaves the largest exponent positive, and for logits like `[1000, 1001]` it still overflows. If your implementation passes small-logit tests and fails on `[1000, 1001]`, check which constant you subtracted.

**The silent danger: a sharp distribution over a wrong token.** Nothing in this code checks whether the top logit is correct. At $T = 0.1$, the logits `[0, 1]` give a top probability of $0.9999546$, which looks like near-certainty. It is not certainty. It is a rescaled gap of $1$, and a gap of $1$ is a small difference between two scores.

Temperature manufactures confidence out of thin air if you let it: turn $T$ down far enough and any lead, however small, becomes a probability near one. The number to watch is the gap, not the probability. Section 6 makes this precise.

<a name="chapter-section-6"></a>

## 6. The hard question: does temperature change what the model knows?

So far temperature has looked like a free dial: turn it down for focus, turn it up for variety. Now ask the uncomfortable question. The model produced logits `[0, 1, 2]`. At $T = 1$, the top token has probability $0.6652$. At $T = 0.5$, it has probability $0.8668$. Did the model become more confident? Did it learn something between the two computations?

No. Nothing changed except the arithmetic. The logits are the same three numbers. The model is the same model. The only thing that changed is how the gaps were rescaled before exponentiation. Temperature is a decision about how to act on the scores, not a measurement of how good the scores are. Confusing the two is how people conclude that a low-temperature answer is "more accurate" when it is only less varied.

The same confusion appears with entropy. For `[0, 1, 2]`, the entropy at $T = 1$ is $0.8324$ nats, and at $T = 2$ it is $1.0202$ nats. The distribution at $T = 2$ is more uncertain in the precise sense that its entropy is higher. But "more uncertain" here means "more spread out", not "more likely to be wrong", and not "less knowledgeable".

Entropy is a property of the distribution you constructed. It says nothing about whether the top token is the right token. A distribution can have low entropy and be confidently wrong, and it can have high entropy and contain the right token with a perfectly respectable probability.

There is a second, practical version of the same question. If low temperature makes the output more reproducible, and high temperature makes it more diverse, which one should you use? The honest answer is that it depends on what the output is for, and the chapter can only give you the trade-off, not the choice.

- **Low $T$ is for reproducibility.** Evaluation, regression tests, and any setting where the same input must give the same output. Greedy decoding is the limit of this direction, and it is the only setting in which "run it twice" is a meaningful check.
- **High $T$ is for diversity.** Brainstorming, drafting alternatives, and any setting where you want several different completions and will select among them afterwards. Diversity is only useful if something downstream does the selecting; unselected diversity is just noise.
- **A fixed seed is not a substitute for low $T$.** A seeded sampler is reproducible for one fixed seed and one fixed implementation, but change the seed and the output changes. Low temperature reduces the variance itself. The two tools solve different problems, and the extension in [DEEP_DIVE.md](DEEP_DIVE.md) asks you to test seeded draws precisely so you can feel the difference.

> **Key idea.** Temperature is a policy, not a measurement. It says how boldly you act on the scores, not how good the scores are. If you remember one warning from this chapter, remember that one.

<a name="chapter-section-7"></a>

## 7. From code to geometry

Up to now we have talked about softmax as code. It is useful to step back and describe it as geometry, because the geometry makes the effect of temperature visible — and visible effects can be checked.

Think of two logits, $z_1$ and $z_2$. Only their difference matters. Write the gap as $g = z_2 - z_1$. Here $g$ is the gap, $z_2$ is the larger logit, and $z_1$ is the smaller one. The probability of the second token is $p_2 = \frac{1}{1 + \exp(-g / T)}$.

Here $p_2$ is the probability of the leading token, $\exp$ is the exponential function, $g$ is the gap, and $T$ is the temperature. That formula has one variable that matters, the ratio $g / T$, and everything else is bookkeeping. Double the gap and halve the temperature, and $p_2$ does not move. Halve the gap and double the temperature, and $p_2$ does not move either.

Read the odds form alongside it. The odds in favour of the leading token are $\frac{p_2}{p_1} = \exp(g / T)$. Here $p_2$ and $p_1$ are the two probabilities, $\exp$ is the exponential function, $g$ is the gap, and $T$ is the temperature. The odds are the cleanest statement of what temperature does: it divides the log-odds by $T$.

For the gap $g = 2$, the odds are $\exp(4) \approx 54.5982$ at $T = 0.5$, $\exp(2) \approx 7.3891$ at $T = 1$, $\exp(1) \approx 2.7183$ at $T = 2$, and $\exp(0.2) \approx 1.2214$ at $T = 10$. Those four numbers are the same four probabilities from Section 3, expressed as odds: $0.9820$, $0.8808$, $0.7311$, and $0.5498$.

![Steep hill at low temperature piles marbles on the top token; gentle hill at high temperature spreads them](../../docs/diagrams/textbook/18-temperature-hills.svg)
**Figure 18.3.** At low T the marbles pile on the top token (9 on A, 1 on B, 0 on C); at high T they spread across all three (4, 3, 3). Temperature divides the log-odds; it never reorders the tokens.

Now think about what the distribution is, as a point. A distribution over three outcomes is a point in a triangle: each corner is certainty in one outcome, the centre is the uniform distribution, and every distribution is somewhere in between. Softmax maps logits to a point in that triangle.

Temperature moves the point along a straight line in log space: as $T$ falls, the point slides toward the corner of the top token, and as $T$ rises, the point slides toward the centre. It never leaves the line, and it never jumps to a different corner, because temperature never reorders the logits. The path is the geometry of the dial.

Entropy is the distance from certainty, measured in nats. For `[0, 1, 2]`, the entropy is $0.4411$ nats at $T = 0.5$, $0.8324$ nats at $T = 1$, and $1.0202$ nats at $T = 2$. The centre of the triangle, the uniform distribution, has entropy $\log 3 \approx 1.0986$ nats. At $T = 2$ the point is already most of the way to the centre. At $T = 0.5$ it is hugging the corner. The numbers in Section 3 are positions on this map, not just entries in a table.

One more geometric fact deserves a second look: the subtraction of the maximum. In logit space, subtracting the maximum moves the whole vector until its largest component is zero. In probability space, that move changes nothing at all, because softmax depends only on differences between logits. The operation is a change of coordinates, not a change of distribution.

That is why it is safe, and that is why any constant would give the same probabilities in exact arithmetic. The maximum is special only because it is the constant that keeps every exponent at or below zero, which is a floating-point fact, not a mathematical one. The mathematics says any shift works. The computer says shift by the maximum.

<a name="chapter-section-8"></a>

## 8. The mathematics of stable softmax

Everything so far has been about three logits. Now step back and derive the mechanism from the beginning, because the derivation shows where each piece comes from — and where the guarantees stop.

Start with the plain softmax. For logits $z_1, z_2, \ldots, z_n$, the probability of candidate $i$ is $p_i = \frac{\exp(z_i)}{\sum_j \exp(z_j)}$. Here $p_i$ is the probability of candidate $i$, $z_i$ is its logit, $\exp$ is the exponential function, and the sum runs over all candidates $j$. The denominator is the normalizer: it is the number that makes the probabilities add up to one.

The formula is simple, and it overflows, because $\exp(z_i)$ overflows whenever $z_i$ is larger than about $709.78$, which is the largest value whose exponential fits in a double. The logits `[1000, 1001]` are far past that line.

Now shift every logit by the same constant $c$. The shifted probability is $p_i = \frac{\exp(z_i - c)}{\sum_j \exp(z_j - c)}$. Here $c$ is any constant, $z_i$ is the logit of candidate $i$, and $p_i$ is the resulting probability. Factor the numerator and the denominator. The numerator is $\exp(z_i) \exp(-c)$, because subtracting in the exponent is the same as dividing by $\exp(c)$.

The denominator is $\exp(-c) \sum_j \exp(z_j)$, for the same reason. The factor $\exp(-c)$ cancels, top and bottom, and the result is exactly the plain softmax. That cancellation is the whole proof: **shifting all logits by the same constant leaves every probability unchanged**. It is not an approximation. It is an identity, true for every $c$ and every set of logits.

Choose $c$ to be the maximum logit, $m = \max_j z_j$. Here $m$ is the largest logit in the list. Then every shifted logit $z_i - m$ is at most zero, every weight $\exp((z_i - m) / T)$ is at most one, and the largest weight is exactly $\exp(0) = 1$.

The sum of the weights is between $1$ and the number of candidates $n$. Nothing overflows, and nothing underflows to a zero sum. That is the stable softmax, and it is the formula the code implements, with the temperature folded in: $p_i = \frac{\exp((z_i - m) / T)}{\sum_j \exp((z_j - m) / T)}$.

Here $p_i$ is the probability of candidate $i$, $z_i$ is its logit, $m$ is the maximum logit, $T$ is the temperature, and the sum runs over all candidates $j$.

Work the identity through on the numbers from Section 3. For `[1000, 1001]` at $T = 1$, the maximum is $m = 1001$. The shifted logits are $[-1, 0]$. The weights are $\exp(-1) \approx 0.3679$ and $\exp(0) = 1$. The sum is $1.3679$. The probabilities are $0.2689$ and $0.7311$. For `[0, 1, 2]` at $T = 1$, the maximum is $m = 2$.

The shifted logits are $[-2, -1, 0]$. The weights are $\exp(-2) \approx 0.1353$, $\exp(-1) \approx 0.3679$, and $1$. The sum is $1.5032$. The probabilities are $0.0900$, $0.2447$, and $0.6652$, matching Section 3 exactly. Shifting by the maximum and shifting by zero give the same answers, and only the first one survives large logits.

Now entropy, because it is the second formula in the chapter and it deserves the same slow treatment. Entropy is $H = -\sum_i p_i \log p_i$. Here $H$ is the entropy in nats, $p_i$ is the probability of outcome $i$, $\log$ is the natural logarithm, and the sum runs over all outcomes.

Each term $-p_i \log p_i$ is the contribution of one outcome: an outcome with probability near one contributes almost nothing, because $\log 1 = 0$, and an outcome with probability near zero also contributes almost nothing, because $p_i$ itself is near zero. The entropy is largest when the mass is spread evenly.

For two outcomes with probabilities $0.5$ and $0.5$, the entropy is $H = -0.5 \log 0.5 - 0.5 \log 0.5 = \log 2 \approx 0.6931$ nats, which is exactly $1$ bit. For the distribution `[0.2689, 0.7311]` from Case 1, the entropy is $H \approx 0.5822$ nats. For `[0, 1]` at $T = 0.1$, where the probabilities are about `[0.0000454, 0.9999546]`, the entropy is $H \approx 0.0005$ nats: almost zero, because almost all the mass sits on one outcome.

Finally, nucleus sampling, because it is the third operation in the chapter and its arithmetic is often stated loosely. Take probabilities `[0.6, 0.3, 0.1]` sorted from largest to smallest, and a threshold $p = 0.8$. Here $p = 0.8$ is the nucleus threshold. Walk down the sorted list, accumulating mass: after the first token the total is $0.6$, which is less than $0.8$, so keep going.

After the second token the total is $0.9$, which is at least $0.8$, so stop. Keep the first two tokens and discard the third. Renormalize by dividing by the kept mass, $0.9$: the new probabilities are $\frac{0.6}{0.9} = \frac{2}{3} \approx 0.6667$ and $\frac{0.3}{0.9} = \frac{1}{3} \approx 0.3333$. The same rule on `[0.5, 0.3, 0.2]` with $p = 0.75$ keeps the first two tokens, because $0.5 < 0.75$ and $0.5 + 0.3 = 0.8 \geq 0.75$, and renormalizing by $0.8$ gives $[0.625, 0.375]$.

The rule is deterministic once the sorting and the tie-breaking are fixed, and the renormalization is division by the kept mass, not by anything else. A tie at the threshold — two tokens with equal probability straddling the cutoff — needs a fixed order, or the kept set is not well defined.

The lab does not implement top-p; the extension in [DEEP_DIVE.md](DEEP_DIVE.md) asks you to, and this paragraph is the specification.

The honest summary of the mathematics is one paragraph: softmax is a ratio of exponentials, shifting all logits by a constant cancels out of that ratio, shifting by the maximum keeps every exponential at or below one, temperature divides the gaps before exponentiation, entropy measures the spread of the result, and nucleus sampling keeps the shortest prefix that reaches the threshold and divides by its mass. Everything else — top-k, seeded sampling, entropy comparisons across temperatures — is arithmetic built on these five facts.

<a name="chapter-section-9"></a>

## 9. The cost of choosing

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what choosing costs when the vocabulary is large.

Look again at the code. It touches every logit once to find the maximum, once to compute the weights, once to add them, and once to divide. That is four passes over $n$ candidates, where $n$ is the vocabulary size. The total work is $O(n)$, and the total memory is $O(n)$ for the weight list.

Here $O(n)$ means the cost grows linearly with the number of candidates $n$. There is no way to compute the exact normalizer without looking at every logit, because every logit contributes to the denominator. A vocabulary of fifty thousand tokens means fifty thousand exponentials per step, and a generation of a hundred tokens means five million exponentials. That is the price of an exact distribution, and it is paid on every step.

Greedy decoding pays the same price if it is implemented through softmax, but it does not have to be: the largest logit is the largest probability, so greedy decoding needs only the maximum, which is one pass and no exponentials at all. Sampling pays the full price, because it needs the whole distribution.

Top-k and top-p pay the full price plus a sort, which is $O(n \log n)$ if done naively, where $n$ is the number of candidates. In practice the sort is the expensive part, and production implementations avoid a full sort when $k$ is small. The teaching code does not implement top-k or top-p, and that is a deliberate boundary: the lab isolates the distribution, and the selection rule is the extension.

There is a second cost, and it is the one people forget. Sampling is stochastic, so one sample tells you almost nothing about the distribution it came from. To check empirically that a sampler matches its analytic distribution, you must draw many samples and compare frequencies with probabilities, and the sampling error shrinks only as the square root of the number of draws.

The extension asks for exactly that comparison — analytic distribution against empirical frequencies with a fixed seed — and the square-root law is why the extension needs thousands of draws, not dozens. A handful of samples that happen to look right proves nothing.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-step cost, repeated across a generation, becomes a structural problem. The response is also the same in both cases: do not just try harder. Change the structure — compute only what the decision needs, cache what does not change, and measure the sampler against the analytic distribution instead of trusting a few draws. That is what sampling engineering is.

<a name="chapter-section-10"></a>

## 10. Greedy, top-k, top-p, and temperature

Four selection rules sit on the same spectrum, and choosing between them is easier once you have seen the distribution working. They differ in one thing: how much of the distribution they are willing to use.

**Greedy decoding** always takes the most likely token. It uses one number, the maximum, and it is deterministic and reproducible. Its weakness is repetition and blindness: it never explores, and if the top token is wrong, the output is wrong with no chance of recovery. Use it for evaluation, for tests, and for any setting where the same input must give the same output.

**Temperature sampling** draws from the whole tempered distribution. It uses every probability, and the temperature sets how bold the draw is. Its weakness is the tail: at a high temperature, tokens with tiny probabilities still get drawn sometimes, and one bad draw early in a generation can derail everything after it. Use it when you want genuine variety and something downstream will select among the results.

**Top-k sampling** keeps the $k$ most likely tokens and discards the rest, then renormalizes and draws. Here $k$ is a fixed count. It cuts off the tail by count, which is simple and predictable. Its weakness is rigidity: when the distribution is sharp, $k$ tokens may include tokens with negligible probability, and when the distribution is flat, $k$ tokens may cut off tokens that deserved a chance. The right $k$ depends on the distribution, and a fixed $k$ cannot know that.

**Nucleus sampling** keeps the smallest prefix whose mass reaches $p$, then renormalizes and draws. Here $p$ is a probability threshold. It cuts off the tail by mass, which adapts to the distribution: a sharp distribution keeps few tokens, and a flat distribution keeps many. Its weakness is the threshold itself: the kept set can change abruptly when a token sits exactly on the boundary, and ties need a deterministic order.

The worked examples in Section 8 — `[0.6, 0.3, 0.1]` with $p = 0.8$ giving $[\frac{2}{3}, \frac{1}{3}]$, and `[0.5, 0.3, 0.2]` with $p = 0.75$ giving $[0.625, 0.375]$ — are the specification, and the extension asks you to implement it.

![Four dials in a row: greedy with one arrow pinned to the top token, temperature with a fan spread wide, top-k with a fence cutting at a fixed count, and top-p with a fence cutting at a mass threshold, with a pipeline arrow showing temperature first, then truncation, then the draw](../../docs/diagrams/textbook/18-four-dials.svg)
**Figure 18.4.** Four dials: greedy pins one arrow to the top token, temperature fans the whole spread, top-k fences at a fixed count, top-p fences at a mass threshold — and the pipeline runs temperature first, then truncation, then the draw. Section 10.

These four compose in practice: temperature reshapes the distribution first, and then top-k or top-p truncates it, and then a draw is made. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start greedy when you need a baseline you can reproduce. Add temperature when you need variety, and add top-p when the tail starts producing junk. Change one dial at a time, and measure the result on a held-out task, not on a single generation.

The common failure is the reverse: turning all three dials at once, liking one output, and concluding that the combination is good. A single generation is not an evaluation. Section 12, Q5, gives the experiment that replaces liking with measuring.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real generations.

> **Misunderstanding 1 — "Subtracting the maximum changes the probabilities."** No. Shifting all logits by the same constant cancels out of the softmax ratio, exactly, as Section 8 proved. The stable version and the naive version compute the same distribution. The only difference is that one of them overflows and the other does not.

> **Misunderstanding 2 — "Low temperature means the model is more accurate."** No. Low temperature means you act more boldly on the scores. The scores are unchanged, the model is unchanged, and a wrong top token stays wrong. Temperature is a policy about acting, not a measurement of quality. Section 6 is the full version of this warning.

> **Misunderstanding 3 — "High entropy means the model does not know the answer."** No. Entropy measures how spread out the distribution is, not whether the top token is right. A distribution can be flat because several tokens are genuinely good continuations, and it can be sharp because the model is confidently wrong. Entropy is uncertainty about the draw, not truth about the world.

> **Misunderstanding 4 — "Top-p keeps the tokens above a probability threshold."** No. Top-p keeps the smallest prefix whose cumulative mass reaches $p$, and the cutoff is on the running total, not on any single token's probability. For `[0.6, 0.3, 0.1]` with $p = 0.8$, the second token is kept even though its own probability, $0.3$, is far below $0.8$. Read the cumulative sum, not the individual values.

> **Misunderstanding 5 — "Sampling is the same as the distribution."** No. The distribution is a set of probabilities. A sample is one draw from it. One draw tells you almost nothing about the distribution, and a few draws that look plausible prove nothing. The extension asks you to compare empirical frequencies with analytic probabilities over thousands of seeded draws, because that comparison is the only honest check.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing a distribution by hand before trusting code.

### Q1 · Beginner: the overflow case

**Question.** Compute the distribution for logits `[1000, 1001]` at $T = 1$ by hand, and say what the naive computation does. Here $T = 1$ is the temperature.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The naive computation asks for $\exp(1000)$ and $\exp(1001)$. Both overflow: Python raises `OverflowError` for each, because the largest exponential a double can hold is around $\exp(709)$. The stable computation subtracts the maximum, $1001$. The shifted logits are $[-1, 0]$. The weights are $\exp(-1) \approx 0.3679$ and $\exp(0) = 1$. The sum is $1.3679$. Dividing gives $0.2689$ and $0.7311$.

**Answer.** About `[0.2689, 0.7311]`, and the reference implementation returns `[0.2689414213699951, 0.7310585786300049]`. The naive version raises `OverflowError`.

**What this teaches.** The subtraction is not an optimization. It is the difference between an answer and an exception. If your implementation works on small logits and crashes on `[1000, 1001]`, the subtraction is missing or is subtracting the wrong constant.

</details>

### Q2 · Calculation: temperature and entropy

**Question.** For logits `[0, 1, 2]`, compute the distribution and the entropy at $T = 0.5$, $T = 1$, and $T = 2$. Here $T$ is the temperature and the entropy is $H = -\sum_i p_i \log p_i$, where $p_i$ is the probability of outcome $i$ and $\log$ is the natural logarithm.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** At $T = 1$, the weights are $1$, $e \approx 2.7183$, and $e^2 \approx 7.3891$. The sum is $11.1073$. The probabilities are about `[0.0900, 0.2447, 0.6652]`, and the entropy is $H \approx 0.8324$ nats. At $T = 0.5$, the effective gaps double, the weights are $1$, $e^2 \approx 7.3891$, and $e^4 \approx 54.5982$, the sum is $62.9873$, the probabilities are about `[0.0159, 0.1173, 0.8668]`, and the entropy is $H \approx 0.4411$ nats.

At $T = 2$, the effective gaps halve, the weights are $1$, $e^{0.5} \approx 1.6487$, and $e^1 \approx 2.7183$, the sum is $5.3670$, the probabilities are about `[0.1863, 0.3072, 0.5065]`, and the entropy is $H \approx 1.0202$ nats. Check the trend: as $T$ rises, the top probability falls and the entropy rises toward the uniform maximum of $\log 3 \approx 1.0986$ nats.

**Answer.** $T = 0.5$: about `[0.0159, 0.1173, 0.8668]`, $H \approx 0.4411$ nats. $T = 1$: about `[0.0900, 0.2447, 0.6652]`, $H \approx 0.8324$ nats. $T = 2$: about `[0.1863, 0.3072, 0.5065]`, $H \approx 1.0202$ nats.

**What this teaches.** Temperature moves the whole distribution in one direction, and entropy is the number that makes that movement precise. If your hand computation gives an entropy above $\log 3 \approx 1.0986$ nats for three outcomes, something is wrong: no distribution over three outcomes can have more entropy than the uniform one.

</details>

### Q3 · Coding: implement and test the guard

**Question.** Implement `distribution(logits, temperature=1)` and add tests for the happy path, one boundary case, and one failure case.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): validate the inputs, subtract the maximum, exponentiate the shifted and scaled logits, and divide by the sum. The tests in [test_lab.py](test_lab.py) check the overflow case, the equal-logits case `[5, 5]` giving `[0.5, 0.5]`, the sharp case `distribution([0, 1], 0.1)[1] > 0.99`, and three failures: an empty list, a temperature of zero, and a not-a-number logit.

Add a boundary test of your own: a single logit must give probability one, because there is only one candidate and the probabilities must add up to one.

```python
def test_single_logit(self):
    assert distribution([1000]) == [1.0]
```

Trace it: the maximum is `1000`, the shifted logit is `0`, the weight is $\exp(0) = 1$, the sum is $1$, and the result is `[1.0]`. A single candidate always has probability one, whatever its logit is, and whatever the temperature is.

**What this teaches.** The guard clause is part of the contract, not decoration. A test that only checks correct values cannot catch an implementation that silently accepts an empty list or a zero temperature. Negative tests — tests that something *must* fail — are how you prove the guard works.

</details>

### Q4 · Intermediate: nucleus sampling by hand

**Question.** Probabilities `[0.6, 0.3, 0.1]`, threshold $p = 0.8$. Which tokens remain, and how are the weights normalized? Then repeat for probabilities `[0.5, 0.3, 0.2]` with $p = 0.75$. Here $p$ is the nucleus threshold.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** For the first case, walk down the sorted list accumulating mass. After the first token the total is $0.6$, which is less than $0.8$, so keep going. After the second token the total is $0.9$, which is at least $0.8$, so stop. Keep the first two tokens and discard the third.

Renormalize by dividing by the kept mass, $0.9$: the new probabilities are $\frac{0.6}{0.9} = \frac{2}{3} \approx 0.6667$ and $\frac{0.3}{0.9} = \frac{1}{3} \approx 0.3333$. For the second case, after the first token the total is $0.5$, which is less than $0.75$. After the second token the total is $0.8$, which is at least $0.75$, so stop.

Keep the first two tokens. Renormalize by dividing by $0.8$: the new probabilities are $\frac{0.5}{0.8} = 0.625$ and $\frac{0.3}{0.8} = 0.375$.

**Answer.** First case: keep the first two tokens, renormalized to about `[0.6667, 0.3333]`. Second case: keep the first two tokens, renormalized to `[0.625, 0.375]`.

**What this teaches.** The cutoff is on the cumulative sum, and the renormalization divides by the kept mass. If you divided by one instead of by the kept mass, the result would not add up to one, and it would not be a distribution at all. A tie at the threshold needs a deterministic order, or the kept set is not well defined.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that a temperature or top-p setting actually helps, rather than merely changing the output?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a set of logits — the same prompts, the same model, the same scores — and sweep temperature, $k$, and $p$ on those frozen logits, one variable at a time. For each setting, compare the analytic distribution with the empirical frequencies from a fixed-seed sampler over thousands of draws, and report the entropy.

That much establishes mechanism behavior: the sampler matches the distribution it claims to implement. It says nothing about task quality, and that is the point. To measure task quality, run a separate held-out generation evaluation: the same prompts, the same settings, scored by a task metric that does not depend on the sampling parameters.

Report both numbers side by side, and let the task owner decide the trade-off. Test the edges too: huge logits, invalid temperature ranges, ties at the top-p threshold, and an empty candidate set after masking.

**Limits.** Frozen logits establish mechanism behavior, not live-model quality. A setting that looks good on frozen scores can still fail on a real model whose logits shift with the sampling history, because each sampled token changes the next step's logits. A sweep that ignores that feedback loop measures a single step, not a generation. State these limits in the report, alongside the results, and do not present single-step numbers as evidence about whole generations.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Softmax turns logits into probabilities, and subtracting the maximum before exponentiating gives the same probabilities without the overflow. Temperature divides the gaps between logits, so low temperature sharpens the distribution and high temperature flattens it, without ever reordering the candidates or changing what the model knows. Entropy measures how spread out the result is, in nats, and it is a property of the distribution, not a verdict on the top token.

Greedy decoding is reproducible and narrow, temperature sampling is diverse and noisy, top-k cuts the tail by count, and top-p cuts it by mass. The implementation is seven lines: validate, subtract the maximum, exponentiate, divide by the sum. And the sampler is not the distribution: one draw proves nothing, and only a seeded comparison of empirical frequencies against analytic probabilities over thousands of draws can show that a sampler does what it claims.

**Self-check.** Can you compute the distribution for `[1000, 1001]` by hand, and say why the naive version raises `OverflowError`? Can you explain why a temperature of $0.1$ makes `[0, 1]` almost deterministic, and why that is not evidence that the model is sure? Can you work out the nucleus set for `[0.6, 0.3, 0.1]` with $p = 0.8$, and write a new assertion, add it to the tests, and show it failing on an incorrect implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 18-sampling --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into top-p, seeded sampling, and a layered research experiment. Lesson 19 turns the distribution into a stream — the point where the probabilities leave the model one piece at a time, and the receiver has to put them back together.

[//]: # (Primary reading: Stanford CS336, https://stanford-cs336.github.io/spring2025/ — recorded 2026-12-13; the lab uses only the stable-softmax and sampling definitions from that course.)
