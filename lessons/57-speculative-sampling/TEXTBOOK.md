# Speculative sampling: why a wrong draft cannot bias the target

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 01–05, 18 (sampling), and basic probability — what a distribution is, what it means to sample from one, and what conditional probability means

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-9)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have computed the correction by hand and verified it with code. Second pass: Sections 5–8, then run the research experiment in [research.py](research.py) and change one variable at a time.

The proof in Section 4 is the reason the engineering in Sections 7 and 8 exists. Read it before the cost model, or the cost model will look like a speedup claim instead of what it is: a hypothesis with assumptions attached.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A draft that is too eager](#chapter-section-1)
- [2. Two distributions, three quantities](#chapter-section-2)
- [3. One complete example, by hand](#chapter-section-3)
- [4. The proof: accepted plus residual equals the target](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. The experiment: four drafts, one target](#chapter-section-5)
- [6. The code, line by line](#chapter-section-6)
- [7. From one token to a block: what acceptance buys](#chapter-section-7)
- [8. Five misunderstandings](#chapter-section-8)

**Practice and mastery**

- [9. Worked exercises with full solutions](#chapter-section-9)
- [10. Summary and next step](#chapter-section-10)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A draft that is too eager

What happens at the two extremes: the draft exactly matches the target, or proposes only tokens the target never emits?

![Three-panel example: Exact match — p = q — Every draft proposal is accepted / Partial overlap — p = (½,½), q = (1,0) — Accept half; on rejection emit token 2 / Disjoint supports — p = (0,1), q = (1,0) — Reject every draft, emit the target token](../../docs/diagrams/textbook/57-mobile-example.svg)
**Figure 57.1.** Reject every draft, emit the target token.

Imagine you run a translation agency. A junior translator drafts translations quickly and cheaply. A senior translator is accurate but slow and expensive. You would like the junior's speed with the senior's quality, so you try an obvious scheme: let the junior draft, let the senior check, and keep whatever the senior approves.

That scheme has a trap, and it is the trap this chapter is about. If the senior simply accepts the junior's drafts most of the time, the final output is mostly the junior's work — which is not the senior's quality at all. The output distribution has drifted toward the draft. The senior's approval is not a filter that preserves her judgment; it is a filter that mostly lets the junior through.

Speculative decoding has the same structure, with models instead of translators. A small draft model proposes tokens quickly. A large target model checks them. If the target merely accepted the draft's tokens, the output would follow the draft's distribution, not the target's — and the whole point of using the large model would be lost.

The fix is a correction step: when the target rejects a draft token, it does not simply discard it. It draws a replacement from a carefully constructed residual distribution, and the residual is designed so that the final output follows the target distribution *exactly*.

> **Key idea.** Rejection is not enough. If you only reject bad drafts, the survivors are still biased toward the draft. You must also repair the rejected mass — and the repair distribution is forced, not a free choice, by the requirement that the final output equal the target.

That sentence is the whole chapter. Everything after it is the arithmetic of the repair, the proof that it works, and the honest accounting of what it does and does not buy you.

<a name="chapter-section-2"></a>

## 2. Two distributions, three quantities

Before any code, fix the notation. There are two distributions over the same vocabulary of tokens:

- $p(x)$ is the **target distribution**: the probability the large model assigns to token $x$. This is the distribution the output must follow. It is the ground truth for this chapter.
- $q(x)$ is the **draft distribution**: the probability the small model assigns to token $x$. This is the distribution proposals are drawn from. It can be wrong — that is the entire premise.

Both are distributions, so each sums to 1 over all tokens $x$, and each value lies between 0 and 1. The draft $q$ is cheap to sample from; the target $p$ is expensive to evaluate. The algorithm's job is to produce samples from $p$ while doing as little expensive work as possible.

The algorithm has one step and one correction. First, draw a proposal $x$ from the draft $q$. Then accept it with probability:

$$A(x) = \min\left(1, \frac{p(x)}{q(x)}\right)$$

Here $A(x)$ is the acceptance probability for the proposed token $x$, $p(x)$ is the target probability of $x$, and $q(x)$ is the draft probability of $x$. Read it as a comparison: if the target likes $x$ at least as much as the draft does ($p(x) \ge q(x)$), the ratio is at least 1, the minimum caps it at 1, and the proposal is always accepted.

If the target likes $x$ less than the draft does ($p(x) < q(x)$), the proposal is accepted only with probability $p(x) / q(x)$ — the draft over-proposed $x$, and the acceptance probability trims the excess.

Note the division. It is safe, because $x$ was drawn from $q$, so $q(x) > 0$ for every $x$ that can ever be proposed. A token the draft never proposes ($q(x) = 0$) never reaches the division at all. That detail matters for the code in Section 6.

From the acceptance rule, three quantities follow. First, the **accepted mass** at token $x$: the proposal $x$ occurs with probability $q(x)$, and is accepted with probability $A(x)$, so the mass that survives at $x$ is:

$$a(x) = q(x) A(x) = \min(p(x), q(x))$$

Here $a(x)$ is the accepted mass at token $x$ (the probability that the algorithm outputs $x$ by accepting the draft's proposal), $q(x)$ is the draft probability, $A(x)$ is the acceptance probability from the rule above, and $\min(p(x), q(x))$ is the smaller of the target and draft probabilities. The equality $q(x) \min(1, p(x)/q(x)) = \min(p(x), q(x))$ is one line: if $p(x) \ge q(x)$ the minimum is 1 and $a(x) = q(x)$; if $p(x) < q(x)$ the minimum is $p(x)/q(x)$ and $a(x) = p(x)$.

Second, the **total acceptance probability** $\alpha$, the chance that a proposal is accepted at all:

$$\alpha = \sum_x \min(p(x), q(x))$$

Here $\alpha$ is the overall acceptance probability (a single number between 0 and 1), the sum runs over all tokens $x$, and $\min(p(x), q(x))$ is the accepted mass at each token from the formula above. This one number summarizes how good the draft is: $\alpha = 1$ means the draft is perfect, $\alpha$ near 0 means the draft is nearly useless.

Third, the **total variation distance** between the two distributions:

$$\mathrm{TV}(p, q) = \frac{1}{2} \sum_x |p(x) - q(x)|$$

Here $\mathrm{TV}(p, q)$ is the total variation distance between $p$ and $q$ (a number between 0 and 1 measuring how different the two distributions are), $p(x)$ and $q(x)$ are the target and draft probabilities of token $x$, and $|p(x) - q(x)|$ is the absolute difference at each token. The factor $1/2$ normalizes the sum so that the distance between two distributions that share no support is exactly 1.

These three quantities are tied together by one identity, which Section 4 proves and Section 5 uses:

$$\alpha = 1 - \mathrm{TV}(p, q)$$

Here $\alpha$ is the total acceptance probability defined above, and $\mathrm{TV}(p, q)$ is the total variation distance defined above. In words: the fraction of proposals you keep equals one minus the distance between the draft and the target. A draft that is close to the target is accepted almost always; a draft that is far from the target is rejected almost always. There is no way around this — it is arithmetic, not a tuning problem.

![Three steps: draw from q, accept with min(1, p/q), sample the residual](../../docs/diagrams/textbook/57-concept.svg)

**Figure 57.2.** Draw from the draft $q$, accept with probability $\min(1, p/q)$, and on rejection sample from the residual. The correction preserves the target despite the draft's mismatch.

<a name="chapter-section-3"></a>

## 3. One complete example, by hand

Two tokens. The target is $p = [0.8, 0.2]$ and the draft is $q = [0.5, 0.5]$. Here $p$ is the target distribution (token 0 has probability 0.8, token 1 has probability 0.2), and $q$ is the draft distribution (both tokens have probability 0.5). The draft is a fair coin; the target is heavily biased toward token 0. If you sampled from the draft directly, token 0 would appear half the time instead of four-fifths of the time — a large error. Watch the correction fix it.

**Step 1 — acceptance probabilities.** For token 0: $p(0) / q(0) = 0.8 / 0.5 = 1.6$, so $A(0) = \min(1, 1.6) = 1$. Every proposal of token 0 is accepted. For token 1: $p(1) / q(1) = 0.2 / 0.5 = 0.4$, so $A(1) = \min(1, 0.4) = 0.4$. Proposals of token 1 are accepted only 40% of the time. Here $A(0)$ and $A(1)$ are the acceptance probabilities for the two tokens, and $p$ and $q$ are the target and draft probabilities.

**Step 2 — accepted mass.** The accepted mass at token 0 is $a(0) = q(0) A(0) = 0.5 \times 1 = 0.5$. At token 1 it is $a(1) = q(1) A(1) = 0.5 \times 0.4 = 0.2$. Total accepted mass: $\alpha = 0.5 + 0.2 = 0.7$. Here $a(0)$ and $a(1)$ are the accepted masses, and $\alpha = 0.7$ is the total acceptance probability — 70% of proposals survive.

**Step 3 — rejected mass and the residual.** The total rejected mass is $R = 1 - \alpha = 0.3$. Here $R$ is the rejection probability (the chance that a proposal is rejected, forcing a resample). All of it must be repaired. The residual distribution is the positive part of $p - q$, normalized:

$$r(x) = \frac{\max(p(x) - q(x), 0)}{R}$$

Here $r(x)$ is the residual probability of token $x$ (the distribution the replacement is drawn from after a rejection), $\max(p(x) - q(x), 0)$ is the positive part of the difference between target and draft at $x$ (zero wherever the draft already over-proposes), and $R$ is the total rejected mass from above, which normalizes the residual so it sums to 1.

Compute it: $p - q = [0.8 - 0.5, 0.2 - 0.5] = [0.3, -0.3]$. The positive part is $[0.3, 0]$. Divide by $R = 0.3$: $r = [1, 0]$. Every replacement is token 0. That makes sense: token 1 was over-proposed by the draft, so the repair never produces token 1; token 0 was under-proposed, so the repair always produces token 0.

**Step 4 — the final distribution.** The final probability of token 0 is the accepted mass plus the rejected mass times the residual: $0.5 + 0.3 \times 1 = 0.8$. For token 1: $0.2 + 0.3 \times 0 = 0.2$. The final distribution is $[0.8, 0.2]$ — exactly $p$. The draft's error has been completely removed, not approximately, but exactly.

![Three steps: accepted mass .5 and .2, rejected mass .3, final mass .8 and .2](../../docs/diagrams/textbook/57-worked.svg)

**Figure 57.3.** With $p = [0.8, 0.2]$ and $q = [0.5, 0.5]$: accepted mass $0.5$ and $0.2$, rejected mass $0.3$, final mass $0.8$ and $0.2$.

Now the comparison that makes the correction's value concrete. Without the correction — sampling from the draft and accepting everything — token 0 would appear with probability 0.5 instead of 0.8, an absolute error of 0.3. With the correction, the error is exactly zero. The correction does not reduce the draft's bias. It eliminates it.

![Two cups: accepted mass plus repair reaching the target line](../../docs/diagrams/textbook/57-cups.svg)

**Figure 57.4.** Accepted mass pours in first, then the residual repair on top, until each cup reaches its dashed target line p(x): 0.5 + 0.3 = 0.8 for token 0, 0.2 + 0 = 0.2 for token 1.

<a name="chapter-section-4"></a>

## 4. The proof: accepted plus residual equals the target

Section 3 showed the mechanism working on one example. This section proves it works for every $p$ and $q$. The proof has three steps, and each step is one line of arithmetic. No step is allowed to wave its hands.

**Step 1 — the acceptance identity.** The total acceptance probability equals one minus the total variation distance:

$$\alpha = 1 - \mathrm{TV}(p, q)$$

Here $\alpha = \sum_x \min(p(x), q(x))$ is the total acceptance probability, and $\mathrm{TV}(p, q) = \frac{1}{2} \sum_x |p(x) - q(x)|$ is the total variation distance. Why is this true? Split the vocabulary into two sets: tokens where $p(x) \ge q(x)$ and tokens where $p(x) < q(x)$. On the first set, $\min(p(x), q(x)) = q(x)$ and $|p(x) - q(x)| = p(x) - q(x)$.

On the second set, $\min(p(x), q(x)) = p(x)$ and $|p(x) - q(x)| = q(x) - p(x)$. Now use the fact that both distributions sum to 1: the total amount by which $p$ exceeds $q$ (summed over the first set) must equal the total amount by which $q$ exceeds $p$ (summed over the second set), because the surpluses and deficits of two distributions that both sum to 1 must balance.

Call that common amount $D$. Then $\sum_x |p(x) - q(x)| = 2D$, so $\mathrm{TV}(p, q) = D$. And $\alpha = \sum_x \min(p(x), q(x)) = 1 - D$, because at each token the minimum is the shared part, and the shared parts plus the excess $D$ make up the whole distribution. Hence $\alpha = 1 - \mathrm{TV}(p, q)$.

**Step 2 — the rejection mass equals the distance.** The total rejected mass is:

$$R = 1 - \alpha = \mathrm{TV}(p, q)$$

Here $R$ is the total rejected mass (the probability that a proposal is rejected), $\alpha$ is the total acceptance probability from Step 1, and $\mathrm{TV}(p, q)$ is the total variation distance. This is immediate from Step 1: whatever is not accepted is rejected, and the accepted fraction is one minus the distance. It also tells you what the residual has to repair: exactly $\mathrm{TV}(p, q)$ worth of probability mass, no more and no less.

**Step 3 — the final mass at each token is $p(x)$.** The final probability of token $x$ has two contributions: the accepted mass at $x$, and the rejected mass times the residual at $x$:

$$\text{final}(x) = \min(p(x), q(x)) + R \cdot r(x)$$

Here $\text{final}(x)$ is the probability that the algorithm ultimately outputs token $x$, $\min(p(x), q(x))$ is the accepted mass at $x$, $R$ is the total rejected mass, and $r(x) = \max(p(x) - q(x), 0) / R$ is the residual probability at $x$. Substitute the residual:

$$\text{final}(x) = \min(p(x), q(x)) + \max(p(x) - q(x), 0)$$

Here the second term is the unnormalized residual: the positive part of $p(x) - q(x)$. Now consider the two cases. If $p(x) \ge q(x)$, then $\min(p(x), q(x)) = q(x)$ and $\max(p(x) - q(x), 0) = p(x) - q(x)$, so the sum is $q(x) + p(x) - q(x) = p(x)$. If $p(x) < q(x)$, then $\min(p(x), q(x)) = p(x)$ and $\max(p(x) - q(x), 0) = 0$, so the sum is $p(x) + 0 = p(x)$. In both cases, $\text{final}(x) = p(x)$.

That completes the proof. The algorithm outputs token $x$ with probability exactly $p(x)$, for every token $x$ and every pair of distributions $p$ and $q$. The draft can be arbitrarily bad — it can propose the wrong token almost always — and the output distribution is still exactly the target. What changes with a bad draft is not the correctness but the cost: more rejections mean more wasted draft work and more resampling, which is the subject of Section 7.

> **Key idea.** The proof has no approximation in it. The residual is not a heuristic that happens to work well; it is the unique repair that makes the arithmetic close. The identity $\min(p, q) + (p - q)_+ = p$ is doing all the work, and it holds token by token, which is why the result is exact rather than approximate.

Two edge cases complete the picture. If $q = p$, then $\min(p, q) = p$ everywhere, so $\alpha = 1$ and $R = 0$: rejection never occurs, and the residual is never sampled. (In code, the residual would have total mass zero, so sampling from it would be undefined — but the code never reaches that branch, because acceptance is certain.)

If $q(x) = 0$ for some token $x$, that token is never proposed, its accepted mass is $\min(p(x), 0) = 0$, and all of its target mass $p(x)$ arrives through the residual, since $\max(p(x) - 0, 0) = p(x)$. The proof covers both cases without modification, because both are just instances of the two-case argument above.

<a name="chapter-section-5"></a>

## 5. The experiment: four drafts, one target

The research code in [research.py](research.py) tests the proof empirically. It fixes the target $p = [0.8, 0.2]$ and tries four drafts of increasing badness, running 20,000 trials for each with seed 42:

| Draft $q$ | Expected acceptance $\alpha$ | Observed acceptance | Observed $p_0$ |
|---|---:|---:|---:|
| $[0.8, 0.2]$ | 1.000 | 1.00000 | 0.80135 |
| $[0.5, 0.5]$ | 0.700 | 0.69635 | 0.79760 |
| $[0.2, 0.8]$ | 0.400 | 0.39780 | 0.80520 |
| $[0, 1]$ | 0.200 | 0.19735 | 0.80265 |

Here $p = [0.8, 0.2]$ is the target distribution (fixed for all four rows), $q$ is the draft distribution (varying by row), $\alpha$ is the expected acceptance probability $\sum_x \min(p(x), q(x))$, "observed acceptance" is the fraction of the 20,000 proposals actually accepted, and "observed $p_0$" is the fraction of the 20,000 outputs that were token 0 (the target value is 0.8 in every row). Run it yourself from the repository root:

```bash
python lessons/57-speculative-sampling/research.py
```

Two things deserve attention in this table. First, the observed acceptance tracks the expected acceptance closely in every row: the largest deviation is $0.7 - 0.69635 = 0.00365$, which is about one standard error. For a binomial proportion with $n = 20000$ trials and true probability $0.7$, the standard error is $\sqrt{0.7 \times 0.3 / 20000} \approx 0.00324$.

Here $n$ is the number of trials, $0.7$ is the true acceptance probability, and $0.00324$ is the standard error (the typical size of the random fluctuation). The observed deviations are exactly the size that random sampling produces — no more, no less.

Second, and more importantly, the observed $p_0$ is close to 0.8 in *every* row — including the last row, where the draft proposes token 1 every single time and only 20% of proposals are accepted. The standard error for $p_0$ is $\sqrt{0.8 \times 0.2 / 20000} \approx 0.00283$, where $0.8$ is the true probability of token 0 and $20000$ is the number of trials.

The largest deviation in the table is $0.8052 - 0.8 = 0.0052$, under two standard errors. The draft's quality changes the acceptance rate dramatically (1.0 down to 0.2) and changes the output distribution not at all. That is the proof of Section 4, visible as data.

The last row is worth a slow look, because it is the most extreme case. With $q = [0, 1]$, the draft always proposes token 1. The target assigns token 1 probability $0.2$, so $A(1) = \min(1, 0.2/1) = 0.2$: one proposal in five is accepted, producing token 1. The other four proposals in five are rejected, and the residual is $[1, 0]$ — every replacement is token 0.

Final: token 0 arises only through rejection, with probability $R \times r(0) = 0.8 \times 1 = 0.8$, and token 1 arises only through acceptance, with probability $0.2$. The output is $[0.8, 0.2]$ even though the draft never once proposed token 0. The residual is doing all the work, and it is doing it exactly.

![Theoretical acceptance for the four drafts: 1, 0.7, 0.4, 0.2](../../docs/diagrams/textbook/57-quantitative.svg)

**Figure 57.5.** Expected acceptance $\sum_x \min(p(x), q(x)) = 1 - \mathrm{TV}(p, q)$ for the four drafts. This is acceptance, not hardware speedup.

Read the figure carefully: it shows the *expected acceptance* for the four drafts — $1$, $0.7$, $0.4$, $0.2$ — falling as the draft moves away from the target. It is a chart of $\alpha = 1 - \mathrm{TV}(p, q)$, not a benchmark. Nothing in this chapter measures wall-clock speedup, and the caption says so. Acceptance is a probability; speedup is a property of an engine, and Section 7 explains why the two are not the same number.

<a name="chapter-section-6"></a>

## 6. The code, line by line

The research code is short enough to read whole. Here it is, from [research.py](research.py):

```python
import random,math

def draw(weights,rng):
    total=sum(weights)
    if total<=0:raise ValueError("zero mass")
    x=rng.random()*total
    acc=0.
    for i,w in enumerate(weights):
        acc+=w
        if x<acc:return i
    return max(i for i,w in enumerate(weights) if w>0)

def sample(p,q,rng):
    x=draw(q,rng)
    if rng.random()<min(1,p[x]/q[x]):
        return x,True
    return draw([max(a-b,0) for a,b in zip(p,q)],rng),False
```

`draw(weights, rng)` samples an index with probability proportional to `weights`. Here `weights` is a list of non-negative numbers (they need not sum to 1), `rng` is the random number generator, `total` is the sum of the weights, and the returned index `i` is chosen with probability `weights[i] / total`. The mechanism is inverse-transform sampling: draw a uniform number `x` in $[0, \text{total})$, walk the cumulative sums, and return the first index whose cumulative sum exceeds `x`.

The final `return` is a floating-point safety net: if rounding makes `x` land exactly on the boundary, it returns the last index with positive weight rather than falling off the end.

`sample(p, q, rng)` is one step of speculative sampling. Here `p` is the target distribution, `q` is the draft distribution, and `rng` is the random number generator. It draws a proposal `x` from `q`, then accepts it with probability $\min(1, p[x]/q[x])$ — the rule from Section 2, implemented as a coin flip `rng.random() < min(1, p[x]/q[x])`.

Note that `q[x] > 0` is guaranteed, because `draw` only returns indices with positive weight; the division can never be by zero. On rejection it draws from the unnormalized residual `[max(a-b, 0) for a, b in zip(p, q)]` — the positive part of $p - q$ — and `draw` normalizes it implicitly by dividing by its total.

The returned boolean records whether the proposal was accepted (`True`) or the output came from the residual (`False`). That boolean is not a judgment about the token: a rejected proposal can still produce the "right" token through the residual, and an accepted proposal is just a proposal that survived.

The lab exercise in [exercise.py](exercise.py) asks for the other half of the mechanism: `correction(p, q)`, which returns the accepted mass and the residual mass as two lists. The reference implementation in [solution.py](solution.py) is:

```python
def correction(p,q):
    import math
    if not p or len(p)!=len(q) or any(not math.isfinite(x) or x<0 for x in (*p,*q)) or not all(math.isclose(sum(x),1,abs_tol=1e-9) for x in (p,q)):
        raise ValueError("invalid distributions")
    return [min(a,b) for a,b in zip(p,q)],[max(0,a-b) for a,b in zip(p,q)]
```

The validation is the contract. Here `p` and `q` are the target and draft distributions, and the check rejects: an empty distribution; distributions of different lengths; any negative or non-finite entry; and any distribution whose entries do not sum to 1 within $10^{-9}$. Each condition protects a step of the proof: negative entries would break the "positive part" logic, mismatched lengths would make the element-wise operations meaningless, and entries that do not sum to 1 would make the identity $\alpha = 1 - \mathrm{TV}(p, q)$ false, because that identity used the fact that both distributions sum to 1.

The tolerance $10^{-9}$ is there because floating-point sums of probabilities are rarely exactly 1; it is a tolerance for roundoff, not permission to pass in something that is not a distribution.

The return value is two lists: `[min(a, b) for a, b in zip(p, q)]` is the accepted mass $a(x) = \min(p(x), q(x))$ at each token, and `[max(0, a-b) for a, b in zip(p, q)]` is the *unnormalized* residual $\max(p(x) - q(x), 0)$. Note that the residual is returned unnormalized — its entries sum to $R$, not to 1.

The caller divides by $R$ to get the sampling distribution $r(x)$, or passes the unnormalized list to `draw`, which normalizes implicitly. The test in [test_lab.py](test_lab.py) checks the arithmetic directly: for $p = [0.8, 0.2]$ and $q = [0.5, 0.5]$, the accepted masses sum to $0.7$, the residual masses sum to $0.3$, and element-wise $a(x) + r(x) = p(x)$ — the identity from Section 4, written as an assertion.

Try the edge cases by hand before running the tests:

```python
correction([1.0, 0.0], [1.0, 0.0])   # ([1.0, 0.0], [0, 0]) — identical: accept everything
correction([0.8, 0.2], [0.5, 0.5])   # ([0.5, 0.2], [0.3, 0]) — the worked example
```

The first case is $q = p$: acceptance is certain, the residual is all zeros, and the code's `draw` would raise `"zero mass"` if it were ever called on it — but `sample` never calls it, because rejection never happens. The second case is the worked example from Section 3. Run the lab with `python scripts/check.py 57-speculative-sampling --exercise`.

<a name="chapter-section-7"></a>

## 7. From one token to a block: what acceptance buys

So far everything has been about a single token. Real speculative decoding works on blocks: the draft proposes $\gamma$ tokens in a row, where $\gamma$ is the draft length (the number of tokens the draft generates before the target checks them), and the target verifies all of them in one forward pass.

If the first $k$ proposals are accepted and the $(k+1)$-th is rejected, the output keeps the first $k$ and the target samples a replacement for position $k+1$ from the residual — exactly the single-token correction, applied at the first point of disagreement. If all $\gamma$ proposals are accepted, the target samples one extra token, the **bonus token**, from its own distribution at the new position.

Either way, one target forward pass produces at least one token and at most $\gamma + 1$.

How many tokens does one target pass produce on average? Answer this under a teaching assumption: suppose each draft token is accepted independently with the same probability $\alpha$, where $\alpha$ is the per-token acceptance probability from Section 2. Then the number of accepted drafts is the number of successes before the first failure in a sequence of $\gamma$ trials, and the expected number of tokens produced — accepted drafts plus the bonus token — is:

$$E[T] = \frac{1 - \alpha^{\gamma+1}}{1 - \alpha}$$

Here $E[T]$ is the expected number of tokens produced by one target forward pass, $\alpha$ is the per-token acceptance probability, and $\gamma$ is the number of draft tokens proposed per block. The derivation is a geometric series: the probability that at least $k$ drafts are accepted is $\alpha^k$, so the expected count is $\sum_{k=0}^{\gamma} \alpha^k = (1 - \alpha^{\gamma+1}) / (1 - \alpha)$.

Check the extremes: if $\alpha = 1$ (a perfect draft), the formula's limit is $\gamma + 1$ tokens per pass — every draft accepted, plus the bonus. If $\alpha = 0$ (a useless draft), $E[T] = 1$ — the first draft is always rejected, and the target's replacement is the only token produced. The formula interpolates between those poles.

Plug in the numbers from Section 5, where $\alpha = 0.7$ for the $[0.5, 0.5]$ draft:

| Draft length $\gamma$ | $E[T]$ tokens per target pass |
|---:|---:|
| 1 | 1.70 |
| 2 | 2.19 |
| 4 | 2.77 |
| 8 | 3.20 |

Here $E[T]$ is the expected tokens per target pass from the formula above, $\alpha = 0.7$ is the per-token acceptance probability, and $\gamma$ is the draft length. The gains flatten quickly: going from $\gamma = 4$ to $\gamma = 8$ buys only $0.43$ extra tokens, because the chance of eight consecutive acceptances is $\alpha^8 \approx 0.058$. Longer drafts cost more draft work for less and less additional return.

Now the cost model. Let $c$ be the cost of generating one draft token, measured in units where one target forward pass costs 1. Here $c$ is the draft-to-target cost ratio (for example, $c = 0.05$ means the draft costs 5% of the target per token). One block costs $\gamma c + 1$ (drafting $\gamma$ tokens plus one target verification), and produces $E[T]$ tokens, so the speedup over plain autoregressive decoding — which produces 1 token per target pass — is:

$$\text{speedup} \approx \frac{E[T]}{1 + \gamma c}$$

Here $\text{speedup}$ is the ratio of tokens per unit cost with speculative decoding to tokens per unit cost without it, $E[T]$ is the expected tokens per target pass from the formula above, $\gamma$ is the draft length, and $c$ is the draft-to-target cost ratio. With $\alpha = 0.7$ and $c = 0.05$: $\gamma = 4$ gives $2.77 / 1.20 \approx 2.31$, and $\gamma = 8$ gives $3.20 / 1.40 \approx 2.29$ — the longer draft is no faster, because the extra draft cost eats the extra tokens.

With a bad draft, $\alpha = 0.2$ and $c = 0.05$: $\gamma = 8$ gives $E[T] = 1.25$ and speedup $1.25 / 1.40 \approx 0.89$ — *slower* than not speculating at all. And with a more expensive draft, $c = 0.1$ and $\alpha = 0.7$: $\gamma = 4$ gives $2.77 / 1.40 \approx 1.98$.

> **Key idea.** Acceptance is not speedup. The acceptance probability $\alpha$ is a property of two distributions; speedup is a property of a cost model with three parameters ($\alpha$, $\gamma$, $c$). A high acceptance rate with an expensive draft, or a long draft with a mediocre acceptance rate, can both be slower than the baseline. Anyone who quotes an acceptance rate as a speedup has skipped the denominator.

Three warnings keep this section honest. First, the independence assumption — each draft token accepted independently with the same $\alpha$ — is a teaching simplification. In reality, acceptance depends on context: a draft that is wrong early is often wrong late, and acceptance probabilities vary by position and by content.

The formula is a model for reasoning, not a measurement. Second, the cost model ignores verification overhead, memory bandwidth, batching, and the fact that the target's forward pass on a block is not exactly the same cost as on a single token. Third, and most importantly, nothing in this chapter measures any of these numbers on real hardware.

The $2.31$ above is arithmetic on a model, not a benchmark. A real speedup claim needs a real engine, a fixed draft and target, warm-up runs, and measured latency — and the measurement would still only apply to that engine on that workload.

![Three baskets collecting tokens as the draft gets longer](../../docs/diagrams/textbook/57-baskets.svg)

**Figure 57.6.** As the draft gets longer (γ = 2 → 4 → 8), the α = 0.7 basket fills fast and then stops at E[T] ≈ 3.20, the α = 0.4 basket fills halfway (E[T] ≈ 1.67), and the α = 0.2 basket holds barely one token (E[T] ≈ 1.25).

<a name="chapter-section-8"></a>

## 8. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money or real correctness.

> **Misunderstanding 1 — "Accept the draft when it looks good enough."** No. "Looks good enough" is not a rule. The acceptance probability $\min(1, p(x)/q(x))$ is forced by the requirement that the output equal $p$ exactly. Any other acceptance rule — a fixed threshold, a heuristic, a vibe — produces a different output distribution, and the difference is bias, not noise. The rule is not a tuning knob; it is the proof.

> **Misunderstanding 2 — "High acceptance means a big speedup."** No. Acceptance $\alpha$ is a probability; speedup is $E[T] / (1 + \gamma c)$, which also depends on the draft length $\gamma$ and the cost ratio $c$. Section 7 shows a case with $\alpha = 0.2$ where speculative decoding is slower than the baseline, and a case with $\alpha = 0.7$ where doubling the draft length adds nothing. Quote the cost model, not the acceptance rate.

> **Misunderstanding 3 — "Rejection fixes the bias."** No. Rejection alone does not fix anything — it only removes mass. If you reject bad drafts and stop there, the output is the accepted mass renormalized, which is $\min(p, q) / \alpha$: still biased toward the draft. The bias is fixed by the *residual*: the rejected mass $R$ must be redistributed according to $(p - q)_+ / R$. Rejection without resampling is a different algorithm, and a wrong one.

> **Misunderstanding 4 — "A bad draft can break the output."** No. The proof in Section 4 holds for every $p$ and $q$, including a draft that proposes the wrong token every time. The experiment's worst row ($q = [0, 1]$, acceptance $0.2$) still produced observed $p_0 = 0.80265$ against a target of $0.8$. A bad draft costs time, not correctness. That is the entire point of the correction: correctness is unconditional, and only efficiency depends on draft quality.

> **Misunderstanding 5 — "This single-token proof is the whole of speculative decoding."** No. The single-token proof is the core, but a real system verifies blocks, conditions both distributions on the accepted prefix, handles the bonus token, and manages the draft's KV cache across rejections. The multi-token extension needs conditional distributions $p(\cdot \mid \text{prefix})$ and $q(\cdot \mid \text{prefix})$ at each position, and the proof must be re-applied at each step of the block. The idea generalizes; the bookkeeping does not disappear.

<a name="chapter-section-9"></a>

## 9. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of proving a sampling claim by hand before trusting code that implements it.

### Q1 · Beginner: compute by hand

**Question.** Target $p = [0.8, 0.2]$, draft $q = [0.5, 0.5]$. Compute the acceptance probabilities, the accepted mass, the rejection mass, the residual, and the final distribution.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Acceptance: $A(0) = \min(1, 0.8/0.5) = \min(1, 1.6) = 1$; $A(1) = \min(1, 0.2/0.5) = \min(1, 0.4) = 0.4$. Accepted mass: $a(0) = 0.5 \times 1 = 0.5$; $a(1) = 0.5 \times 0.4 = 0.2$. Total acceptance: $\alpha = 0.7$. Rejection: $R = 0.3$. Residual: $p - q = [0.3, -0.3]$, positive part $[0.3, 0]$, normalized by $R = 0.3$ gives $r = [1, 0]$. Final: token 0 gets $0.5 + 0.3 \times 1 = 0.8$; token 1 gets $0.2 + 0.3 \times 0 = 0.2$.

**Answer.** Accepted $[0.5, 0.2]$, rejected $0.3$, residual $[1, 0]$, final $[0.8, 0.2] = p$.

**What this teaches.** The residual is not a free parameter. It is determined by $p - q$: wherever the draft over-proposes, the residual is zero; wherever it under-proposes, the residual repairs exactly the deficit.

</details>

### Q2 · Calculation: acceptance equals one minus total variation

**Question.** For $p = [0.8, 0.2]$ and $q = [0.2, 0.8]$, compute $\mathrm{TV}(p, q)$ and $\alpha$ directly, and verify $\alpha = 1 - \mathrm{TV}(p, q)$.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The absolute differences are $|0.8 - 0.2| = 0.6$ and $|0.2 - 0.8| = 0.6$. Their sum is $1.2$, and half of it is $\mathrm{TV}(p, q) = 0.6$. The accepted masses are $\min(0.8, 0.2) = 0.2$ and $\min(0.2, 0.8) = 0.2$, so $\alpha = 0.4$. Check: $1 - \mathrm{TV}(p, q) = 1 - 0.6 = 0.4 = \alpha$. The experiment agrees: the observed acceptance for this draft is $0.3978$ over 20,000 trials, against an expected $0.4$.

**Answer.** $\mathrm{TV}(p, q) = 0.6$, $\alpha = 0.4$, and $0.4 = 1 - 0.6$.

**What this teaches.** Total variation distance is not an abstract metric here; it is the rejection rate. The further the draft is from the target, the more work is thrown away — and the identity makes that quantitative before any code runs.

</details>

### Q3 · Coding: implement and test the correction

**Question.** Implement `correction(p, q)` from scratch, then write tests for the worked example, the identical-distributions case, and an invalid input.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The implementation returns the accepted mass $[\min(a, b)]$ and the unnormalized residual $[\max(0, a - b)]$, after validating that both inputs are non-empty, equal-length, non-negative, finite, and sum to 1 within $10^{-9}$. The tests from [test_lab.py](test_lab.py):

```python
from solution import correction

a, r = correction([.8, .2], [.5, .5])
assert abs(sum(a) - .7) < 1e-9
assert abs(sum(r) - .3) < 1e-9
for x, y, z in zip(a, r, [.8, .2]):
    assert abs(x + y - z) < 1e-9

assert correction([1., 0.], [1., 0.]) == ([1., 0.], [0, 0])
try:
    correction([.2], [1.])
except ValueError:
    pass
else:
    raise AssertionError("expected ValueError")
```

The first block checks the worked example: accepted mass sums to $0.7$, residual mass sums to $0.3$, and element-wise $a(x) + r(x) = p(x)$ — the proof of Section 4 as assertions. The second block checks $q = p$: everything accepted, residual zero. The third checks an invalid input — distributions of different lengths — which must raise `ValueError`, not produce a silently wrong answer.

**What this teaches.** The element-wise identity $a(x) + r(x) = p(x)$ is the whole proof in one line of test code. When a sampling algorithm has an exact invariant, write the invariant as a test.

</details>

### Q4 · Intermediate: the worst draft

**Question.** Draft $q = [0, 1]$, target $p = [0.8, 0.2]$. The draft never proposes token 0. Derive the output distribution analytically, then explain why the experiment still observes $p_0 \approx 0.8$.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The draft always proposes token 1. Acceptance: $A(1) = \min(1, 0.2/1) = 0.2$, so $\alpha = 0.2$ and $R = 0.8$. The residual is $p - q = [0.8, -0.8]$, positive part $[0.8, 0]$, normalized by $R = 0.8$ gives $r = [1, 0]$. Final: token 0 gets $0 + 0.8 \times 1 = 0.8$ (entirely through the residual); token 1 gets $0.2 + 0.8 \times 0 = 0.2$ (entirely through acceptance). The output is $[0.8, 0.2] = p$, exactly.

The experiment observes $p_0 = 0.80265$ over 20,000 trials. The standard error is $\sqrt{0.8 \times 0.2 / 20000} \approx 0.00283$, so the deviation $0.00265$ is under one standard error — ordinary sampling noise around the exact value $0.8$.

**What this teaches.** A draft that never proposes the most likely token is still corrected exactly, because the residual carries the full mass of every token the draft ignores. Correctness never depends on the draft; only the acceptance rate does.

</details>

### Q5 · Expert: design the multi-token experiment

**Question.** How would you extend the single-token proof to a two-token block, and how would you test it?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Condition both distributions on the accepted prefix: at the first position, use $p(\cdot)$ and $q(\cdot)$; at the second position, use $p(\cdot \mid x_1)$ and $q(\cdot \mid x_1)$, where $x_1$ is the accepted first token. The single-token correction applies at each position in turn, with the residual sampled from the conditional $p - q$ at that position.

Enumerate the exact sequence distribution over a tiny vocabulary (two tokens, two positions: four sequences) by multiplying the conditional probabilities, then compare the empirical sequence frequencies from many runs against the enumeration, with binomial confidence intervals. Report the acceptance rate per position separately — the second position's acceptance is conditional on the first, so a single pooled number hides the structure.

**Limits.** This chapter's experiment is single-token and analytic: it proves the distribution is preserved, and it says nothing about speed. A speed claim needs a cost model with $\alpha$, $\gamma$, and $c$ made explicit (Section 7), and then a measured engine. The conditional-tree experiment above establishes the multi-token distribution law; it does not establish that any particular draft and target pair is worth deploying. State both limits in the report.

</details>

<a name="chapter-section-10"></a>

## 10. Summary and next step

The chapter in six sentences.

A draft model proposes tokens cheaply and a target model checks them, but accepting drafts as-is would make the output follow the draft's distribution, so each proposal $x$ is accepted with probability $\min(1, p(x)/q(x))$ — always when the target likes $x$ at least as much as the draft, proportionally less when it does not.

The accepted mass at each token is $\min(p(x), q(x))$, summing to $\alpha = 1 - \mathrm{TV}(p, q)$, and the rejected mass $R = \mathrm{TV}(p, q)$ is repaired by sampling from the residual $(p - q)_+ / R$. The identity $\min(p, q) + (p - q)_+ = p$ holds token by token, so the final output follows the target exactly for every draft, however bad — and the experiment confirms it: four drafts with acceptance from $1.0$ down to $0.2$ all produce observed $p_0$ within two standard errors of $0.8$.

What a bad draft costs is efficiency, not correctness: under the teaching assumption of independent per-token acceptance, one target pass yields $E[T] = (1 - \alpha^{\gamma+1}) / (1 - \alpha)$ tokens, and the speedup $E[T] / (1 + \gamma c)$ can fall below 1 when the draft is bad or expensive — acceptance is a probability, speedup is a cost model, and the two must never be quoted as the same number.

**Self-check.** Can you derive the residual $r(x) = \max(p(x) - q(x), 0) / R$ from the requirement that the final mass at each token equal $p(x)$? Can you compute $\alpha$ and $R$ for a new pair of distributions by hand, and explain why the observed acceptance in the experiment deviates from the expected value by about one standard error? Can you explain why a draft with $\alpha = 0.2$ can make decoding slower than the baseline, even though the output distribution is still exactly $p$?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 57-speculative-sampling --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into conditional multi-token verification and the full cost model. Lesson 58 turns from sampling one token correctly to scheduling whole requests — the point where the distribution stops being the whole story and becomes one guarantee among several.
