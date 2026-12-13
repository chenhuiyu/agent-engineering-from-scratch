# PPO: why clipping depends on whether an action was good

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 47–48, especially advantage estimation (Lesson 48)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have computed the clipped objective by hand and in code, and you will know exactly which sign combination trips people up. Second pass: Sections 5–9, then run the research experiment in [research.py](research.py) and change one variable at a time.

The mathematics in Sections 6 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the `min` will feel earned rather than arbitrary.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a leash](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the objective](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why does the min flip with the sign?](#chapter-section-6)
- [7. From code to geometry](#chapter-section-7)
- [8. The mathematics of the clipped objective](#chapter-section-8)
- [9. The cost of reusing old data](#chapter-section-9)
- [10. PPO, TRPO, and the vanilla policy gradient](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a leash

A bad action's new probability is 0.6 times the old one. Advantage is −1 and the clip range is [0.8, 1.2]. Does lowering the ratio further help?

![Three-panel example: Unclipped term — 0.6 × (−1) = −0.6 — Looks better as the ratio falls / Clipped term — 0.8 × (−1) = −0.8 — The low side stops at 0.8 / PPO surrogate — min(−0.6, −0.8) = −0.8 — This term gives no extra improvement](../../docs/diagrams/textbook/49-mobile-example.svg)
**Figure 49.1.** This term gives no extra improvement.

Imagine you train a chatbot to answer customer questions. It is doing fine. Then you run one more training update — one batch of examples, one gradient step — and the chatbot comes back broken. It now answers every question with the same sentence, or it refuses everything, or it repeats the user's words back at them. Nothing in the training data asked for that. The update itself did the damage.

What happened is not mysterious once you see the arithmetic. Training a policy means changing probabilities: raise the probability of actions that worked, lower the probability of actions that did not. A single update can change a probability a little or a lot, and nothing in the plain objective says how far is too far.

If one batch of data happens to push hard in one direction, the policy can move so far in one step that the next batch of data is collected by a broken policy — and then the training never recovers.

This is the problem PPO was built for. It does not forbid large changes. It removes the *incentive* for a single update to make a large change. The distinction matters, and this chapter is largely about getting it exactly right.

> **Key idea.** PPO puts a leash on the incentive, not a fence around the parameters. The objective stops rewarding a probability change once it has moved far enough. The optimizer can still move further — it just gets no extra credit for doing so. If you remember one sentence from this chapter, remember that one.

The mechanism that does this is one line of mathematics, and it fits in a single function. But that one line hides a sign flip that confuses almost everyone the first time they meet it: whether the clip binds at the top or at the bottom depends on whether the action was good or bad. That is the whole chapter, stated in advance.

![Three-step pipeline from old action probability to clipped surrogate](../../docs/diagrams/textbook/49-concept.svg)

**Figure 49.2.** Old and new action probabilities become a ratio, the ratio meets the signed advantage, and the clipped surrogate comes out. The figure shows the pipeline; the sign of the advantage decides which end of the clip matters.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the `min` in the objective will look like a typo.

### policy

A policy, written $\pi$, is a probability distribution over actions. Given a state $s$, the policy assigns a probability $\pi(a|s)$ to each action $a$. Here $\pi$ is the policy, $s$ is the state the agent is in, $a$ is one action the agent could take, and $\pi(a|s)$ is the probability of taking action $a$ in state $s$. Training a policy means changing these probabilities.

### old policy

The old policy, written $\pi_{\text{old}}$, is the policy that collected the training data. The new policy, written $\pi_{\text{new}}$, is the policy being trained. Here the subscript $\text{old}$ means "the frozen copy that gathered the data" and the subscript $\text{new}$ means "the copy currently being updated". The two are the same network at the start of an update round, and they drift apart as updates accumulate.

### advantage

The advantage, written $A$, is a signed number saying how much better or worse one action was than expected. In symbols, $A(s, a) = Q(s, a) - V(s)$, where $s$ is the state, $a$ is the action taken, $Q(s, a)$ is the estimated return from taking action $a$ in state $s$, and $V(s)$ is the estimated return of the average action in state $s$.

A positive $A$ means the action beat expectations, so its probability should go up. A negative $A$ means it fell short, so its probability should go down. Lesson 48 is about estimating $A$; this chapter is about what to do with it once you have it.

### importance ratio

The importance ratio, written $r$, is how much the new policy's probability for a sampled action has changed relative to the old policy's. In symbols, $r = \frac{\pi_{\text{new}}(a)}{\pi_{\text{old}}(a)}$, where $a$ is the action that was actually sampled, $\pi_{\text{new}}(a)$ is the new policy's probability for that action, and $\pi_{\text{old}}(a)$ is the old policy's probability for it.

A ratio of $r = 1.5$ means the new policy is 1.5 times as likely to take this action as the old policy was. A ratio of $r = 0.5$ means it is half as likely.

### clip range

The clip range is the interval $[1 - \varepsilon, 1 + \varepsilon]$ that the ratio is allowed to move within before the incentive stops growing. Here $\varepsilon$ (epsilon) is a small positive number, usually $0.2$, that sets how far the ratio may move: with $\varepsilon = 0.2$, the interval is $[0.8, 1.2]$. The number $1$ is the ratio when nothing has changed. The number $\varepsilon$ is the leash length.

Notice what is missing from these definitions. There is no value network, no rollout loop, no entropy bonus, no KL penalty. That is deliberate. This chapter isolates one component — the clipped surrogate objective — and studies it until it is boring. Full PPO training adds the other pieces around it, and Section 9 says exactly which pieces those are.

One more distinction, because it prevents a common confusion later: the objective in this chapter is something to **maximize**. Most optimizer code minimizes a loss instead. The two are related by a minus sign: the loss is the negative of the objective. If you forget the sign, you will train your policy to do the exact opposite of what you intended. Section 5 returns to this.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us compute the objective by hand for four cases. Fix the clip width at $\varepsilon = 0.2$, so the clip interval is $[0.8, 1.2]$. Here $\varepsilon = 0.2$ is the leash length and $[0.8, 1.2]$ is the allowed range for the ratio $r$. Take each case slowly, because every later section refers back to this table.

![Three worked cases with signed advantages](../../docs/diagrams/textbook/49-worked.svg)

**Figure 49.3.** Three worked cases: a good action pushed too far, a bad action pushed too far, and a bad action pushed away. The numbers below are computed by hand, not quoted from the figure.

**Case 1 — a good action pushed too far.** The ratio is $r = 1.5$ and the advantage is $A = 2$. Here $r = 1.5$ means the new policy is 1.5 times as likely to take this action, and $A = 2$ means the action was good, so raising its probability is desirable.

The unclipped product is $rA = 1.5 \times 2 = 3$. The clipped ratio is $\text{clip}(r, 0.8, 1.2) = 1.2$, because $r = 1.5$ is above the top of the interval, so the clipped product is $1.2 \times 2 = 2.4$. The objective takes the smaller of the two: $\min(3, 2.4) = 2.4$. The optimizer gets credit for $2.4$, not $3$. Pushing the probability further earns nothing more.

**Case 2 — a bad action pushed too far.** The ratio is $r = 1.5$ and the advantage is $A = -2$. Here $r = 1.5$ again means the probability went up, but now $A = -2$ means the action was bad, so raising its probability is the wrong direction.

The unclipped product is $rA = 1.5 \times (-2) = -3$. The clipped product is $1.2 \times (-2) = -2.4$. The objective takes the smaller: $\min(-3, -2.4) = -3$. The clip does not rescue this case. The objective stays at $-3$, which is the pessimistic value, and the optimizer is pushed to undo the change.

**Case 3 — a bad action pushed away.** The ratio is $r = 0.5$ and the advantage is $A = -2$. Here $r = 0.5$ means the new policy is half as likely to take this action, and $A = -2$ means the action was bad, so lowering its probability is the right direction.

The unclipped product is $rA = 0.5 \times (-2) = -1$. The clipped ratio is $\text{clip}(r, 0.8, 1.2) = 0.8$, because $r = 0.5$ is below the bottom of the interval, so the clipped product is $0.8 \times (-2) = -1.6$. The objective takes the smaller: $\min(-1, -1.6) = -1.6$.

Here the clip *does* bind, at the bottom, and it caps the credit for pushing the bad action away.

**Case 4 — a good action moved a little.** The ratio is $r = 0.5$ and the advantage is $A = 2$. Here $r = 0.5$ means the probability was halved, but $A = 2$ means the action was good, so halving it was a mistake. The unclipped product is $rA = 0.5 \times 2 = 1$.

The clipped product is $0.8 \times 2 = 1.6$. The objective takes the smaller: $\min(1, 1.6) = 1$. No plateau, no rescue — the objective simply reports the unclipped value, and the optimizer is pushed to raise the probability back up.

| Case | $r$ | $A$ | Unclipped $rA$ | Clipped product | Objective |
|---|---|---|---|---|---|
| 1. Good, pushed too far | 1.5 | 2 | 3 | 2.4 | 2.4 |
| 2. Bad, pushed too far | 1.5 | -2 | -3 | -2.4 | -3 |
| 3. Bad, pushed away | 0.5 | -2 | -1 | -1.6 | -1.6 |
| 4. Good, moved a little | 0.5 | 2 | 1 | 1.6 | 1 |

Three things in this table deserve attention.

First, the clip binds in Cases 1 and 3 but not in Cases 2 and 4. The pattern is not "the clip binds when the ratio is far from 1". The pattern is: the clip binds when the move is in the *desirable* direction and has gone too far. A good action pushed up too far (Case 1) and a bad action pushed down too far (Case 3) both hit the plateau. A move in the wrong direction never gets capped, because capping it would hide the mistake.

Second, the `min` is doing different work in each case, and the sign of $A$ is what flips it. Multiplying by a positive $A$ preserves the order of the two products; multiplying by a negative $A$ reverses it. That reversal is the whole reason the formula uses `min` rather than something simpler. Section 6 derives it step by step.

Third, notice what the objective never does: it never says "this ratio is forbidden". A ratio of $r = 1.5$ is perfectly computable in every case. The objective only decides how much credit the move gets. That is the leash, not the fence, from Section 1.

<a name="chapter-section-4"></a>

## 4. Building the objective

Here is the complete teaching implementation. It is nine lines long, and you should read every one of them, because there is nothing else hiding behind it — no training loop, no value network, no hidden state.

```python
def objective(ratio, advantage, epsilon):
    import math
    if not all(math.isfinite(x) for x in (ratio, advantage, epsilon)) or ratio < 0 or not 0 <= epsilon < 1:
        raise ValueError("invalid surrogate inputs")
    clipped = max(1 - epsilon, min(1 + epsilon, ratio))
    return min(ratio * advantage, clipped * advantage)
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause checks the inputs before any arithmetic happens. `math.isfinite(x)` rejects infinities and `NaN` for all three inputs, because a single non-finite number would silently poison every downstream computation. The ratio must satisfy $r \geq 0$: here $r$ is a ratio of two probabilities, and probabilities are never negative, so a negative ratio means the caller made an error.

The clip width must satisfy $0 \leq \varepsilon < 1$: here $\varepsilon$ is the leash length from Section 2, and $\varepsilon \geq 1$ would make the lower bound $1 - \varepsilon$ zero or negative, which would clip the ratio to a meaningless range. Anything failing these checks raises `ValueError("invalid surrogate inputs")` before a number is ever returned.

The next line is the clip itself: `clipped = max(1 - epsilon, min(1 + epsilon, ratio))`. Read it from the inside out. `min(1 + epsilon, ratio)` caps the ratio from above: if the ratio $r$ is larger than $1 + \varepsilon$, it is replaced by $1 + \varepsilon$. Then `max(1 - epsilon, ...)` caps it from below: if the result is smaller than $1 - \varepsilon$, it is replaced by $1 - \varepsilon$.

The result is the ratio squeezed into the interval $[1 - \varepsilon, 1 + \varepsilon]$. With $\varepsilon = 0.2$, a ratio of $r = 1.5$ becomes $1.2$ and a ratio of $r = 0.5$ becomes $0.8$, exactly as in Section 3.

The last line is the objective: `min(ratio * advantage, clipped * advantage)`. It computes both products — the unclipped $rA$ and the clipped $\text{clip}(r, 1 - \varepsilon, 1 + \varepsilon) \cdot A$ — and returns the smaller. Here $r$ is the importance ratio, $A$ is the advantage, and $\varepsilon$ is the clip width.

The `min` is the pessimistic choice: of the two ways to score this update, take the worse one. That pessimism is the entire safety mechanism, and Section 6 explains why `min` is the right pessimism and not, say, `max`.

### Trying it with the four cases

Run the four cases from Section 3 through the function and check that the answers match your hand computation:

```python
assert objective(1.5, 2, 0.2) == 2.4    # good action, pushed too far
assert objective(1.5, -2, 0.2) == -3    # bad action, pushed too far
assert objective(0.5, -2, 0.2) == -1.6  # bad action, pushed away
assert objective(0.5, 2, 0.2) == 1      # good action, moved a little
```

These assertions are the contract, written as checks. If your implementation in [exercise.py](exercise.py) passes them, it agrees with the hand computation. Run them with `python scripts/check.py 49-ppo-objective --exercise`.

### The research experiment: slopes, not just values

Values alone do not show what the optimizer feels. The research code in [research.py](research.py) also measures the *slope* of the objective — how fast it changes when the ratio moves — using a central finite difference:

```python
def derivative(r, a, eps, h=1e-5):
    return (objective(r + h, a, eps) - objective(r - h, a, eps)) / (2 * h)
```

Here $r$ is the ratio, $a$ is the advantage, $\varepsilon$ is the clip width, and $h = 10^{-5}$ is a tiny step used to probe the slope. The function evaluates the objective a hair above and a hair below $r$, and divides the difference by the distance $2h$. That is the slope of the secant line through two nearby points — an approximation of the derivative $\frac{dL}{dr}$, where $L$ is the objective and $r$ is the ratio.

The experiment reports four slopes, all with $\varepsilon = 0.2$:

| Probe | Meaning | Slope |
|---|---|---|
| `good_far`, $r = 1.5$, $A = 1$ | Good action, far past the clip | $0$ |
| `bad_far`, $r = 0.5$, $A = -1$ | Bad action, far past the clip | $0$ |
| `good_near`, $r = 1$, $A = 1$ | Good action, ratio unchanged | $1$ |
| `bad_near`, $r = 1$, $A = -1$ | Bad action, ratio unchanged | $-1$ |

A slope of $0$ means the optimizer feels nothing: moving the ratio a little changes the objective not at all, so there is no gradient pushing it further. That is the plateau, measured. A slope of $1$ at $r = 1$, $A = 1$ means the objective grows one-for-one with the ratio, exactly as the unclipped product $rA$ would.

A slope of $-1$ at $r = 1$, $A = -1$ means the objective falls one-for-one as the ratio grows — the optimizer is pushed to lower the ratio, which is the right direction for a bad action.

Run the whole experiment yourself:

```bash
python lessons/49-ppo-objective/research.py
```

Or [run the notebook in Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/49-ppo-objective/research.ipynb). Run the original, save the output, change one variable, and compare. The `verify()` function in the file asserts the four case values and the four slopes; if it passes, your mental model and the code agree.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

An objective that only works when the inputs are clean is a demo. The interesting part of the design is the failure modes, because a training loop meets far more confusing inputs in production than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**Invalid inputs.** A negative ratio, a clip width of $\varepsilon \geq 1$, or a non-finite advantage all raise `ValueError` before any arithmetic. Here $r < 0$ is impossible for a ratio of probabilities, $\varepsilon \geq 1$ makes the lower clip bound $1 - \varepsilon$ zero or negative, and a non-finite value means an earlier computation already failed.

The guard clause exists so that a broken caller fails loudly at the objective, instead of quietly training on garbage. The test in [test_lab.py](test_lab.py) checks one of these: `objective(-1, 1, 0.2)` must raise `ValueError`.

**Maximizing when you meant to minimize.** The objective is a quantity to maximize. Most deep-learning optimizers minimize a loss. The loss is the negative of the objective: $\text{loss} = -L^{\text{CLIP}}$, where $L^{\text{CLIP}}$ is the clipped surrogate objective. If you feed the objective directly into a minimizer without the minus sign, the optimizer will push good actions down and bad actions up — the exact opposite of training.

This is the single most expensive one-character bug in this chapter. Every time you wire this objective into a training loop, check the sign first.

**The kink.** The objective is piecewise linear in $r$, with a corner — a kink — where the clipped and unclipped pieces meet, at $r = 1 + \varepsilon$ for positive advantage and at $r = 1 - \varepsilon$ for negative advantage. At the kink itself there is no single derivative: approaching from the left gives one slope and from the right gives another.

The central-difference probe from Section 4 reports the average at the kink — for example, at $r = 1.2$, $A = 1$, $\varepsilon = 0.2$, it reports a slope of $0.5$, which is the average of the left slope $1$ and the right slope $0$. That $0.5$ is an artifact of the measurement, not a property of the objective.

Do not quote it as "the gradient at the clip boundary". In practice, automatic differentiation returns one of the two one-sided slopes depending on implementation details, and training proceeds fine — but any claim about the gradient exactly at the boundary should be treated with suspicion.

**A flat objective in one sample does not mean learning stopped.** When the ratio is far past the clip for one sampled action, that sample's gradient is zero. But a training batch contains many samples, and the others may still have nonzero gradients. A flat per-sample objective says nothing about the batch as a whole, and nothing about whether the policy parameters are still moving. The plateau is per-sample, not per-batch. Confusing the two is how people conclude "PPO stopped learning" from a single clipped sample.

> **Common mistake.** Replacing `min` with `max` "to be optimistic", or clipping the ratio before multiplying and forgetting the `min` entirely. Both changes silently remove the pessimism that makes the objective safe. With `max`, a bad action pushed too far would score $-2.4$ instead of $-3$ — the optimizer would be told the mistake was smaller than it was. With clipping alone and no `min`, a good action at $r = 0.5$, $A = 2$ would score $1.6$ instead of $1$ — the optimizer would be rewarded for a move it did not make. Test both variants against the four cases in Section 3 and watch them fail.

**The silent danger: the advantage is an estimate.** Nothing in this chapter's code checks whether $A$ is right. If the advantage estimator is biased — if it systematically overrates a particular kind of action — then the clipped objective will faithfully push the policy toward the wrong actions, and the clip will not save it.

Clipping limits how far one update can go; it cannot fix a wrong direction. That is why Lesson 48, advantage estimation, is the prerequisite for this one, and why a broken advantage estimator is a training problem, not a clipping problem.

<a name="chapter-section-6"></a>

## 6. The hard question: why does the min flip with the sign?

So far we have used the formula. Now let us derive the behavior from it, because the derivation is where the sign flip stops looking like magic.

The clipped surrogate objective is:

$$L^{\text{CLIP}} = \min(rA, \text{clip}(r, 1 - \varepsilon, 1 + \varepsilon) \cdot A)$$

Here $L^{\text{CLIP}}$ is the clipped surrogate objective to maximize, $r$ is the importance ratio, $A$ is the advantage, $\varepsilon$ is the clip width, and $\text{clip}(r, 1 - \varepsilon, 1 + \varepsilon)$ is the ratio squeezed into the interval $[1 - \varepsilon, 1 + \varepsilon]$. The clip function itself is $\text{clip}(r, 1 - \varepsilon, 1 + \varepsilon) = \max(1 - \varepsilon, \min(1 + \varepsilon, r))$, where $\max$ takes the larger of its two arguments and $\min$ takes the smaller.

Start with the clip function alone, forgetting the advantage for a moment. It has three regions:

- If $r < 1 - \varepsilon$, then $\text{clip}(r, 1 - \varepsilon, 1 + \varepsilon) = 1 - \varepsilon$. Here $r$ is the ratio, $\varepsilon$ is the clip width, and $1 - \varepsilon$ is the lower bound of the allowed interval.
- If $1 - \varepsilon \leq r \leq 1 + \varepsilon$, then $\text{clip}(r, 1 - \varepsilon, 1 + \varepsilon) = r$. The ratio is inside the interval, so clipping leaves it unchanged.
- If $r > 1 + \varepsilon$, then $\text{clip}(r, 1 - \varepsilon, 1 + \varepsilon) = 1 + \varepsilon$. Here $1 + \varepsilon$ is the upper bound of the allowed interval.

Now multiply by the advantage $A$, and watch what the sign of $A$ does to the comparison inside the `min`.

**When the advantage is positive ($A > 0$).** Multiplying by a positive number preserves order: if $x \leq y$ then $xA \leq yA$. So the `min` of the two products picks the product with the smaller ratio. That gives the piecewise form:

- If $r \leq 1 + \varepsilon$, the clipped ratio equals $r$ or is smaller than $r$ only when $r$ is below the interval — but in either case the smaller product is $rA$ when $r$ is below the upper bound, so $L^{\text{CLIP}} = rA$.
- If $r > 1 + \varepsilon$, the clipped ratio $1 + \varepsilon$ is smaller than $r$, so the smaller product is $(1 + \varepsilon)A$, and $L^{\text{CLIP}} = (1 + \varepsilon)A$.

In words: for a good action, the objective follows the ratio upward until $r = 1 + \varepsilon$, then goes flat. The incentive to raise the probability stops at the top of the interval. That is Case 1 from Section 3: $r = 1.5$, $A = 2$, $\varepsilon = 0.2$ gives $(1.2)(2) = 2.4$.

**When the advantage is negative ($A < 0$).** Multiplying by a negative number reverses order: if $x \leq y$ then $xA \geq yA$. So the `min` of the two products now picks the product with the *larger* ratio. That gives the mirror-image piecewise form:

- If $r < 1 - \varepsilon$, the clipped ratio $1 - \varepsilon$ is larger than $r$, and multiplying by the negative $A$ makes $(1 - \varepsilon)A$ the smaller product, so $L^{\text{CLIP}} = (1 - \varepsilon)A$.
- If $r \geq 1 - \varepsilon$, the unclipped ratio $r$ is the larger one, so the smaller product is $rA$, and $L^{\text{CLIP}} = rA$.

In words: for a bad action, the objective follows the ratio downward until $r = 1 - \varepsilon$, then goes flat. The incentive to lower the probability stops at the bottom of the interval. That is Case 3 from Section 3: $r = 0.5$, $A = -2$, $\varepsilon = 0.2$ gives $(0.8)(-2) = -1.6$.

Put both halves together and the pattern is one sentence:

> **Key idea.** The clip binds only on the side the optimizer wants to move toward. A good action's incentive is capped at the top, $r = 1 + \varepsilon$; a bad action's incentive is capped at the bottom, $r = 1 - \varepsilon$. Moves in the wrong direction are never capped, because capping them would hide the mistake.

![A tug-of-war with a good action and a bad action, a leash tight only on the side pulling the right way, and STOP signs](../../docs/diagrams/textbook/49-tug-of-war.svg)

**Figure 49.4.** The clip binds only on the side the optimizer wants to move toward: a good action's incentive is capped at r = 1 + ε, a bad action's at r = 1 − ε. Moves in the wrong direction are never capped.

The four-quadrant summary, for $\varepsilon = 0.2$:

| | $A > 0$ (good action) | $A < 0$ (bad action) |
|---|---|---|
| $r < 0.8$ | $L = rA$ (uncapped, push up) | $L = 0.8A$ (plateau, capped below) |
| $0.8 \leq r \leq 1.2$ | $L = rA$ (uncapped) | $L = rA$ (uncapped) |
| $r > 1.2$ | $L = 1.2A$ (plateau, capped above) | $L = rA$ (uncapped, push down) |

Read the table as a story about incentives. Inside the interval, the objective is always the unclipped product $rA$ — the clip changes nothing, and the optimizer feels the full gradient. Outside the interval, exactly one cell in each row is a plateau, and it is always the cell where the move was in the desirable direction.

The other outside cell is uncapped, and it is always the cell where the move was a mistake. That asymmetry is the design. If the clip capped both sides, the optimizer would stop noticing its mistakes. If it capped neither side, there would be no leash at all.

<a name="chapter-section-7"></a>

## 7. From code to geometry

The piecewise form from Section 6 is a shape, and the shape is worth seeing. The research experiment plots the objective against the ratio for $A = 1$ and $A = -1$, with $\varepsilon = 0.2$, over the grid $r = 0.1, 0.2, \ldots, 2.0$. Here $r$ is the ratio, $A$ is the advantage, and $\varepsilon = 0.2$ is the clip width. The values below are the actual output of `research.py`, not a sketch.

![Surrogate objective against ratio for both advantage signs](../../docs/diagrams/textbook/49-quantitative.svg)

**Figure 49.5.** Analytical curves for $\varepsilon = 0.2$ and $A = \pm 1$, computed by the research code over $r = 0.1$ to $2.0$. The positive curve rises with slope $1$ and goes flat at $r = 1.2$; the negative curve falls with slope $-1$ and goes flat at $r = 0.8$. These are curves of the objective function, not a training experiment.

Read the two curves and notice three things.

First, both curves pass through the same point at $r = 1$: the positive curve is at $1$ and the negative curve is at $-1$. At $r = 1$ nothing has changed, so the objective is exactly $A$ itself. That is the anchor point of the whole picture: the value $r = 1$ means "the new policy agrees with the old policy", and the objective there is just the advantage.

Second, the plateaus are on opposite sides, exactly as Section 6 derived. The positive curve ($A = 1$) rises with slope $1$ from $r = 0.1$ to $r = 1.2$ and then stays at $1.2$ all the way to $r = 2.0$. The negative curve ($A = -1$) stays at $-0.8$ from $r = 0.1$ to $r = 0.8$ and then falls with slope $-1$ all the way to $-2.0$ at $r = 2.0$. The flat pieces are the leash; the sloping pieces are the learning signal.

Third, the numbers at the grid points confirm the table in Section 3. At $r = 0.5$, the positive curve reads $0.5$ and the negative curve reads $-0.8$ — the negative value is the plateau, $(0.8)(-1) = -0.8$, not the unclipped $-0.5$. At $r = 1.5$, the positive curve reads $1.2$ and the negative curve reads $-1.5$ — the positive value is the plateau, $(1.2)(1) = 1.2$, not the unclipped $1.5$. Check any grid point against the formula and it matches, because the figure was drawn from the same function.

The slope table from Section 4 now has a geometric meaning. A slope of $0$ is a flat piece of the curve. A slope of $1$ or $-1$ is a sloping piece. The kink is the corner where a sloping piece meets a flat piece. And the central-difference value of $0.5$ at the kink is what you get when your probe straddles the corner — half on the slope, half on the flat.

It is a measurement artifact, and Section 5 already warned you not to quote it as a gradient.

<a name="chapter-section-8"></a>

## 8. The mathematics of the clipped objective

Everything so far has been about one sampled action. Now step back and derive the objective from the beginning, because the derivation shows where each piece comes from — and where the guarantees stop.

Start with the policy gradient idea. A policy gradient method increases the probability of actions with positive advantage and decreases the probability of actions with negative advantage. The simplest version of that idea, with data collected by the old policy, is the unclipped surrogate:

$$L^{\text{unclipped}} = rA$$

Here $L^{\text{unclipped}}$ is the unclipped surrogate objective, $r$ is the importance ratio, and $A$ is the advantage. The ratio $r$ appears because the data came from the old policy, not the new one: weighting by $r$ corrects for the fact that the action was sampled under $\pi_{\text{old}}$ while the gradient is taken with respect to $\pi_{\text{new}}$. Without the ratio, the update would treat old-policy data as if it were new-policy data, and the gradient would be wrong.

Next, where does the ratio itself come from in practice? Policies output log-probabilities, not probabilities, so the ratio is computed as a difference of log-probabilities:

$$r = \frac{\pi_{\text{new}}(a)}{\pi_{\text{old}}(a)} = \exp(\log \pi_{\text{new}}(a) - \log \pi_{\text{old}}(a))$$

Here $\pi_{\text{new}}(a)$ is the new policy's probability for the sampled action $a$, $\pi_{\text{old}}(a)$ is the old policy's probability for it, $\log$ is the natural logarithm, and $\exp$ is the exponential function. The log form matters for two practical reasons. First, it is numerically stable: probabilities for a single token in a long sequence can be as small as $10^{-6}$ or less, and dividing two tiny numbers directly loses precision, while subtracting their logarithms does not.

Second, the old log-probabilities are frozen when the data is collected — they are constants during the update, not quantities the optimizer can change. A worked check: if $\log \pi_{\text{old}}(a) = -1.0986$ (a probability of about $1/3$) and $\log \pi_{\text{new}}(a) = -0.6931$ (a probability of about $1/2$), then $r = \exp(-0.6931 - (-1.0986)) = \exp(0.4055) \approx 1.5$, matching the direct ratio $(1/2)/(1/3) = 1.5$.

Now add the clip, which turns the unclipped surrogate into the PPO objective:

$$L^{\text{CLIP}} = \min(rA, \text{clip}(r, 1 - \varepsilon, 1 + \varepsilon) \cdot A)$$

Here $L^{\text{CLIP}}$ is the clipped surrogate objective to maximize, $r$ is the importance ratio, $A$ is the advantage, $\varepsilon$ is the clip width (usually $0.2$), and $\text{clip}(r, 1 - \varepsilon, 1 + \varepsilon)$ is the ratio squeezed into $[1 - \varepsilon, 1 + \varepsilon]$. Section 6 derived the piecewise behavior of this formula; this section asks what it does and does not guarantee.

What it does: it removes the incentive for a single update to move any one sampled action's probability too far in the desirable direction. That is a real, useful property, and it is the reason PPO is more stable in practice than the unclipped objective. The plateau is per-sample and per-update, and it is enforced by the objective itself rather than by a constraint on the parameters.

What it does not do is equally important. Clipping is **not** a bound on how far the policy as a whole can move. The ratio constrains one sampled action's probability; it says nothing about the probabilities of the actions that were not sampled. A concrete counterexample, computed by hand: consider three actions with old probabilities $(0.5, 0.25, 0.25)$ and new probabilities $(0.6, 0.05, 0.35)$.

The sampled action is the first one, and its ratio is $r = 0.6 / 0.5 = 1.2$ — exactly at the clip boundary with $\varepsilon = 0.2$, so the clip is satisfied. But the KL divergence between the two distributions is

$$D_{\text{KL}}(p \| q) = \sum_i p_i \log \frac{p_i}{q_i} \approx 0.227$$

Here $D_{\text{KL}}(p \| q)$ is the KL divergence from distribution $q$ to distribution $p$, measured in nats, $p = (0.5, 0.25, 0.25)$ is the old distribution, $q = (0.6, 0.05, 0.35)$ is the new distribution, $p_i$ and $q_i$ are the probabilities of action $i$ under the old and new policies, and $\log$ is the natural logarithm.

The value $0.227$ nats is large — for comparison, moving a fair coin from $0.5$ to $0.6$ gives a KL divergence of only about $0.020$ nats, and moving a probability from $0.01$ to $0.012$ gives about $0.00018$ nats. The sampled action's ratio stayed inside the clip, yet the distribution as a whole moved more than ten times further than the coin example. The clip never saw it, because the clip only looks at the sampled action.

![Three cups of water showing old and new levels for three actions, with an exclamation mark over KL about 0.227 nats](../../docs/diagrams/textbook/49-kl-cups.svg)

**Figure 49.6.** The sampled action's ratio stays inside the clip (0.5 → 0.6), yet the distribution as a whole moves 0.227 nats — the clip watches one action, the KL divergence watches the whole distribution.

That is why the original PPO paper describes clipping as a heuristic, not a trust region. The older method TRPO enforced a real constraint: it maximized the unclipped surrogate subject to a KL divergence limit, $D_{\text{KL}}(\pi_{\text{old}} \| \pi_{\text{new}}) \leq \delta$, where $\delta$ is a small KL budget. Here $D_{\text{KL}}$ is the KL divergence, $\pi_{\text{old}}$ is the old policy, $\pi_{\text{new}}$ is the new policy, and $\delta$ is the maximum allowed divergence.

TRPO's constraint is a genuine bound on the whole distribution, but enforcing it requires second-order optimization that is expensive and fiddly. PPO replaces the constraint with the clip: cheaper, simpler, and in practice usually good enough — but not the same thing. Anyone who tells you PPO "guarantees bounded KL" or "guarantees monotonic improvement" is confusing the heuristic with the method it replaced.

The clip bounds the incentive for one action. It does not bound the KL divergence, and it does not guarantee that the new policy is better than the old one.

The honest summary of the mathematics is one paragraph: the ratio $r$ corrects for sampling under the old policy, the advantage $A$ says which direction to move, the `min` with the clipped product makes the objective pessimistic, and the pessimism removes the incentive for large moves in the desirable direction. Everything else — the KL monitoring, the value loss, the entropy bonus — is engineering around this core, and Section 9 lists it.

<a name="chapter-section-9"></a>

## 9. The cost of reusing old data

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what happens when the same batch of data is used for more than one update — which is exactly what PPO does.

In PPO, a batch of rollouts is collected once under $\pi_{\text{old}}$, and then the policy is updated several times on that same batch — typically 3 to 10 epochs. Here $\pi_{\text{old}}$ is the frozen policy that collected the data, and an epoch is one full pass over the batch. Each epoch moves $\pi_{\text{new}}$ further from $\pi_{\text{old}}$, so the ratio $r = \pi_{\text{new}}(a) / \pi_{\text{old}}(a)$ drifts further from $1$ with every epoch.

The old log-probabilities stay frozen — they are constants from collection time — while the new log-probabilities change. That drift is the price of reusing data, and the clip is what keeps the price affordable.

Watch what happens across epochs. In the first epoch, most ratios are near $1$, inside the interval $[1 - \varepsilon, 1 + \varepsilon]$, and the clip rarely binds. By the third or fourth epoch, more ratios have drifted past the boundary, more samples sit on the plateau, and more per-sample gradients are zero. The fraction of samples whose ratio is outside the clip interval is called the **clip fraction**, and it is the single most informative diagnostic in PPO training:

- A clip fraction near $0$ means the policy is barely moving — the updates are small, and the clip is irrelevant.
- A clip fraction around $0.1$ to $0.3$ means the clip is doing its job: some samples are capped, most are still learning.
- A clip fraction near $1$ means almost every sample is on the plateau, and the batch has been squeezed dry — further epochs on the same data will change almost nothing.

The clip fraction is a diagnostic, not a target. There is no universal "correct" value; it depends on the task, the batch size, and the learning rate. But a training run that never reports its clip fraction is a training run flying blind, because the clip fraction is the only number that says whether the leash is actually engaged.

The full PPO objective adds two terms this chapter has deliberately left out, and they are separate concerns with separate diagnostics:

- **Value loss.** The value network that estimates $V(s)$ — the expected return of the average action in state $s$ — is trained with its own squared-error loss. Here $V(s)$ is the value estimate and $s$ is the state. If the value network is wrong, the advantage $A$ is wrong, and Section 5 already said the clip cannot fix a wrong advantage. Monitor the value loss separately; a rising value loss means the advantage signal itself is degrading.
- **Entropy bonus.** An entropy term rewards the policy for staying uncertain across actions, which keeps it exploring. Here entropy is the standard measure of spread of the distribution $\pi(\cdot|s)$. If entropy collapses to zero, the policy has become deterministic and stopped exploring. The entropy bonus is added to the objective with a small coefficient, and it is tuned separately from $\varepsilon$.

And three quantities should be logged on every run, because they are the only way to know whether the training is healthy: the KL divergence between $\pi_{\text{old}}$ and $\pi_{\text{new}}$ (Section 8 showed the clip does not bound it, so it must be measured), the mean reward of the rollouts, and the clip fraction.

A run where reward rises while KL stays small and the clip fraction stays moderate is a healthy run. A run where reward rises while KL explodes is a run that is about to break. A run where reward falls while the clip fraction is near $1$ is a run that has stopped learning from its data.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a mechanism that looks like a guarantee — the clip, the reuse of data — turns out to be a heuristic with a cost, and the cost is managed by measurement rather than by faith. That is what PPO engineering is: the objective gives you a leash, and the diagnostics tell you whether the leash is holding.

<a name="chapter-section-10"></a>

## 10. PPO, TRPO, and the vanilla policy gradient

Three methods sit on the same spectrum, and choosing between them is easier once you have seen the clipped objective working. They differ in one thing: how they stop a single update from going too far.

A **vanilla policy gradient** maximizes the unclipped surrogate $L^{\text{unclipped}} = rA$, where $r$ is the importance ratio and $A$ is the advantage. It has no leash at all. It is simple, it is the method the other two are built from, and it is fragile: one bad batch can move the policy so far that the next batch is collected by a broken policy.

Use it to understand the idea. Do not use it to train anything you care about without a very small learning rate and a lot of patience.

**TRPO** maximizes the same unclipped surrogate, but subject to a hard KL constraint, $D_{\text{KL}}(\pi_{\text{old}} \| \pi_{\text{new}}) \leq \delta$, where $D_{\text{KL}}$ is the KL divergence, $\pi_{\text{old}}$ is the old policy, $\pi_{\text{new}}$ is the new policy, and $\delta$ is the KL budget. It is the principled version: the constraint bounds the whole distribution, not just one sampled action.

Its weakness is cost. Enforcing the constraint needs conjugate-gradient steps and a line search, which are expensive and hard to get right. TRPO is the method you cite. It is rarely the method you implement.

**PPO** maximizes the clipped surrogate $L^{\text{CLIP}} = \min(rA, \text{clip}(r, 1 - \varepsilon, 1 + \varepsilon) \cdot A)$, where $r$ is the importance ratio, $A$ is the advantage, and $\varepsilon$ is the clip width. It is the practical version: the clip approximates the trust region with first-order optimization only, no second-order machinery, no line search. Its weakness is the one Section 8 proved: the approximation is not a guarantee. The clip bounds the incentive for one action, not the KL divergence of the distribution.

These three compose in history, not in code: PPO replaced TRPO in most practice because it is simpler and usually just as stable, and the vanilla gradient is the base case both of them generalize. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with the clipped objective and $\varepsilon = 0.2$. If training is unstable, look at the KL divergence and the clip fraction before touching $\varepsilon$ — the problem is usually a wrong advantage, a bad learning rate, or stale data, not the clip width. Change $\varepsilon$ only when the diagnostics say the leash itself is the wrong length.

The common failure is the reverse: tuning $\varepsilon$ up and down while the advantage estimator is broken, and concluding that "PPO doesn't work" when the objective was never the problem. The clip is the last place to look, not the first.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real training runs.

> **Misunderstanding 1 — "Clipping forbids large policy changes."** No. Clipping removes the incentive for large changes in the desirable direction. The parameters can still move as far as the optimizer takes them, and the KL divergence can still grow large, as Section 8's counterexample proved. A leash is not a fence.

> **Misunderstanding 2 — "The clip binds when the ratio is far from 1."** No. The clip binds when the move is far from 1 *in the desirable direction*. A ratio of $r = 1.5$ with a negative advantage does not bind at all — the objective stays at the unclipped value. Look at the sign of $A$ first, then at the size of $r$.

> **Misunderstanding 3 — "A flat gradient means learning stopped."** No. A flat gradient for one sample means that one sample is on the plateau. A batch has many samples, and the others may still be learning. Check the clip fraction across the batch before concluding anything about the run.

> **Misunderstanding 4 — "PPO guarantees the new policy is better."** No. PPO's clip is a heuristic, not a trust region. TRPO had the guarantee, and PPO deliberately gave it up for simplicity. The new policy can be worse than the old one, and the only way to know is to measure the reward.

> **Misunderstanding 5 — "The clipped objective is the whole of PPO."** No. The clipped objective is one component. Full PPO also needs rollout collection, frozen old log-probabilities, a value loss, an entropy bonus, and diagnostics for KL divergence, reward, and clip fraction. An implementation with only the objective is a component, not a trainer.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing the objective by hand before trusting code.

### Q1 · Beginner: compute all four sign combinations

**Question.** With $\varepsilon = 0.2$, compute the objective for $(r, A) = (1.5, 2)$, $(1.5, -2)$, $(0.5, -2)$, and $(0.5, 2)$. Here $r$ is the importance ratio, $A$ is the advantage, and $\varepsilon = 0.2$ is the clip width.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The clip interval is $[0.8, 1.2]$. For $(1.5, 2)$: the unclipped product is $3$, the clipped product is $1.2 \times 2 = 2.4$, and $\min(3, 2.4) = 2.4$. For $(1.5, -2)$: the unclipped product is $-3$, the clipped product is $1.2 \times (-2) = -2.4$, and $\min(-3, -2.4) = -3$.

For $(0.5, -2)$: the unclipped product is $-1$, the clipped product is $0.8 \times (-2) = -1.6$, and $\min(-1, -1.6) = -1.6$. For $(0.5, 2)$: the unclipped product is $1$, the clipped product is $0.8 \times 2 = 1.6$, and $\min(1, 1.6) = 1$.

**Answer.** $2.4$, $-3$, $-1.6$, $1$.

**What this teaches.** The clip binds in the first and third cases — the desirable-direction moves — and not in the second and fourth. If you got the second case wrong, you probably took the clipped product instead of the `min`. If you got the third case wrong, you probably forgot that multiplying by a negative advantage reverses the comparison.

</details>

### Q2 · Calculation: where does the plateau start?

**Question.** For $\varepsilon = 0.1$ and $\varepsilon = 0.4$, at which ratios does the plateau start for positive and negative advantage? Here $\varepsilon$ is the clip width and $r$ is the importance ratio.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The clip interval is $[1 - \varepsilon, 1 + \varepsilon]$. For $\varepsilon = 0.1$ the interval is $[0.9, 1.1]$: a positive advantage plateaus when $r > 1.1$, and a negative advantage plateaus when $r < 0.9$. For $\varepsilon = 0.4$ the interval is $[0.6, 1.4]$: a positive advantage plateaus when $r > 1.4$, and a negative advantage plateaus when $r < 0.6$. Verify with code: `objective(1.2, 1, 0.1)` returns $1.1$, the plateau value $(1.1)(1)$; `objective(0.5, -1, 0.4)` returns $-0.6$, the plateau value $(0.6)(-1)$.

**Answer.** $\varepsilon = 0.1$: plateaus at $r > 1.1$ for $A > 0$ and $r < 0.9$ for $A < 0$. $\varepsilon = 0.4$: plateaus at $r > 1.4$ for $A > 0$ and $r < 0.6$ for $A < 0$.

**What this teaches.** A larger $\varepsilon$ means a longer leash: the policy may move further before the incentive stops. A smaller $\varepsilon$ means a shorter leash. The choice of $\varepsilon$ is a trade-off between learning speed and stability, and it should be set from the diagnostics in Section 9, not from superstition.

</details>

### Q3 · Coding: implement and test the objective

**Question.** Implement `objective(ratio, advantage, epsilon)` and add tests for the four sign combinations plus one invalid input.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): validate the inputs, clip the ratio into $[1 - \varepsilon, 1 + \varepsilon]$, return the `min` of the two products. The tests in [test_lab.py](test_lab.py) check the four values from Q1 and one invalid input: `objective(-1, 1, 0.2)` must raise `ValueError`, because $r = -1$ is impossible for a ratio of probabilities.

Add a second invalid-input test of your own: `objective(1.5, 2, 1.0)` must raise `ValueError`, because $\varepsilon = 1.0$ makes the lower bound $1 - \varepsilon = 0$ and the guard requires $\varepsilon < 1$.

```python
def test_invalid_epsilon(self):
    with self.assertRaises(ValueError):
        objective(1.5, 2, 1.0)
```

**What this teaches.** The guard clause is part of the contract, not decoration. A test that only checks correct values cannot catch an implementation that silently accepts impossible inputs. Negative tests — tests that something *must* fail — are how you prove the guard works.

</details>

### Q4 · Intermediate: the ratio from log-probabilities

**Question.** The old policy assigns log-probability $-1.0986$ to the sampled action and the new policy assigns $-0.6931$. Compute the ratio $r$ two ways — from the probabilities and from the log-probabilities — and explain why the log form is used in practice. Here $\log$ is the natural logarithm and $r$ is the importance ratio.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The probabilities are $\pi_{\text{old}}(a) = \exp(-1.0986) \approx 1/3$ and $\pi_{\text{new}}(a) = \exp(-0.6931) \approx 1/2$. Direct division gives $r = (1/2)/(1/3) = 1.5$. The log form gives $r = \exp(\log \pi_{\text{new}}(a) - \log \pi_{\text{old}}(a)) = \exp(-0.6931 - (-1.0986)) = \exp(0.4055) \approx 1.5$. Both agree, as they must — the second is an algebraic rearrangement of the first.

The log form is used in practice because probabilities for a single token can be as small as $10^{-6}$, and dividing two tiny floating-point numbers loses precision, while subtracting their logarithms does not. It is also the form the policy actually outputs: a language model produces logits, and the log-probability is one subtraction away, while the probability needs an exponentiation first.

**Answer.** $r \approx 1.5$ both ways.

**What this teaches.** The ratio is a single number with two computations, and the log form is the numerically stable one. Whenever you implement PPO for a real policy, compute the ratio from stored log-probabilities — never recompute the old probabilities, and never divide raw probabilities.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that clipping actually helps, rather than merely changing the numbers?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a toy policy — a Bernoulli policy with one parameter is enough — and a fixed batch of sampled actions with known advantages. Run two training procedures that differ only in the objective: one with the clipped objective $L^{\text{CLIP}} = \min(rA, \text{clip}(r, 1 - \varepsilon, 1 + \varepsilon) \cdot A)$ and one with the unclipped objective $L^{\text{unclipped}} = rA$.

Here $r$ is the importance ratio, $A$ is the advantage, and $\varepsilon = 0.2$ is the clip width. Use the same learning rate, the same batch, the same number of epochs, and the same seed. After each epoch, record the mean reward, the KL divergence $D_{\text{KL}}(\pi_{\text{old}} \| \pi_{\text{new}})$ between the old and new policies, and the clip fraction.

Then inject a corrupted batch — advantages with the wrong sign for a fraction of samples — and repeat. The clipped run should show smaller KL divergence growth and less reward damage from the corrupted batch than the unclipped run. If it does not, the clip is not doing the job you think it is doing, and you should say so in the report rather than assuming the textbook is right.

**Limits.** A toy Bernoulli policy establishes mechanism behavior, not production performance. It has one parameter, no value network, no advantage estimation error, and no distribution shift across batches. A real policy has all four, and any of them can dominate the effect of the clip. State these limits in the report, alongside the results, and do not present toy numbers as evidence about LLM training.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A policy is a distribution over actions, an advantage says whether an action beat expectations, and the ratio $r = \pi_{\text{new}}(a) / \pi_{\text{old}}(a)$ says how much the new policy's probability for a sampled action has changed. The clipped objective $L^{\text{CLIP}} = \min(rA, \text{clip}(r, 1 - \varepsilon, 1 + \varepsilon) \cdot A)$ takes the pessimistic of the unclipped and clipped products, and the sign of $A$ decides which end of the clip binds: good actions plateau at $r = 1 + \varepsilon$, bad actions at $r = 1 - \varepsilon$.

The plateau is a flat gradient, not a frozen parameter — the clip removes the incentive for a large move, it does not forbid it, and it does not bound the KL divergence. Reusing one batch for several epochs drifts the ratio away from $1$, and the clip fraction, the KL divergence, and the mean reward are the diagnostics that say whether the leash is holding.

And the objective is one component of PPO, not the whole trainer — rollout collection, frozen old log-probabilities, a value loss, and an entropy bonus sit around it.

**Self-check.** Can you compute the objective for all four sign combinations without looking at the table? Can you derive the piecewise form for a negative advantage, including why the `min` picks the clipped product below $1 - \varepsilon$? Can you explain why a ratio inside the clip with a KL divergence of $0.227$ nats is possible, and what that implies about PPO's guarantees?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 49-ppo-objective --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into a layered experiment with a toy Bernoulli policy. Lesson 50 turns the surrogate into a full update step, and Lesson 51 replaces the learned value baseline with a group of sampled answers.
