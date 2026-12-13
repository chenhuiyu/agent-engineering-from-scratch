# REINFORCE on a bandit: learning from one sampled action

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 47–48, especially discounted returns (Lesson 47)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have traced a policy update by hand, run it in code, and seen a baseline change what the update does. Second pass: Sections 5–9, then run the research experiment in [component benchmark](../../benchmarks/components.py) and change one variable at a time.

The mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the estimator will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a single sample](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the update](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: how noisy is one sample?](#chapter-section-6)
- [7. From code to expectation](#chapter-section-7)
- [8. The mathematics of the score function](#chapter-section-8)
- [9. The cost of learning from one sample at a time](#chapter-section-9)
- [10. REINFORCE, actor-critic, and the value baseline](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a single sample

A lever loses this round even though it is better in expectation. What does one sampled update actually tell you?

![Three-panel example: Sample the better lever — Win: reward 1 — Increase its selection tendency / A random loss — Loss: reward 0 — Without a baseline, this update is zero / Average over rounds — Expected update — One update is not the long-run direction](../../docs/diagrams/textbook/52-mobile-example.svg)
**Figure 52.1.** One update is not the long-run direction.

Imagine you run a small website with one advertising slot. Each visitor sees one of two ads: ad A or ad B. If the visitor clicks, you earn a reward of $1$; if not, you earn $0$. You do not know which ad is better. You cannot ask the visitor. All you can do is show an ad, watch what happens, and adjust.

The obvious strategy is to try each ad many times and compare click rates. That works, but it wastes impressions on the worse ad while you are still measuring. A better strategy learns while it earns: show the ad you currently believe is better most of the time, but keep trying the other one occasionally, and shift your belief after every single visitor.

That is a bandit problem, and it is the smallest setting in which policy-gradient learning makes sense. There is no state, no sequence of decisions, no long horizon to assign credit over. There is one decision, one sampled action, one reward. If you can learn here, you understand the mechanism. Everything later — long horizons, value functions, clipping — is scaffolding around this one update.

The update itself is famously simple and famously easy to get wrong. It multiplies the reward by the gradient of the log-probability of the action that was taken. That multiplication is the whole algorithm, and this chapter is largely about getting it exactly right: why the log-probability appears, why subtracting a baseline does not bias it, and why the variance of the update — not its average — decides whether learning works at all.

> **Key idea.** REINFORCE learns from a single sampled action by pushing the log-probability of that action up or down in proportion to how good its reward was. The average direction is always correct. The noise around that average is what you have to manage. If you remember one sentence from this chapter, remember that one.

The mechanism that does this fits in one function. But that one function hides a subtlety that confuses almost everyone the first time they meet it: the same update that is unbiased on average can have so much variance that a single run learns nothing, and the fix — subtracting a baseline — changes the variance without changing the average. That is the whole chapter, stated in advance.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the update rule will look like a typo.

### policy

A policy, written $\pi$, is a probability distribution over actions. In this chapter the policy has one parameter, the logit $\theta$, and two actions, $0$ and $1$. The probability of action $1$ is $p = \sigma(\theta)$, where $\sigma$ is the sigmoid function. Here $\theta$ (theta) is the single number the policy learns, $p$ is the probability of choosing action $1$, and $\sigma(\theta) = \frac{1}{1 + e^{-\theta}}$ squashes any real number into the interval between $0$ and $1$. Training the policy means changing $\theta$.

### sigmoid

The sigmoid function $\sigma(x) = \frac{1}{1 + e^{-x}}$ maps any real number $x$ to a probability between $0$ and $1$. Here $x$ is the logit, $e$ is Euler's number, and $\sigma(x)$ is the resulting probability. At $x = 0$, the sigmoid is $0.5$ — a fair coin. As $x$ grows large and positive, the sigmoid approaches $1$; as $x$ grows large and negative, it approaches $0$. Its derivative is $\sigma'(x) = \sigma(x)(1 - \sigma(x))$, a fact Section 8 uses to derive the gradient.

### score function

The score function is the gradient of the log-probability of the sampled action: $\nabla_\theta \log \pi(a)$. Here $\nabla_\theta$ means "the derivative with respect to $\theta$", $\pi(a)$ is the probability of the sampled action $a$, and $\log$ is the natural logarithm. For the Bernoulli policy in this chapter, the score function is $a - p$: here $a$ is the sampled action ($0$ or $1$) and $p$ is the probability of action $1$.

If action $1$ was sampled, the score is $1 - p$, a positive number; if action $0$ was sampled, the score is $-p$, a negative number.

### baseline

A baseline, written $b$, is a number subtracted from the reward before it multiplies the score function. The update becomes $(r - b)(a - p)$, where $r$ is the sampled reward, $b$ is the baseline, $a$ is the sampled action, and $p$ is the probability of action $1$. A baseline that does not depend on the sampled action changes the variance of the update but not its average. A baseline that does depend on the sampled action can bias the update, and Section 6 shows exactly how.

### expected reward

The expected reward, written $J(\theta)$, is the average reward the policy earns: $J(\theta) = p \cdot 1 + (1 - p) \cdot 0 = p$, where $p = \sigma(\theta)$ is the probability of action $1$. Here $J(\theta)$ is the quantity training maximizes, $\theta$ is the logit, and $p$ is the probability of the rewarding action. The reward is $1$ for action $1$ and $0$ for action $0$, so the expected reward is exactly the probability of choosing action $1$. Learning means pushing $p$ toward $1$.

Notice what is missing from these definitions. There is no state, no discount factor, no value network, no rollout loop. That is deliberate. This chapter isolates one component — the score-function gradient estimator on a one-step problem — and studies it until it is boring. Full policy-gradient training adds the other pieces around it, and Section 10 says exactly which pieces those are.

One more distinction, because it prevents a common confusion later: the estimator in this chapter is something you **sample**. The exact gradient $p(1 - p)$ from Section 7 is something you **compute**. The sampled estimator is noisy; the exact gradient is not. Training uses the noisy one, because in real problems the exact gradient is unavailable. The whole game is making the noisy one behave.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us trace the training by hand for the first few steps. Fix the learning rate at $0.1$, the baseline at $b = 0$, and the seed at $1$. Here the learning rate $0.1$ is the step size of each update, $b = 0$ means no baseline is subtracted, and the seed $1$ fixes the random draws. The random draws from `random.Random(1)` begin $0.134364$, $0.847434$, $0.763775$, $0.255069$, $0.495435$. Each draw is compared with the current $p$: if the draw is below $p$, the action is $1$; otherwise it is $0$.

![Slot machine](../../docs/diagrams/textbook/52-slot-machine.svg)
**Figure 52.2.** Lever 1 pays and lever 0 does not; every win creeps θ upward a little — step 1 moves θ from 0 to 0.05.

**Step 1.** The logit starts at $\theta = 0$, so $p = \sigma(0) = 0.5$. Here $\theta = 0$ is the starting logit and $p = 0.5$ means the policy is a fair coin. The first draw is $0.134364$, which is below $0.5$, so the action is $a = 1$ and the reward is $r = 1$.

The update is $\theta \mathrel{+}= 0.1 \times (1 - 0) \times (1 - 0.5) = 0.1 \times 1 \times 0.5 = 0.05$. Here $0.1$ is the learning rate, $(1 - 0)$ is the reward minus the baseline, and $(1 - 0.5)$ is the score $a - p$. The new logit is $\theta = 0.05$, and the new probability is $p = \sigma(0.05) = 0.512497$. The win pushed the policy toward action $1$, by a little.

**Step 2.** The draw is $0.847434$, which is above $0.512497$, so the action is $a = 0$ and the reward is $r = 0$. The update is $\theta \mathrel{+}= 0.1 \times (0 - 0) \times (0 - 0.512497) = 0$. The reward minus the baseline is $0$, so the whole update is $0$ no matter what the score is.

The logit stays at $\theta = 0.05$ and $p$ stays at $0.512497$. Nothing was learned from this step — and that is a property of the baseline $b = 0$, not of the data. Section 6 shows what a baseline of $0.5$ does with exactly this step.

**Step 3.** The draw is $0.763775$, again above $0.512497$, so $a = 0$, $r = 0$, and the update is again $0$. Two steps in a row with no learning. The policy sits still while the worse action is sampled, because with $b = 0$ a zero reward carries no signal at all.

**Step 4.** The draw is $0.255069$, below $0.512497$, so $a = 1$ and $r = 1$. The update is $\theta \mathrel{+}= 0.1 \times (1 - 0) \times (1 - 0.512497) = 0.1 \times 0.487503 = 0.04875$. The new logit is $\theta = 0.09875$ and $p = \sigma(0.09875) = 0.524668$. The policy moves again, and the step is slightly smaller than the first one, because the score $1 - p$ shrinks as $p$ grows.

| Step | Draw | $p$ before | $a$ | $r$ | Update | $p$ after |
|---|---|---|---|---|---|---|
| 1 | 0.134364 | 0.5 | 1 | 1 | $+0.05$ | 0.512497 |
| 2 | 0.847434 | 0.512497 | 0 | 0 | $0$ | 0.512497 |
| 3 | 0.763775 | 0.512497 | 0 | 0 | $0$ | 0.512497 |
| 4 | 0.255069 | 0.512497 | 1 | 1 | $+0.04875$ | 0.524668 |

Three things in this table deserve attention.

First, **with baseline $b = 0$, action $0$ never teaches anything**. The update is $(r - b)(a - p)$, and when $r = 0$ and $b = 0$ the first factor is $0$. The policy only learns from wins. It never learns from losses, because a loss and the baseline are the same number. That is not a bug in the code. It is a property of the estimator, and it is the first reason a baseline matters.

Second, **the update shrinks as $p$ grows**. The score for action $1$ is $1 - p$, so each win moves $\theta$ by $0.1 \times (1 - p)$, which gets smaller as $p$ approaches $1$. Learning slows down near the top. That is the same $p(1 - p)$ shape that Section 7 derives for the exact gradient, appearing here one sample at a time.

Third, **the draws decide everything**. The seed fixes the sequence $0.134364$, $0.847434$, $0.763775$, $0.255069$, and a different seed would give a different first four steps. After $100$ steps with seed $1$, the code reports $p = 0.871092$; after $2{,}000$ steps it reports $p = 0.994775$. Those numbers are in Section 4, and they are the reason you should always report the seed alongside a training curve: the curve is a property of the seed as much as of the algorithm.

Now run the same first step with the baseline $b = 0.5$ instead. The draw is the same $0.134364$, the action is still $a = 1$, but the update is $\theta \mathrel{+}= 0.1 \times (1 - 0.5) \times (1 - 0.5) = 0.1 \times 0.25 = 0.025$. Here $(1 - 0.5)$ is the reward minus the baseline and $(1 - 0.5)$ is again the score.

The new logit is $\theta = 0.025$ and $p = \sigma(0.025) = 0.506250$. The step is half the size of the $b = 0$ step, because the reward beat the baseline by only $0.5$ instead of $1$. And step 2, which taught nothing before, now teaches: with $a = 0$, the update is $0.1 \times (0 - 0.5) \times (0 - 0.506250) = 0.1 \times 0.253125 = 0.025313$, so $\theta$ rises to $0.050313$ and $p$ to $0.512575$.

A below-baseline reward for action $0$ pushes the policy away from action $0$ — toward action $1$ — which is exactly the right direction. Both actions now carry signal. That is what a baseline buys.

<a name="chapter-section-4"></a>

## 4. Building the update

Here is the complete teaching implementation. It is thirteen lines long, and you should read every one of them, because there is nothing else hiding behind it — no value network, no rollout buffer, no hidden state.

```python
def train(seed,steps,lr,baseline=0):
    import random,math
    if type(steps) is not int or steps<0 or not math.isfinite(lr) or lr<=0 or not math.isfinite(baseline):
        raise ValueError("invalid training settings")
    rng=random.Random(seed)
    theta=0.
    def sigmoid(x):
        return 1/(1+math.exp(-x)) if x>=0 else math.exp(x)/(1+math.exp(x))
    for _ in range(steps):
        p=sigmoid(theta)
        a=int(rng.random()<p)
        theta+=lr*(a-baseline)*(a-p)
    return sigmoid(theta)
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause checks the training settings before any sampling happens. `type(steps) is not int` rejects non-integer step counts, because a fractional number of steps is meaningless; `steps < 0` rejects negative ones. `math.isfinite(lr)` rejects infinite or `NaN` learning rates, and `lr <= 0` rejects zero or negative ones — a zero learning rate would run the loop and learn nothing, and a negative one would train the policy toward the worse action. `math.isfinite(baseline)` rejects a non-finite baseline. Anything failing these checks raises `ValueError("invalid training settings")` before a single sample is drawn.

`rng = random.Random(seed)` creates a local random-number generator seeded by `seed`. Local matters: the function does not touch the global random state, so calling it twice with the same seed gives the same result, and calling it does not disturb any other randomness in your program. The test in [test_lab.py](test_lab.py) relies on this: `train(3, 100, 0.1)` must equal itself on a second call.

`theta = 0.` starts the logit at zero, so $p = \sigma(0) = 0.5$ — a fair coin. Every run starts from the same place, which is what makes runs comparable across seeds, learning rates, and baselines.

The `sigmoid` helper is written in a numerically stable form: for $x \geq 0$ it computes $\frac{1}{1 + e^{-x}}$, and for $x < 0$ it computes $\frac{e^x}{1 + e^x}$. Here $x$ is the logit and $e$ is Euler's number. The two forms are algebraically identical, but the first overflows when $x$ is very negative — $e^{-x}$ explodes — and the second overflows when $x$ is very positive.

Splitting on the sign keeps both exponentials small. In this chapter $\theta$ stays small, so the split never matters numerically; it matters as a habit, because the same function in a real trainer sees logits in the hundreds.

The loop body is three lines, and it is the whole algorithm. `p = sigmoid(theta)` computes the current probability of action $1$. `a = int(rng.random() < p)` samples the action: a uniform draw below $p$ gives $a = 1$, otherwise $a = 0$. And `theta += lr * (a - baseline) * (a - p)` is the REINFORCE update itself: the learning rate $lr$ times the reward-minus-baseline $(a - baseline)$ — the reward is $a$ itself, $1$ for action $1$ and $0$ for action $0$ — times the score $(a - p)$.

Read it as three factors: how big a step, how good the action was relative to the baseline, and which direction the log-probability should move.

After the loop, `return sigmoid(theta)` converts the final logit back to a probability. The function returns $p$, not $\theta$, because the probability is the quantity the chapter reasons about: the expected reward is $p$, the exact gradient is $p(1 - p)$, and the test asserts on $p$.

### Trying it with the hand trace

Run the numbers from Section 3 through the function and check that they match your hand computation:

```python
assert train(1, 0, 0.1) == 0.5              # no steps: a fair coin
assert abs(train(1, 1, 0.1) - 0.512497) < 1e-6   # one win, theta = 0.05
assert abs(train(1, 4, 0.1) - 0.524668) < 1e-6   # two wins in four steps
assert abs(train(1, 1, 0.1, 0.5) - 0.506250) < 1e-6  # baseline halves the first step
assert train(1, 2000, 0.1, 0.5) > 0.9       # long run converges past 0.9
```

These assertions are the contract, written as checks. The first four are the hand trace from Section 3, reproduced by the code. The last one is the test from [test_lab.py](test_lab.py): after $2{,}000$ steps with seed $1$, learning rate $0.1$, and baseline $0.5$, the final probability is $0.994721$, comfortably above $0.9$. Run them with `python scripts/check.py 52-reinforce-bandit --exercise`.

### The long run, measured

The test only asserts that the long run passes $0.9$. The actual numbers are worth seeing, because they show how the baseline changes the trajectory rather than the destination:

| Steps | $b = 0$ | $b = 0.5$ |
|---|---|---|
| 0 | 0.5 | 0.5 |
| 1 | 0.512497 | 0.506250 |
| 10 | 0.570015 | 0.561171 |
| 50 | 0.769295 | 0.748395 |
| 100 | 0.871092 | 0.862849 |
| 2000 | 0.994775 | 0.994721 |

Every cell is the output of `train(1, steps, 0.1, b)` — a real run, not a sketch. Two things stand out. First, the baseline- $0.5$ run is slightly behind at every horizon, because its per-step updates are smaller when the reward beats the baseline by only $0.5$. Second, both runs end at the same place: $0.994775$ against $0.994721$, a difference of $0.000054$.

The baseline changed the path, not the destination. That is consistent with Section 8: the baseline does not change the expected update, so it does not change where the policy ends up on average. What it changes is the noise along the way, and Section 6 measures that noise directly.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

An update that only works when the inputs are clean is a demo. The interesting part of the design is the failure modes, because a training loop meets far more confusing inputs in production than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**Invalid training settings.** A zero learning rate, a negative step count, or a non-finite baseline all raise `ValueError` before any sampling. Here $lr = 0$ would run the loop and return $0.5$ regardless of the data — silent non-learning, the worst kind of failure, because the code looks like it ran. The guard clause exists so that a broken caller fails loudly at the entrance, instead of quietly returning a coin flip. The test in [test_lab.py](test_lab.py) checks one of these: `train(1, 10, 0)` must raise `ValueError`.

**A baseline that depends on the action.** The update is unbiased only when the baseline is independent of the sampled action. Suppose you set the baseline to the sampled reward itself, $b = a$. Then $r - b = a - a = 0$ on every step, the update is identically zero, and the policy never moves.

The expected gradient is $0$, but the true gradient is $p(1 - p) = 0.25$ at $p = 0.5$ — a bias of $-0.25$, the whole signal, thrown away. Section 6 works this out in full. The lesson is sharp: the baseline must be computable without knowing which action was sampled.

**The sigmoid saturates.** As $\theta$ grows, $p$ approaches $1$ and the score $1 - p$ approaches $0$. Updates get smaller and smaller, and the policy crawls toward $p = 1$ without ever reaching it. After $2{,}000$ steps the run reaches $0.994775$; the remaining $0.005225$ takes far longer than the first $0.49$.

This is not a bug. It is the geometry of the sigmoid: the gradient $p(1 - p)$ vanishes at the edges. If you need the policy to actually reach $1$, you need a different parameterization, not a bigger learning rate — a bigger learning rate just makes the early steps noisier.

**The seed is the experiment.** Two runs with different seeds can look like two different algorithms. After $100$ steps with learning rate $0.1$ and baseline $0$, seed $1$ gives $0.871092$; across $30$ seeds the mean is $0.8663$ with a standard deviation of $0.0090$, a minimum of $0.8452$ and a maximum of $0.8806$.

Those are real runs, and the spread is small here — but it is not zero, and on a harder problem it would dominate the comparison. Never compare two settings on one seed each. Section 9 returns to this.

> **Common mistake.** Treating one training curve as evidence that a baseline "works" or "does not work". A single curve confounds the baseline with the seed: the draws differ, the early wins differ, and the trajectories diverge for reasons that have nothing to do with the baseline. Compare baselines the way Section 6 does — freeze the policy, sample many times, and measure the mean and variance of the estimator itself — or average training curves over many seeds. A single seed proves nothing about variance.

**The silent danger: the reward is the action.** In this chapter the reward is $r = a$, a deterministic function of the action. Real rewards are noisy, delayed, and sometimes wrong. Nothing in this code checks whether the reward means what you think it means. If the reward signal is corrupted — a mislabeled click, a delayed conversion, a reward-hacking shortcut — then the update will faithfully push the policy toward the corrupted signal, and no baseline will save it.

The baseline manages variance. It cannot fix a wrong reward. That is why Lesson 73, reward audit, exists, and why a broken reward is a data problem, not an optimization problem.

<a name="chapter-section-6"></a>

## 6. The hard question: how noisy is one sample?

So far we have used the update. Now let us measure it, because the measurement is where the baseline earns its keep — and where a naive reading of it goes wrong.

Freeze the policy at $p = 0.5$, so $\theta = 0$ and the exact gradient is $p(1 - p) = 0.25$. Here $p = 0.5$ is the frozen probability and $0.25$ is the exact gradient from Section 7. Sample the estimator $g = (r - b)(a - p)$ ten thousand times with seed $7$ and compute its sample mean and variance.

The reward is $r = a$, so the estimator takes only two values: for $a = 1$ it is $(1 - b)(1 - p)$, and for $a = 0$ it is $b \cdot p$.

| Baseline $b$ | Values of $g$ | Exact mean | Sampled mean | Exact variance | Sampled variance |
|---|---|---|---|---|---|
| $0$ | $0.5$ or $0$ | $0.25$ | $0.2515$ | $0.0625$ | $0.0625$ |
| $0.5$ | $0.25$ or $0.25$ | $0.25$ | $0.2500$ | $0$ | $0.0000$ |

Read the table slowly, because it contains the whole chapter in miniature.

With $b = 0$, the estimator is $0.5$ half the time and $0$ half the time. Its mean is $0.25$ — the exact gradient — and its variance is $0.0625$. The sampled mean over $10{,}000$ draws is $0.2515$, within sampling error of $0.25$. The estimator is unbiased and noisy: half the samples say "push hard" and half say "do nothing", and the average is right.

With $b = 0.5$, the estimator is $0.25$ every single time. Both actions produce the same number: for $a = 1$, $(1 - 0.5)(1 - 0.5) = 0.25$; for $a = 0$, $(0 - 0.5)(0 - 0.5) = 0.25$. The variance is exactly zero. Every sample is the exact gradient. This is not an approximation and not a lucky seed — it is arithmetic, and Section 7 proves it holds for every $p$ at the baseline $b = 1 - p$.

![Two dice on a scale](../../docs/diagrams/textbook/52-two-dice.svg)
**Figure 52.3.** Baseline b = 0 wobbles between 0.5 and 0; baseline b = 0.5 is 0.25 every time — and both average exactly 0.25.

That zero variance is a special case, and it would be dishonest to present it as the general story. It happens because the reward here is deterministic: $r = a$ has no noise of its own, so a well-chosen constant can cancel the sampling noise exactly. With a noisy reward — a click that sometimes fails, a conversion that sometimes never arrives — no constant baseline can remove all the variance.

The baseline removes the variance that comes from the action sampling. It cannot remove the variance that comes from the reward itself.

Now the counterexample that breaks the naive story. Suppose the baseline depends on the sampled action: set $b = a$, the reward itself. Then $r - b = 0$ on every step, the estimator is identically $0$, and its mean is $0$ — but the exact gradient is $0.25$. The bias is $-0.25$, the entire signal.

The variance is zero, the mean is wrong, and the policy never moves. This is the cheapest way to get a "low-variance" estimator: subtract the very thing you are trying to learn. A variance of zero means nothing without an unbiased mean, and any baseline that peeks at the sampled action buys its low variance with bias.

> **Key idea.** A baseline trades variance for nothing — if it is action-independent, the mean stays exactly right. The optimal constant baseline for this reward is $b = 1 - p$, and at $p = 0.5$ that is $0.5$, where the variance is exactly zero. But a baseline that depends on the sampled action is not a baseline at all: it is a bias, and it can delete the whole gradient while reporting a variance of zero.

The training curves in Section 4 are consistent with this measurement, and they also show its limits. Over $30$ seeds at $100$ steps, the baseline- $0$ run has mean final $p = 0.8663$ and standard deviation $0.0090$; the baseline- $0.5$ run has mean $0.8654$ and standard deviation $0.0098$. The spreads are nearly identical — the frozen-policy variance advantage of the baseline does not show up as a tighter spread of final probabilities after $100$ steps.

Why? Because during training the policy moves, $p$ changes, the baseline $0.5$ stops being optimal, and the draws differ across runs. Frozen-policy variance and training-run spread are different quantities. The first is what the baseline controls. The second is what you actually care about, and it is dominated by everything else. Do not conflate them.

<a name="chapter-section-7"></a>

## 7. From code to expectation

The sampled estimator is noisy. The exact gradient is not. This section derives the exact gradient, proves the baseline does not change it, and finds the baseline that removes the variance — all by hand, so that the code in Section 4 is never a mystery.

Start with the expected reward. The policy chooses action $1$ with probability $p$ and earns $1$, and chooses action $0$ with probability $1 - p$ and earns $0$. So the expected reward is $J(\theta) = p \cdot 1 + (1 - p) \cdot 0 = p$, where $p = \sigma(\theta)$ is the probability of action $1$ and $\theta$ is the logit. Learning means pushing $p$ toward $1$, and the gradient tells you how fast $J$ changes when $\theta$ changes.

The derivative of the sigmoid is $\frac{d\sigma}{d\theta} = \sigma(\theta)(1 - \sigma(\theta)) = p(1 - p)$. Here $\sigma(\theta)$ is the sigmoid, $p$ is the probability of action $1$, and $p(1 - p)$ is the product that appears everywhere in this chapter. So the exact gradient is:

$$\frac{dJ}{d\theta} = p(1 - p)$$

Here $\frac{dJ}{d\theta}$ is the derivative of the expected reward with respect to the logit, $p$ is the probability of action $1$, and $p(1 - p)$ is the exact gradient. At $p = 0.5$ it is $0.25$; at $p = 0.25$ or $p = 0.75$ it is $0.1875$; at $p = 0.9$ it is $0.09$.

The gradient is largest in the middle, where the policy is most uncertain, and vanishes at the edges, where the policy is most confident. That is the same shape as the shrinking updates in Section 3, now derived rather than observed.

Now the estimator. The sampled gradient is $g = (r - b)(a - p)$, where $r = a$ is the reward, $b$ is a constant baseline, $a$ is the sampled action, and $p$ is the probability of action $1$. Take its expectation over the sampling of $a$. Action $1$ occurs with probability $p$ and gives $g = (1 - b)(1 - p)$; action $0$ occurs with probability $1 - p$ and gives $g = (0 - b)(0 - p) = bp$. So:

$$\mathbb{E}[g] = p(1 - b)(1 - p) + (1 - p)bp = p(1 - p)(1 - b + b) = p(1 - p)$$

Here $\mathbb{E}[g]$ is the expected value of the estimator, $p$ is the probability of action $1$, and $b$ is the constant baseline. The baseline cancels: $(1 - b) + b = 1$. The expectation is $p(1 - p)$ — the exact gradient — for every constant $b$. That is the unbiasedness proof, and it is one line once you write out the two cases.

The reason it works is the score function: $\mathbb{E}[a - p] = p(1 - p) + (1 - p)(-p) = 0$. The score has mean zero, so anything constant multiplied by it vanishes in expectation. Section 8 proves this in general.

The variance is where the baseline matters. The estimator takes two values, so its variance is $\mathbb{E}[g^2] - \mathbb{E}[g]^2$. Computing $\mathbb{E}[g^2]$ over the two cases:

$$\mathbb{E}[g^2] = p(1 - b)^2(1 - p)^2 + (1 - p)b^2p^2$$

Here $p$ is the probability of action $1$ and $b$ is the constant baseline. Subtracting the squared mean $p^2(1 - p)^2$ gives the variance. At $p = 0.5$ and $b = 0$: $\mathbb{E}[g^2] = 0.5 \times 1 \times 0.25 = 0.125$, minus $0.0625$, gives a variance of $0.0625$ — matching the table in Section 6. At $p = 0.5$ and $b = 0.5$: $\mathbb{E}[g^2] = 0.5 \times 0.25 \times 0.25 + 0.5 \times 0.25 \times 0.25 = 0.0625$, minus $0.0625$, gives a variance of $0$.

Minimize the variance over $b$. Differentiating $\mathbb{E}[g^2]$ with respect to $b$ and setting it to zero gives $b = 1 - p$. Here $b$ is the optimal constant baseline and $p$ is the probability of action $1$. At that baseline, both actions produce the same estimator value: for $a = 1$, $(1 - (1 - p))(1 - p) = p(1 - p)$; for $a = 0$, $(0 - (1 - p))(0 - p) = (1 - p)p = p(1 - p)$.

The estimator is constant, equal to the exact gradient, and its variance is zero. Check it at $p = 0.25$: the optimal baseline is $b = 0.75$, both actions give $0.1875$, and a $20{,}000$-sample run with seed $5$ reports a sample mean of $0.1875$ and a sample variance of $0.000000$. The arithmetic holds at every $p$, not just at $0.5$.

Three warnings belong next to this pretty result. First, the optimal baseline $b = 1 - p$ depends on $p$, which changes during training — a fixed $b = 0.5$ is optimal only at $p = 0.5$. Second, the zero variance depends on the reward being deterministic: with a noisy reward, the variance cannot reach zero, because the reward noise survives any constant baseline.

Third, the variance formula above is for the frozen policy. During training, $p$ moves, the draws accumulate, and the final spread across seeds is a different quantity — Section 6 measured it, and the baseline barely changed it at $100$ steps. The zero-variance result is a fact about the estimator, not a promise about training.

<a name="chapter-section-8"></a>

## 8. The mathematics of the score function

Everything so far has been about one Bernoulli policy. Now step back and derive the estimator from the beginning, because the derivation shows where each piece comes from — and where the guarantees stop.

Start with the general definition. The expected reward is $J(\theta) = \sum_a \pi(a) \, r(a)$, where the sum runs over all actions $a$, $\pi(a)$ is the probability of action $a$ under the policy, $r(a)$ is the reward for action $a$, and $\theta$ is the policy parameter. Differentiate with respect to $\theta$:

$$\nabla_\theta J(\theta) = \sum_a \nabla_\theta \pi(a) \, r(a)$$

Here $\nabla_\theta J(\theta)$ is the gradient of the expected reward, $\nabla_\theta \pi(a)$ is the gradient of the probability of action $a$, and $r(a)$ is the reward for action $a$. The sum is over actions the policy might take, weighted by their rewards. The problem is that this sum is over all actions — in a real problem you cannot enumerate them — and the gradient is inside the probability, not inside a logarithm you can sample.

The log-derivative trick fixes both problems. It uses the identity $\nabla_\theta \pi(a) = \pi(a) \nabla_\theta \log \pi(a)$, which follows from the chain rule: $\nabla_\theta \log \pi(a) = \frac{\nabla_\theta \pi(a)}{\pi(a)}$. Here $\pi(a)$ is the probability of action $a$, $\log$ is the natural logarithm, and $\nabla_\theta$ is the gradient with respect to $\theta$. Substituting:

$$\nabla_\theta J(\theta) = \sum_a \pi(a) \, \nabla_\theta \log \pi(a) \, r(a) = \mathbb{E}_{a \sim \pi}[r(a) \nabla_\theta \log \pi(a)]$$

Here $\mathbb{E}_{a \sim \pi}$ means the expectation over actions sampled from the policy $\pi$, $r(a)$ is the reward, and $\nabla_\theta \log \pi(a)$ is the score function. The gradient is now an expectation over sampled actions. Sample one action, compute $r(a) \nabla_\theta \log \pi(a)$, and you have an unbiased estimator of the gradient. That is REINFORCE. The sum over all actions became a sample of one action, and the price is variance.

For the Bernoulli policy, the score function is $a - p$. Derive it: $\pi(1) = p = \sigma(\theta)$ and $\pi(0) = 1 - p$. The log-probabilities are $\log \pi(1) = \log p$ and $\log \pi(0) = \log(1 - p)$. Differentiating with respect to $\theta$ and using $\frac{dp}{d\theta} = p(1 - p)$ gives $\frac{d}{d\theta} \log \pi(1) = \frac{1}{p} \cdot p(1 - p) = 1 - p$ and $\frac{d}{d\theta} \log \pi(0) = \frac{1}{1 - p} \cdot (-p(1 - p)) = -p$.

Here $p$ is the probability of action $1$ and $\theta$ is the logit. Both cases are $a - p$: when $a = 1$ the score is $1 - p$, and when $a = 0$ it is $-p$. The code computes exactly this as `(a - p)`.

![Balance scale](../../docs/diagrams/textbook/52-balance-scale.svg)
**Figure 52.4.** One sampled action against the exact gradient p(1 − p): the scale balances on average but wobbles on every single sample.

Now the baseline, in general. The score function has mean zero under the policy:

$$\mathbb{E}_{a \sim \pi}[\nabla_\theta \log \pi(a)] = \sum_a \pi(a) \frac{\nabla_\theta \pi(a)}{\pi(a)} = \sum_a \nabla_\theta \pi(a) = \nabla_\theta \sum_a \pi(a) = \nabla_\theta 1 = 0$$

Here the sum runs over all actions $a$, $\pi(a)$ is the probability of action $a$, and the last step uses the fact that probabilities sum to $1$, whose gradient is $0$. So for any constant $b$ — any number that does not depend on the sampled action — $\mathbb{E}[b \nabla_\theta \log \pi(a)] = b \cdot 0 = 0$. Subtracting the baseline changes nothing in expectation:

$$\mathbb{E}[(r(a) - b) \nabla_\theta \log \pi(a)] = \mathbb{E}[r(a) \nabla_\theta \log \pi(a)] = \nabla_\theta J(\theta)$$

Here $r(a)$ is the reward, $b$ is the action-independent baseline, and $\nabla_\theta \log \pi(a)$ is the score function. That is the general unbiasedness proof. Section 7 was the two-action special case; this is the same argument with the sum left general.

The honest summary of the mathematics is one paragraph: the log-derivative trick turns a sum over all actions into an expectation over sampled actions, the score function $a - p$ is the gradient of the log-probability, its mean is zero, and that zero mean is what lets a constant baseline change the variance without changing the expectation.

Everything else — the variance formula, the optimal baseline, the training dynamics — is arithmetic around this core. What the mathematics does not give you is a guarantee about a single run: unbiasedness is a statement about the average over many samples, and one sample can point the wrong way. That is why Section 6 measured the variance instead of trusting the proof.

<a name="chapter-section-9"></a>

## 9. The cost of learning from one sample at a time

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what a single sample can and cannot tell you, and how many samples learning actually needs.

Each step of `train` uses exactly one sampled action. One sample gives one bit of information: which action was taken and what it earned. The exact gradient $p(1 - p)$ is the average over infinitely many such samples. With a finite number of steps, the policy follows a random walk whose drift is the true gradient and whose noise is the estimator variance.

The learning rate sets the size of each step of that walk: too small, and the walk never gets anywhere; too large, and the noise throws it around.

Watch what the learning rate does. The chapter fixes $lr = 0.1$, and after $2{,}000$ steps the policy reaches $p = 0.994775$. The updates shrink as $p$ grows, because the score $1 - p$ shrinks — the walk slows down as it approaches the top. That is the sigmoid geometry from Section 7, and it means the last stretch from $0.99$ to $0.999$ takes far longer than the first stretch from $0.5$ to $0.9$. A constant learning rate on a saturating parameterization is a slow finish by construction.

The seed spread from Section 5 is the other cost. After $100$ steps with $lr = 0.1$ and $b = 0$, thirty seeds give a mean final $p$ of $0.8663$ and a standard deviation of $0.0090$; with $b = 0.5$ the mean is $0.8654$ and the standard deviation is $0.0098$.

The spread is small because $100$ steps average out the per-step noise: the variance of the average of $100$ roughly independent updates is about $1/100$ of the per-step variance. That averaging is the only reason a one-sample estimator works at all. A single update is nearly useless — it is $0.5$ or $0$ with baseline $0$ — but a hundred of them, averaged by the walk itself, point the right way.

The same arithmetic explains why the baseline barely changed the $100$-step spread even though it removed all the frozen-policy variance. The baseline removes the variance of the estimator at a fixed $p$. But during training, $p$ moves, the optimal baseline moves with it, and a fixed $b = 0.5$ is optimal only near $p = 0.5$.

By step $50$, $p$ is already around $0.75$, where the optimal baseline is $0.25$, not $0.5$. The fixed baseline is chasing a moving target. A baseline that tracks the policy — an average of recent rewards, or a learned value function — is the practical answer, and Section 10 says what that looks like.

Notice the pattern across Sections 7, 8, and 9. The mathematics gives you an unbiased estimator, a zero-variance special case, and a clean exact gradient. The measurements give you a spread across seeds, a baseline that stops being optimal as the policy moves, and a slow finish near saturation. The mathematics is the reason the algorithm works.

The measurements are the reason it works slowly. That is what policy-gradient engineering is: the estimator gives you a direction, and the variance, the learning rate, and the baseline decide whether you get there.

<a name="chapter-section-10"></a>

## 10. REINFORCE, actor-critic, and the value baseline

Three methods sit on the same spectrum, and choosing between them is easier once you have seen the score-function estimator working. They differ in one thing: where the baseline comes from.

**REINFORCE with no baseline** uses the update $r(a - p)$, where $r$ is the sampled reward, $a$ is the sampled action, and $p$ is the probability of action $1$. It is the method of this chapter with $b = 0$. It is simple, it is unbiased, and it is noisy: with the reward $r = a$, half the samples say "push hard" and half say nothing. Use it to understand the idea. Do not use it to train anything with a noisy reward, because the variance will drown the signal.

**REINFORCE with a constant baseline** uses the update $(r - b)(a - p)$, where $b$ is a fixed number such as $0.5$ or a running average of recent rewards. It is still unbiased, and it is the method of this chapter with $b = 0.5$. Its weakness is the one Section 9 measured: a fixed baseline is optimal at one value of $p$ and drifts out of optimality as the policy moves.

A running average helps, because it tracks the policy, but it is still a single number summarizing a whole distribution of rewards.

**Actor-critic** replaces the constant baseline with a learned value function $V(s)$, an estimate of the expected reward from state $s$. The update becomes $(r - V(s))(a - p)$, where $V(s)$ is the critic's prediction. Here $s$ is the state, $r$ is the sampled reward, and $V(s)$ is the baseline the critic provides.

The critic learns alongside the policy, so the baseline tracks the policy automatically, and in multi-step problems it also carries information about the future, not just the present reward. Its weakness is new: the critic can be wrong, and a wrong critic biases the update in a way a constant baseline never does. Actor-critic trades the variance problem for a function-approximation problem.

These three compose in history, not in code: REINFORCE is the base case, the constant baseline is the first fix, and the critic is the fix that scales to long horizons. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with a constant baseline, and measure the estimator variance at a frozen policy before training. If the variance is small, the constant baseline is enough. If the reward is noisy or the horizon is long, the baseline must track the policy — a running average first, a learned critic when the state matters. Change the baseline only when the measurement says the variance is the problem, not because a fancier method exists.

The common failure is the reverse: adding a critic to a problem where a constant baseline already removes the variance, and concluding that "actor-critic doesn't work" when the critic's own approximation error was the problem. The baseline is the last place to add complexity, not the first.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real training runs.

> **Misunderstanding 1 — "The baseline changes what the policy learns."** No. An action-independent baseline changes the variance of the update, not its expectation. The expected update is $p(1 - p)$ for every constant $b$. The long runs in Section 4 confirm it: after $2{,}000$ steps, $b = 0$ reaches $0.994775$ and $b = 0.5$ reaches $0.994721$. Same destination, different noise along the way.

> **Misunderstanding 2 — "Zero variance means the estimator is perfect."** No. The action-dependent baseline $b = a$ has zero variance and a bias of $-0.25$ — the whole gradient, deleted. Variance is meaningless without an unbiased mean. Always check the expectation first, then the variance.

> **Misunderstanding 3 — "A baseline of 0.5 is optimal."** No. The optimal constant baseline is $b = 1 - p$, which equals $0.5$ only when $p = 0.5$. As the policy learns and $p$ moves, the fixed baseline drifts out of optimality. A baseline is optimal at a point, not in general.

> **Misunderstanding 4 — "Lower frozen-policy variance means tighter training curves."** No. Section 6 measured both: the baseline removed all frozen-policy variance, yet the spread of final probabilities after $100$ steps was nearly identical ($0.0090$ against $0.0098$). Frozen-policy variance and training-run spread are different quantities, and the second is dominated by everything the first ignores.

> **Misunderstanding 5 — "REINFORCE needs a neural network."** No. REINFORCE needs a parameterized policy and a sampled reward. Here the policy is one number, $\theta$, and the network is a sigmoid. The estimator, the baseline, and the variance argument are all visible with one parameter. A network adds capacity. It does not change the update.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing the update by hand before trusting code.

### Q1 · Beginner: trace three steps by hand

**Question.** With learning rate $0.1$, baseline $0$, and seed $1$, the first three draws are $0.134364$, $0.847434$, $0.763775$. Trace $\theta$ and $p$ through three steps, starting from $\theta = 0$.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Step 1: $p = \sigma(0) = 0.5$. The draw $0.134364$ is below $0.5$, so $a = 1$ and $r = 1$. The update is $0.1 \times (1 - 0) \times (1 - 0.5) = 0.05$, so $\theta = 0.05$ and $p = \sigma(0.05) = 0.512497$. Step 2: the draw $0.847434$ is above $0.512497$, so $a = 0$ and $r = 0$.

The update is $0.1 \times (0 - 0) \times (0 - 0.512497) = 0$, so $\theta$ stays $0.05$ and $p$ stays $0.512497$. Step 3: the draw $0.763775$ is again above $0.512497$, so $a = 0$, $r = 0$, and the update is again $0$.

**Answer.** After three steps, $\theta = 0.05$ and $p = 0.512497$. The code agrees: `train(1, 3, 0.1)` returns $0.512497$.

**What this teaches.** With baseline $0$, only wins move the policy. Two of the first three steps do nothing, and the trace shows why: the factor $(r - b)$ is zero whenever the reward equals the baseline. If you got a nonzero update on step 2, you probably multiplied the score without the reward factor.

</details>

### Q2 · Calculation: exact gradient at three probabilities

**Question.** Compute the exact gradient $p(1 - p)$ at $p = 0.25$, $p = 0.5$, and $p = 0.9$. At which $p$ is learning fastest, and why does it slow down near $p = 1$?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** At $p = 0.25$: $0.25 \times 0.75 = 0.1875$. At $p = 0.5$: $0.5 \times 0.5 = 0.25$. At $p = 0.9$: $0.9 \times 0.1 = 0.09$. Learning is fastest at $p = 0.5$, where the gradient is $0.25$ — the policy is most uncertain there, and each sample moves it the most.

Near $p = 1$, the gradient $p(1 - p)$ approaches $0$ because the factor $(1 - p)$ approaches $0$: the score for action $1$ is $1 - p$, so wins barely move a policy that is already confident. Verify with code: `train(1, 2000, 0.1, 0.5)` reaches $0.994721$, and the last stretch from $0.99$ upward takes far longer than the first stretch from $0.5$.

**Answer.** $0.1875$, $0.25$, $0.09$. Fastest at $p = 0.5$.

**What this teaches.** The gradient is largest where the policy is most uncertain and vanishes where it is most confident. That shape — $p(1 - p)$ — is the sigmoid's derivative, and it is why a constant learning rate finishes slowly. If you thought the gradient grows with $p$, you were thinking of the reward, not its derivative.

</details>

### Q3 · Coding: implement and test the update

**Question.** Implement `train(seed, steps, lr, baseline=0)` and add tests for the zero-step case, the long-run convergence, and one invalid input.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): validate the settings, seed a local generator, start at $\theta = 0$, loop the three-line update, and return the final sigmoid. The tests in [test_lab.py](test_lab.py) check that `train(1, 0, 0.1)` equals $0.5$ — no steps, no learning — that `train(1, 2000, 0.1, 0.5)` exceeds $0.9$ — the long run converges — and that `train(1, 10, 0)` raises `ValueError`, because a zero learning rate is invalid.

Add a second invalid-input test of your own: `train(1, -5, 0.1)` must raise `ValueError`, because a negative step count is meaningless.

```python
def test_negative_steps(self):
    with self.assertRaises(ValueError):
        train(1, -5, 0.1)
```

**What this teaches.** The guard clause is part of the contract, not decoration. A test that only checks correct values cannot catch an implementation that silently accepts impossible settings. Negative tests — tests that something *must* fail — are how you prove the guard works.

</details>

### Q4 · Intermediate: the optimal constant baseline

**Question.** At $p = 0.25$, find the constant baseline $b$ that makes the estimator variance zero, and verify it by computing the estimator value for each action. Here $p$ is the probability of action $1$ and $b$ is the baseline.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The estimator is $g = (r - b)(a - p)$ with $r = a$. For $a = 1$ it is $(1 - b)(1 - p)$; for $a = 0$ it is $bp$. The two values are equal when $(1 - b)(1 - p) = bp$, which solves to $b = 1 - p$.

At $p = 0.25$, the optimal baseline is $b = 0.75$. Check: for $a = 1$, $(1 - 0.75)(1 - 0.25) = 0.25 \times 0.75 = 0.1875$; for $a = 0$, $0.75 \times 0.25 = 0.1875$. Both actions give $0.1875$, which is the exact gradient $p(1 - p) = 0.1875$.

The estimator is constant, so its variance is zero. A $20{,}000$-sample run with seed $5$ confirms it: sample mean $0.1875$, sample variance $0.000000$.

**Answer.** $b = 0.75$; both actions give $0.1875$; variance zero.

**What this teaches.** The optimal constant baseline is $b = 1 - p$, and it makes the estimator constant for this deterministic reward. If you answered $b = 0.25$ — the expected reward — you chose the baseline that centers the reward, not the one that cancels the sampling noise. They agree only at $p = 0.5$. And if you concluded that zero variance is achievable in general, remember Section 6: it depends on the reward being deterministic.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that a baseline actually helps training, rather than merely changing the numbers?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze the policy at $p = 0.5$ and sample the estimator $10{,}000$ times for each baseline — $b = 0$, $b = 0.5$, and the action-dependent $b = a$ — and report the sample mean and variance against the exact gradient $0.25$. The measured values are in Section 6: $b = 0$ gives mean $0.2515$ and variance $0.0625$; $b = 0.5$ gives mean $0.2500$ and variance $0.0000$; $b = a$ gives mean $0$ and variance $0$, a bias of $-0.25$.

Then, separately, train with a fixed learning rate over $30$ seeds and report the mean and spread of the final probability after $100$ steps: $b = 0$ gives mean $0.8663$ and standard deviation $0.0090$; $b = 0.5$ gives mean $0.8654$ and standard deviation $0.0098$. The frozen-policy measurement shows the baseline working; the training measurement shows it barely changing the spread. Report both, and say which one answers which question.

**Limits.** A deterministic bandit establishes mechanism behavior, not production performance. It has one parameter, no state, no noisy reward, and no advantage estimation error. A real policy has all four, and any of them can dominate the effect of the baseline. A frozen-policy variance of zero does not imply faster training, as the $30$-seed comparison shows. State these limits in the report, alongside the results, and do not present toy numbers as evidence about LLM training.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

REINFORCE learns from one sampled action by multiplying the reward-minus-baseline by the score function $a - p$, and the average of that product is exactly the gradient $p(1 - p)$. A constant baseline changes the variance of the update but not its average, and the optimal constant baseline $b = 1 - p$ makes the estimator constant — variance zero — for this deterministic reward.

A baseline that depends on the sampled action is not a baseline at all: it biases the update and can delete the whole gradient. The mathematics is clean — the log-derivative trick, the zero-mean score, the sigmoid derivative — but a single sample is nearly useless, and learning works only because hundreds of noisy updates average out.

The baseline that is optimal at a frozen policy drifts out of optimality as the policy moves, which is why practical baselines track the policy instead of standing still. And the sigmoid saturates, so the finish is slow by construction: the gradient vanishes exactly where the policy is most confident.

**Self-check.** Can you trace three steps of `train` by hand from the seed, without running the code? Can you prove that a constant baseline does not change the expected update, and find the baseline that makes the variance zero at $p = 0.25$? Can you explain why the $30$-seed training spread barely changed even though the frozen-policy variance went to zero?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 52-reinforce-bandit --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into the exact variance formula, the action-dependent baseline trap, and a layered research experiment. Lesson 53 turns from learning a policy to searching over sequences — the point where sampling gives way to planning.
