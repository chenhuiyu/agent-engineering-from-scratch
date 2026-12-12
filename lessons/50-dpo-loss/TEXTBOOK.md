# DPO: learning from "this one, not that one"

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 49, especially the clipped objective (Lesson 49)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have computed the DPO loss by hand and in code, and you will know exactly why the reference policy is in the formula. Second pass: Sections 5–9, then run the comparison in the extension design in Section 12 and change one variable at a time.

The mathematics in Sections 6 and 8 is the reason the code in Section 4 takes four log-probabilities and one $\beta$. Read them in that order and the margin will feel earned rather than arbitrary.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a preference](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the loss](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: where does the loss come from?](#chapter-section-6)
- [7. From code to numbers](#chapter-section-7)
- [8. The mathematics of the margin and the temperature](#chapter-section-8)
- [9. The cost of the reference and the length trap](#chapter-section-9)
- [10. DPO, RLHF, and supervised fine-tuning](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a preference

The reference already favors the chosen answer by a log-probability gap of 2. The trained model shows the same gap. Is the relative preference stronger?

![Three-panel example: Reference model — Chosen − rejected = 2 — It already favors the chosen answer / Current model — Chosen − rejected = 2 — Its log-probability gap is unchanged / Relative margin — 2 − 2 = 0 — Loss is ln 2, not zero](../../docs/diagrams/textbook/50-mobile-example.svg)
**Figure 50.1.** Loss is ln 2, not zero.

Imagine you run a chatbot, and a user asks it a question. The chatbot gives two different answers — one helpful and concise, one rambling and slightly wrong. A human reader looks at both and says: "this one, not that one." That judgement is a preference, and it is the cheapest, most abundant signal in alignment work. People are far better at comparing two answers than at assigning an absolute score to one.

The standard way to use preferences used to be a three-stage pipeline: train a reward model on the preferences, then train the policy against that reward model with reinforcement learning, then worry about the whole thing drifting away from the original model. Each stage has its own failure modes, its own hyperparameters, and its own way to silently go wrong. The reward model can be gamed. The RL step can collapse. The KL penalty that anchors the policy needs tuning, and tuning it means retraining everything.

Direct preference optimization asks whether the middle step is necessary at all. The key observation is that a reward model and a policy are not independent objects: under the standard KL-regularized setup, the optimal policy *is* the reward model, rewritten. If you know the policy and the reference, you can read off the implied reward — and if you can read off the reward, you can train on preferences directly, with a single loss, no reward model, and no RL loop. That is DPO: one loss function, four log-probabilities, and a temperature.

> **Key idea.** A preference is a comparison, and a comparison only needs a margin. DPO turns "this one, not that one" into a number — how much more the policy prefers the chosen answer than the rejected one, relative to a frozen reference — and trains that number upward. If you remember one sentence from this chapter, remember that one.

The mechanism that computes the loss is one short function, and it fits in six lines. But those six lines hide three mistakes that confuse almost everyone the first time they meet them: forgetting the reference correction and training on the raw policy gap, computing the softplus naively and overflowing on large margins, and believing that a loss near zero means the model is aligned. That is the whole chapter, stated in advance.

![Two answer cards, chosen short and tidy with a check and rejected long and rambling with a cross, over a tipped scale held by a reference anchor](../../docs/diagrams/textbook/50-dpo-preference.svg)

**Figure 50.2.** Two answers to the same question: the chosen one is short and tidy, the rejected one long and rambling; the scale tips toward the chosen card while the reference anchor holds it down.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the margin in Section 4 will look like a typo.

### preference pair

A preference pair is two responses to the same prompt, one labelled chosen and one labelled rejected. Here the chosen response, written $y_w$ (for "win"), is the one a human preferred, and the rejected response, written $y_l$ (for "lose"), is the one they did not. The pair is the unit of data: DPO never sees a single response alone, only comparisons.

### log-probability

A log-probability, written $\log \pi(y|x)$, is the natural logarithm of the probability that the policy $\pi$ assigns to the response $y$ given the prompt $x$. Here $\pi$ is the policy, $x$ is the prompt, $y$ is a full response, and $\log \pi(y|x)$ is a negative number — typically between $-20$ and $0$ for a real response — that says how likely the policy thinks that response is. A log-probability of $-2$ means the response is more likely than a log-probability of $-4$, because $-2 > -4$.

### reference policy

The reference policy, written $\pi_{\text{ref}}$, is a frozen copy of the policy from before preference training, usually the supervised fine-tuned model. Here the subscript $\text{ref}$ means "the anchor", and $\pi_{\text{ref}}$ never changes during training. Its log-probabilities are constants, not quantities the optimizer can change. The reference is what stops the policy from drifting arbitrarily far in pursuit of preferences.

### margin

The margin, written $m$, is the policy's preference gap minus the reference's preference gap. In symbols, $m = (\log \pi(y_w|x) - \log \pi(y_l|x)) - (\log \pi_{\text{ref}}(y_w|x) - \log \pi_{\text{ref}}(y_l|x))$, where $y_w$ is the chosen response, $y_l$ is the rejected response, $\pi$ is the policy being trained, and $\pi_{\text{ref}}$ is the frozen reference.

A positive margin means the policy prefers the chosen response *more* than the reference did. A margin of zero means the policy's preference is exactly the reference's. A negative margin means the policy prefers the chosen response *less* than the reference did — it has gone the wrong way.

### beta

Beta, written $\beta$, is a positive number that sets the scale of the margin and the strength of the anchoring to the reference. Here $\beta$ is the temperature: a larger $\beta$ makes the same margin count for more, so the loss pushes harder, and it also means a stronger KL penalty in the objective the loss comes from.

A smaller $\beta$ makes the loss gentler and lets the policy drift further from the reference. The common default in open-source implementations is $\beta = 0.1$, and this chapter's examples use $\beta = 1$ and $\beta = 0.1$ side by side so you can feel the difference.

Notice what is missing from these definitions. There is no reward model, no value network, no rollout loop, no advantage, no clip. That is deliberate. This chapter isolates one component — the preference loss — and studies it until it is boring. Full alignment training adds the data pipeline and the evaluation around it, and Section 9 says exactly which pieces those are.

One more distinction, because it prevents a common confusion later: the margin is a *difference of differences*. The policy gap alone, $\log \pi(y_w|x) - \log \pi(y_l|x)$, says how much the policy prefers the chosen response. The reference gap alone says how much the reference preferred it. The margin subtracts the second from the first, so it measures only the *change* in preference.

If the policy and the reference prefer the chosen response by exactly the same amount, the margin is zero and the loss is $\log 2 \approx 0.6931$, no matter how large the gaps are. Raising both log-probabilities equally does not change the margin at all — and Section 3 shows that number twice, from two different starting points.

Two functions will recur throughout the chapter, so define them here. The **sigmoid** is $\sigma(x) = \frac{1}{1 + e^{-x}}$, where $x$ is any real number and $\sigma(x)$ is a number between $0$ and $1$: it turns a margin into a probability. The **softplus** is $\text{softplus}(x) = \log(1 + e^x)$, where $x$ is any real number; it is the smooth version of $\max(x, 0)$.

The loss is $-\log \sigma(\beta m)$, which equals $\text{softplus}(-\beta m)$ — Section 8 proves the identity — and the code computes the softplus form, because it is the numerically stable one.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us compute the loss by hand for the cases in the tests. Fix the definition first: the margin is $m = (\log \pi(y_w) - \log \pi(y_l)) - (\log \pi_{\text{ref}}(y_w) - \log \pi_{\text{ref}}(y_l))$, and the loss is $-\log \sigma(\beta m) = \text{softplus}(-\beta m)$, where $\beta$ is the temperature, $m$ is the margin, $\sigma$ is the sigmoid, and softplus is $\log(1 + e^x)$. Take each case slowly, because every later section refers back to this table.

**Case 1 — no change from the reference.** The policy assigns log-probabilities $-2$ to the chosen response and $-4$ to the rejected one; the reference assigns $-3$ and $-5$. Here the policy gap is $(-2) - (-4) = 2$, and the reference gap is $(-3) - (-5) = 2$. The margin is $m = 2 - 2 = 0$.

With $\beta = 1$, the loss is $-\log \sigma(0)$. The sigmoid of zero is $\sigma(0) = \frac{1}{1 + e^0} = \frac{1}{2} = 0.5$, so the loss is $-\log 0.5 = \log 2 \approx 0.6931$. The policy prefers the chosen response, but no more than the reference already did, so the loss is at its "no information" value. Check it against the code:

```python
dpo_loss(-2, -4, -3, -5, 1)  # 0.6931471805599453
```

**Case 2 — the same margin, a different scale.** The policy assigns $-2$ and $-3$; the reference assigns $-2.5$ and $-3.5$; $\beta = 0.1$. Here the policy gap is $(-2) - (-3) = 1$, and the reference gap is $(-2.5) - (-3.5) = 1$. The margin is $m = 1 - 1 = 0$ again, so the loss is $-\log \sigma(0.1 \times 0) = -\log \sigma(0) = \log 2 \approx 0.6931$.

Two different starting points, the same margin, the same loss. The loss only sees the margin — never the absolute log-probabilities — which is why raising both policy log-probabilities equally changes nothing. Check it against the code:

```python
dpo_loss(-2, -3, -2.5, -3.5, .1)  # 0.6931471805599453
```

**Case 3 — a positive margin.** The policy gap exceeds the reference gap by $2$, so $m = 2$, with $\beta = 1$. The loss is $-\log \sigma(2)$. The sigmoid of $2$ is $\sigma(2) = \frac{1}{1 + e^{-2}} \approx 0.8808$, so the loss is $-\log 0.8808 \approx 0.1269$. The policy has moved in the right direction, and the loss has fallen from $0.6931$ to $0.1269$. Check it against the code:

```python
dpo_loss(-1, -3, -2, -2, 1)  # 0.1269280110429725
```

Here the inputs are chosen $-1$, rejected $-3$, reference chosen $-2$, reference rejected $-2$: the policy gap is $2$, the reference gap is $0$, so $m = 2 - 0 = 2$.

**Case 4 — a negative margin.** The policy gap is below the reference gap by $1$, so $m = -1$, with $\beta = 1$. The loss is $-\log \sigma(-1)$. The sigmoid of $-1$ is $\sigma(-1) = \frac{1}{1 + e^{1}} \approx 0.2689$, so the loss is $-\log 0.2689 \approx 1.3133$. The policy has moved the wrong way, and the loss has risen above the no-information value of $0.6931$. Check it against the code:

```python
dpo_loss(-3, -2, -2, -2, 1)  # 1.3132616875182228
```

Here the policy gap is $(-3) - (-2) = -1$, the reference gap is $0$, so $m = -1 - 0 = -1$.

**Case 5 — the extremes.** Take a huge positive margin, $m = 999$, with $\beta = 1$: the loss is $-\log \sigma(999)$, and $\sigma(999)$ is $1$ to within floating-point precision, so the loss is $0.0$ — less than $10^{-8}$, as the test requires. The policy has won the comparison completely, and there is nothing left to learn from this pair.

Take a huge negative margin, $m = -1000$, with $\beta = 1$: the loss is $-\log \sigma(-1000)$, and $\sigma(-1000) \approx e^{-1000}$, so the loss is approximately $1000$. The policy has lost the comparison completely, and the loss grows linearly with the size of the mistake. Check both against the code:

```python
dpo_loss(-1, -1000, -2, -2, 1)    # 0.0
dpo_loss(-1001, -1, -2, -2, 1)    # 1000.0
```

| Case | Policy gap | Reference gap | $m$ | $\beta$ | Loss |
|---|---|---|---|---|---|
| 1. No change | 2 | 2 | 0 | 1 | 0.6931 |
| 2. Same margin, small $\beta$ | 1 | 1 | 0 | 0.1 | 0.6931 |
| 3. Positive margin | 2 | 0 | 2 | 1 | 0.1269 |
| 4. Negative margin | -1 | 0 | -1 | 1 | 1.3133 |
| 5a. Huge positive margin | 999 | 0 | 999 | 1 | 0.0 |
| 5b. Huge negative margin | -1000 | 0 | -1000 | 1 | 1000.0 |

Three things in this table deserve attention.

First, **the loss only ever sees the margin**. Cases 1 and 2 have different log-probabilities, different gaps, and different $\beta$ values, and the same loss — because the margin is zero in both. Any two input sets with the same $\beta m$ give the same loss. That is the sense in which DPO is a comparison method: absolute likelihoods do not matter, only the change in preference.

Second, **the loss is asymmetric in a useful way**. A positive margin of $2$ cuts the loss from $0.6931$ to $0.1269$ — a reduction of about $0.57$. A negative margin of $1$ raises it from $0.6931$ to $1.3133$ — an increase of about $0.62$. And the extremes show the shape: the loss saturates at $0$ for large positive margins but grows without bound for large negative ones.

A pair the policy already gets right contributes almost nothing; a pair it gets badly wrong dominates the batch. That asymmetry is the gradient story of Section 6: the loss pushes hardest exactly where the policy is most wrong.

Third, notice what does not happen. Nobody computes a reward. Nobody runs a rollout. Nobody samples from the policy. The loss is a pure function of four stored numbers and one temperature, and the four numbers were computed once, when the data was collected. That is the whole practical appeal of DPO: preference training becomes a supervised loss on frozen data.

<a name="chapter-section-4"></a>

## 4. Building the loss

Here is the complete teaching implementation. It is six lines long, and you should read every one of them, because there is nothing else hiding behind it — no training loop, no reward model, no hidden state.

```python
def dpo_loss(chosen,rejected,ref_chosen,ref_rejected,beta):
    import math
    if not all(math.isfinite(x) for x in (chosen,rejected,ref_chosen,ref_rejected,beta)) or beta<=0:
        raise ValueError("invalid parameters")
    x=-beta*((chosen-rejected)-(ref_chosen-ref_rejected))
    return max(x,0)+math.log1p(math.exp(-abs(x)))
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause checks the inputs before any arithmetic happens. `math.isfinite(x)` rejects infinities and `NaN` for all five inputs, because a single non-finite number would silently poison every downstream computation: a `NaN` log-probability makes the margin `NaN`, the loss `NaN`, and the gradient `NaN`, and training would continue on garbage without any error. `beta<=0` rejects a non-positive temperature: here $\beta$ is the temperature, and $\beta = 0$ would make the loss constant at $\log 2$ regardless of the margin — no learning signal at all — while $\beta < 0$ would flip the loss, rewarding the policy for preferring the rejected response.

Anything failing these checks raises `ValueError("invalid parameters")` before a number is ever returned. The test in [test_lab.py](test_lab.py) checks one of these: `dpo_loss(-1, -2, -1, -2, 0)` must raise `ValueError`, because $\beta = 0$ is not a temperature.

`x=-beta*((chosen-rejected)-(ref_chosen-ref_rejected))` computes the negated, scaled margin. Here `chosen` is $\log \pi(y_w)$, the policy's log-probability of the chosen response; `rejected` is $\log \pi(y_l)$; `ref_chosen` is $\log \pi_{\text{ref}}(y_w)$; `ref_rejected` is $\log \pi_{\text{ref}}(y_l)$; and $\beta$ is the temperature. The inner difference `(chosen-rejected)` is the policy gap, `(ref_chosen-ref_rejected)` is the reference gap, and their difference is the margin $m$. The minus sign and the $\beta$ turn the margin into $x = -\beta m$, which is the argument the softplus needs: the loss is $\text{softplus}(-\beta m)$, so $x$ is exactly the input to the softplus.

`return max(x,0)+math.log1p(math.exp(-abs(x)))` is the numerically stable softplus. Here $x$ is the argument, $\text{softplus}(x) = \log(1 + e^x)$ is the function being computed, `math.log1p` computes $\log(1 + y)$ accurately for small $y$, and `math.exp` is the exponential. The identity is $\text{softplus}(x) = \max(x, 0) + \log(1 + e^{-|x|})$: for large positive $x$, the answer is approximately $x$, and the correction term $\log(1 + e^{-x})$ is tiny; for large negative $x$, the answer is approximately $0$, and the correction term $\log(1 + e^{x})$ is tiny.

Either way, the exponential is only ever evaluated on a non-positive argument, $- |x| \leq 0$, so $e^{-|x|}$ is at most $1$ and can never overflow. The naive form, $\log(1 + e^x)$, evaluates $e^x$ directly, and for $x = 1000$ that is $e^{1000}$, which overflows a double: Python raises `OverflowError`, and a training loop that hits it crashes mid-batch. Section 5 measures both forms on the extreme case from Section 3.

### Trying it with the worked examples

Run the cases from Section 3 through the function and check that the answers match your hand computation:

```python
import math
assert dpo_loss(-2, -4, -3, -5, 1) == math.log(2)
assert dpo_loss(-2, -3, -2.5, -3.5, .1) == math.log(2)
assert abs(dpo_loss(-1, -3, -2, -2, 1) - 0.1269) < 1e-4
assert abs(dpo_loss(-3, -2, -2, -2, 1) - 1.3133) < 1e-4
assert dpo_loss(-1, -1000, -2, -2, 1) < 1e-8
assert dpo_loss(-1001, -1, -2, -2, 1) == 1000
```

These assertions are the contract, written as checks. The first two compare against `math.log(2)` exactly, because the margin is zero and the loss is $\log 2$ by definition. The middle two use a tolerance, because $0.1269$ and $1.3133$ are rounded. The last two are the extremes: a huge positive margin gives a loss below $10^{-8}$, and a huge negative margin gives a loss of exactly $1000$. If your implementation in [exercise.py](exercise.py) passes them, it agrees with the hand computation. Run them with `python scripts/check.py 50-dpo-loss --exercise`.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A loss that only works when the inputs are clean is a demo. The interesting part of the design is the failure modes, because a training pipeline meets far more confusing inputs in production than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**A non-positive beta.** With $\beta = 0$, the scaled margin $\beta m$ is zero for every pair, the loss is $\log 2$ for every pair, and the gradient is zero everywhere: training does nothing, silently, for as long as you let it run. With $\beta < 0$, the loss is $-\log \sigma(\beta m)$ with a negative temperature, which rewards the policy for preferring the rejected response — the exact opposite of training.

The guard requires $\beta > 0$, where $\beta$ is the temperature, and rejects anything else. The test checks the boundary: `dpo_loss(-1, -2, -1, -2, 0)` must raise `ValueError`.

**Non-finite inputs.** A log-probability of `NaN` or infinity makes the margin `NaN`, the loss `NaN`, and the gradient `NaN`. The guard's `math.isfinite` check catches all five inputs before any arithmetic. Here the check matters because log-probabilities come from a model: a corrupted checkpoint, a mismatched tokenizer, or a sequence longer than the context window can all produce non-finite scores, and a training loop that does not check will spend hours optimizing `NaN` before anyone notices the loss curve is flat.

**The naive softplus overflows.** The loss is $\text{softplus}(-\beta m)$, and the naive implementation is `math.log(1 + math.exp(x))` with $x = -\beta m$. For the extreme case in Section 3, $x = 1000$: `math.exp(1000)` overflows a double and Python raises `OverflowError`. The stable form in the code, `max(x, 0) + math.log1p(math.exp(-abs(x)))`, evaluates the exponential only on $-1000$, giving $e^{-1000} \approx 0$, so the result is $1000 + \log(1 + 0) = 1000$ — exactly the value the test expects. Measure both forms yourself:

```python
import math
math.log(1 + math.exp(1000))   # OverflowError
max(1000, 0) + math.log1p(math.exp(-abs(1000)))  # 1000.0
```

The overflow is not a rare edge case. It happens exactly on the pairs the policy gets most wrong — the large negative margins — which are also the pairs the loss cares about most. A training run that crashes on its hardest examples is a training run that crashes at the worst possible moment. The stable form is not an optimization. It is the difference between a loss that works and a loss that does not.

**The reference is wrong.** Nothing in this chapter's code checks whether the reference log-probabilities match the policy's. If the reference was scored with a different tokenizer, a different prompt template, or a different sequence length, the reference gap is meaningless, and the margin subtracts one meaningless number from another. The symptom is a loss that starts far from $\log 2$ and never settles: the policy is being pushed towards a preference that was never in the data.

The fix is procedural, not mathematical: score the policy and the reference with the same code path, the same tokenization, and the same masking, and verify on a handful of pairs that the margin is zero when the policy equals the reference. Section 9 returns to what "the same code path" means for sequences.

> **Common mistake.** Dropping the reference correction and training on the raw policy gap, $\log \pi(y_w) - \log \pi(y_l)$. The loss still goes down, the chosen responses still get more likely — and the policy drifts without any anchor, because nothing in the objective remembers where it started. The reference gap is the anchor. Without it, DPO is not DPO; it is an unregularized preference loss, and the policy will happily increase the gap by making both responses less likely in absolute terms, as long as the chosen one falls more slowly. Always check that the reference term is in the formula before you trust a training run.

**The silent danger: a loss near zero does not mean the model is aligned.** The loss measures one thing: whether the policy prefers the chosen response over the rejected one, relative to the reference, on the pairs in the batch. It does not measure whether the chosen responses are true, safe, helpful, or even coherent.

If the preference data is noisy, biased, or gamed — if annotators preferred longer answers, or more confident-sounding answers, or answers that flatter the reader — then a loss of zero means the policy has perfectly learned the annotators' biases, not that it is aligned. A low loss is a statement about the training data.

Alignment is a statement about the world, and it needs held-out evaluation: preference accuracy on pairs the model never saw, behaviour on prompts with no preference data, and human judgement of the final outputs. Section 12's experiment is designed around exactly that gap.

<a name="chapter-section-6"></a>

## 6. The hard question: where does the loss come from?

So far we have used the loss. Now let us derive it, because the derivation is where the reference policy stops looking arbitrary — it is the reward model, rewritten.

Start with the standard setup for learning from preferences. There is a prompt $x$, two responses $y_w$ and $y_l$, and a human who preferred $y_w$. The Bradley–Terry model says the probability that $y_w$ beats $y_l$ depends on their rewards:

$$P(y_w \succ y_l | x) = \sigma(r(x, y_w) - r(x, y_l))$$

Here $P(y_w \succ y_l | x)$ is the probability that the chosen response $y_w$ is preferred to the rejected response $y_l$ given the prompt $x$, $r(x, y)$ is the reward of response $y$ to prompt $x$, and $\sigma$ is the sigmoid. If the chosen response has a much higher reward, the probability is near $1$.

If the rewards are equal, it is $0.5$. The model is a teaching assumption — real human preferences are noisier and less transitive than this — but it is the assumption the DPO paper makes, and it is stated here as one.

Next, the KL-regularized objective that RLHF optimizes. The policy should maximize expected reward while staying close to the reference:

$$\max_{\pi} \; \mathbb{E}_{x, y \sim \pi}[r(x, y)] - \beta D_{\text{KL}}(\pi(\cdot|x) \| \pi_{\text{ref}}(\cdot|x))$$

Here $\pi$ is the policy being trained, $r(x, y)$ is the reward, $\beta$ is the temperature, $D_{\text{KL}}$ is the KL divergence, and $\pi_{\text{ref}}$ is the frozen reference. The first term says "get more reward"; the second says "do not drift far from the reference", and $\beta$ sets the price of drifting. This objective has a closed-form optimal policy — a standard result, derived by setting the functional derivative to zero:

$$\pi^*(y|x) = \frac{1}{Z(x)} \, \pi_{\text{ref}}(y|x) \exp\left(\frac{r(x, y)}{\beta}\right)$$

Here $\pi^*(y|x)$ is the optimal policy, $\pi_{\text{ref}}(y|x)$ is the reference, $r(x, y)$ is the reward, $\beta$ is the temperature, and $Z(x) = \sum_y \pi_{\text{ref}}(y|x) \exp(r(x, y)/\beta)$ is the normalizing constant that makes the probabilities sum to $1$. Read it as a recipe: start from the reference, tilt each response's probability up or down by the exponential of its reward divided by $\beta$, and renormalize.

Now solve that recipe for the reward. Take logarithms and rearrange:

$$r(x, y) = \beta \log \frac{\pi^*(y|x)}{\pi_{\text{ref}}(y|x)} + \beta \log Z(x)$$

Here $r(x, y)$ is the reward, $\beta$ is the temperature, $\pi^*$ is the optimal policy, $\pi_{\text{ref}}$ is the reference, and $Z(x)$ is the normalizer. The reward is the log-ratio of the optimal policy to the reference, scaled by $\beta$, plus a term that depends only on the prompt. That last point is the key: $\beta \log Z(x)$ depends on $x$ but not on $y$, so when you take the difference of two rewards for the same prompt, it cancels:

$$r(x, y_w) - r(x, y_l) = \beta \left[ \log \frac{\pi^*(y_w|x)}{\pi_{\text{ref}}(y_w|x)} - \log \frac{\pi^*(y_l|x)}{\pi_{\text{ref}}(y_l|x)} \right] = \beta m$$

Here $m$ is the margin from Section 2, $y_w$ is the chosen response, $y_l$ is the rejected response, and $\beta$ is the temperature. The reward difference is $\beta$ times the margin. The unknown normalizer — the sum over all possible responses, which can never be computed — has vanished from the problem, because a comparison only needs differences.

Finally, substitute the reward difference into the Bradley–Terry model, and take the negative log-likelihood over the preference data. The probability that the human preferred $y_w$ is $\sigma(\beta m)$, so the loss for one pair is:

$$L = -\log \sigma(\beta m)$$

Here $L$ is the DPO loss for one pair, $\sigma$ is the sigmoid, $\beta$ is the temperature, and $m$ is the margin. That is the loss in the code, and the derivation shows what each piece is: the sigmoid comes from Bradley–Terry, the $\beta$ comes from the KL penalty, the margin comes from the optimal-policy formula, and the reference comes from the anchor. Nothing in the formula is arbitrary. Every symbol has a parent in the derivation.

The gradient is the last piece, and it explains the asymmetry in Section 3's table. Differentiate the loss with respect to the margin. Since $L = \text{softplus}(-\beta m)$ and $\frac{d}{dx}\text{softplus}(x) = \sigma(x)$, the chain rule gives:

$$\frac{dL}{dm} = -\beta \, \sigma(-\beta m)$$

Here $\frac{dL}{dm}$ is the gradient of the loss with respect to the margin, $\beta$ is the temperature, $m$ is the margin, and $\sigma$ is the sigmoid. The gradient is always negative or zero: increasing the margin always decreases the loss, which is the point. But its size depends on where the margin is.

At $m = 0$ with $\beta = 1$, the gradient is $-\sigma(0) = -0.5$: a middling push. At $m = 2$, it is $-\sigma(-2) \approx -0.1192$: a weak push, because the pair is already mostly won. At $m = -2$, it is $-\sigma(2) \approx -0.8808$: a strong push, because the pair is badly lost.

Verify the formula against the code with a central finite difference, $(L(m + h) - L(m - h)) / (2h)$ with $h = 10^{-6}$:

| $m$ | Finite difference | Analytic $-\beta\sigma(-\beta m)$ |
|---|---|---|
| $0$ | $-0.5$ | $-0.5$ |
| $2$ | $-0.119203$ | $-0.119203$ |
| $-2$ | $-0.880797$ | $-0.880797$ |
| $5$ | $-0.006693$ | $-0.006693$ |
| $-5$ | $-0.993307$ | $-0.993307$ |

The two columns agree to six decimal places at every probe, because the finite difference is a numerical measurement of the same derivative. The pattern is the design: the loss spends its gradient where the policy is wrong and saves it where the policy is already right.

> **Key idea.** The reference is not a trick to make the numbers work. It is the reward model, solved for and substituted back. DPO trains the policy directly because the optimal policy and the reward are the same object seen from two sides — and the margin is the place where the uncomputable normalizer cancels out.

![Three dominoes: a pair of answers, a crossed-out Z, and a downhill loss slope](../../docs/diagrams/textbook/50-dpo-dominoes.svg)

**Figure 50.3.** A pair of answers, a Z that cancels, and a downhill loss: steep where the margin is negative, flat where it is positive.

<a name="chapter-section-7"></a>

## 7. From code to numbers

The knob is $\beta$, so let us turn it and watch the numbers move. Fix the margin $m$ and sweep $\beta$ across its useful range, then fix $\beta$ and sweep $m$. Every value below is the actual output of the code, not a sketch.

| $m$ | Loss, $\beta = 0.1$ | Loss, $\beta = 1$ |
|---|---|---|
| $-2$ | $0.7981$ | $2.1269$ |
| $-1$ | $0.7444$ | $1.3133$ |
| $0$ | $0.6931$ | $0.6931$ |
| $1$ | $0.6444$ | $0.3133$ |
| $2$ | $0.5981$ | $0.1269$ |
| $5$ | $0.4741$ | $0.0067$ |

Check the $\beta = 0.1$, $m = 1$ cell by hand: the loss is $-\log \sigma(0.1 \times 1) = -\log \sigma(0.1)$. The sigmoid of $0.1$ is $\sigma(0.1) = \frac{1}{1 + e^{-0.1}} \approx 0.52498$, so the loss is $-\log 0.52498 \approx 0.6444$. Check the $\beta = 1$, $m = 2$ cell: $-\log \sigma(2) \approx -\log 0.8808 \approx 0.1269$, matching Section 3. The code returns exactly these values:

```python
dpo_loss(-2, -3, -2, -2, .1)  # 0.6443966600735709  (m = 1, beta = 0.1)
dpo_loss(-1, -3, -2, -2, 1)   # 0.1269280110429725  (m = 2, beta = 1)
dpo_loss(0, -5, -2, -2, .5)   # 0.07888973429254963 (m = 5, beta = 0.5)
dpo_loss(-5, 0, -2, -2, .5)   # 2.5788897342925496  (m = -5, beta = 0.5)
```

Read the table and notice three things.

First, **the loss at $m = 0$ does not depend on $\beta$**. Every column reads $0.6931$ at $m = 0$, because $\beta \times 0 = 0$ for any $\beta$, and $-\log \sigma(0) = \log 2$. The no-information value is universal: a pair the policy is indifferent about costs $\log 2$, whatever the temperature. That is the check to run first whenever a sweep looks wrong: if the loss at zero margin moves when you change $\beta$, something else is broken.

Second, **$\beta$ stretches the loss curve**. At $\beta = 0.1$, the loss barely moves across the whole table: from $0.7981$ at $m = -2$ to $0.4741$ at $m = 5$, a range of about $0.32$. At $\beta = 1$, the same margins span from $2.1269$ to $0.0067$, a range of about $2.12$.

A small $\beta$ means the loss is gentle: a margin of $5$ is barely better than a margin of $0$, and the gradient is small everywhere. A large $\beta$ means the loss is sharp: the same margins produce large losses for mistakes and near-zero losses for wins. That is the temperature in action: $\beta$ sets how much a unit of margin is worth, and the choice of $\beta$ is the choice of how hard to push on each pair.

Third, **the two $\beta$ columns cross only at $m = 0$**. For every positive margin, the larger $\beta$ gives the smaller loss; for every negative margin, the larger $\beta$ gives the larger loss. The temperature amplifies whatever the margin already says. A positive margin is good news, and a larger $\beta$ believes it more.

A negative margin is bad news, and a larger $\beta$ punishes it more. There is no $\beta$ that makes a bad margin look good — the sign of the margin decides the direction, and $\beta$ only decides the strength.

One more number, for the gradient table in Section 6. At $m = 5$ with $\beta = 1$, the gradient is $-0.006693$: the pair is already won, and the loss barely pushes. At $m = -5$, it is $-0.993307$: the pair is badly lost, and the loss pushes at nearly full strength, $-\beta$.

The gradient saturates at $-\beta$ for large negative margins and at $0$ for large positive ones. That saturation is why DPO training is stable on pairs it already gets right and aggressive on pairs it gets wrong — and it is also why a batch full of already-won pairs teaches almost nothing: the gradients are all near zero, and the update is noise.

<a name="chapter-section-8"></a>

## 8. The mathematics of the margin and the temperature

Everything so far has been about one pair. Now step back and prove the two identities the chapter keeps using, because they are the reason the code looks the way it does — and they also show where the guarantees stop.

First, the loss identity: $-\log \sigma(x) = \text{softplus}(-x)$. Here $\sigma$ is the sigmoid, $x$ is any real number, and softplus is $\log(1 + e^x)$. Start from the sigmoid: $\sigma(x) = \frac{1}{1 + e^{-x}}$. Take the negative logarithm: $-\log \sigma(x) = -\log \frac{1}{1 + e^{-x}} = \log(1 + e^{-x})$. And $\log(1 + e^{-x})$ is exactly $\text{softplus}(-x)$.

One line, and it says the logistic loss and the softplus are the same function with a flipped sign. The code computes the softplus form because it is the stable one; the $-\log \sigma$ form is the interpretable one, because $\sigma(\beta m)$ is the Bradley–Terry probability that the human preferred the chosen response.

When the loss is $0.6931$, the model assigns probability $0.5$ to the human's choice — a coin flip. When the loss is $0.1269$, it assigns $0.8808$. The loss is a negative log-probability, and every value in Section 7's table can be read as a probability: $e^{-L}$ is the model's confidence in the human's preference.

Second, the stable softplus identity: $\text{softplus}(x) = \max(x, 0) + \log(1 + e^{-|x|})$. Here $x$ is any real number. Check both cases. If $x \geq 0$, then $|x| = x$ and $\max(x, 0) = x$, so the right side is $x + \log(1 + e^{-x}) = \log(e^x) + \log(1 + e^{-x}) = \log(e^x (1 + e^{-x})) = \log(e^x + 1)$, which is $\text{softplus}(x)$.

If $x < 0$, then $|x| = -x$ and $\max(x, 0) = 0$, so the right side is $\log(1 + e^{x})$, which is $\text{softplus}(x)$ directly. Either way the exponential is evaluated on $-|x| \leq 0$, so it can never overflow. That is the whole proof, and it is the reason the code's last line is written the way it is.

Now the temperature, because $\beta$ is doing two jobs and they are easy to confuse. In the derivation, $\beta$ is the KL penalty coefficient: a larger $\beta$ means drifting from the reference costs more, so the optimal policy stays closer to it. In the loss, $\beta$ is the scale of the margin: a larger $\beta$ means the same margin produces a sharper loss and a larger gradient.

These are the same number because the derivation ties them together: the reward is $\beta$ times the log-ratio, so the margin is scaled by $\beta$ before it enters the sigmoid. But they feel like different knobs, and in practice people sometimes want them to be different — a strong anchor with a gentle loss, or the reverse.

The standard DPO loss does not allow that: one $\beta$ does both jobs. Variants that separate them exist in the literature, and they are worth knowing about, but they are not this chapter's loss. A teaching note on the common values: $\beta = 0.1$ is the default in most open-source implementations.

Larger values make training sharper and more anchored; smaller values make it gentler and freer. There is no universally correct $\beta$, and the right value depends on how far the policy needs to move from the reference to satisfy the preferences.

What the mathematics does not guarantee is equally important. The derivation assumed the Bradley–Terry model, which assumes preferences are transitive and noiseless enough to be modelled by a single reward difference. Real human preferences violate both: the same annotator can prefer A to B, B to C, and C to A, and two annotators can disagree about the same pair.

The derivation also assumed the optimal policy form, which assumes the KL-regularized objective is the right objective — a modelling choice, not a theorem. And nothing in the derivation says the learned policy is good: it says the policy is the best fit to the preference data under these assumptions, which is a statement about the data, not about the world.

Section 5 already said a loss near zero does not mean the model is aligned. The mathematics says the same thing, one level deeper: the loss is exact for the model it assumes, and the model is an assumption.

![A thermometer labelled beta with arrows to an anchored policy balloon and to a steep loss slide](../../docs/diagrams/textbook/50-dpo-beta.svg)

**Figure 50.4.** Beta is one knob with two jobs: it tightens the anchor chain holding the policy to the reference post, and it steepens the loss slope.

<a name="chapter-section-9"></a>

## 9. The cost of the reference and the length trap

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the reference costs, and what the sequence sum does to length.

First, the reference. The loss needs four log-probabilities: two from the policy being trained, two from the frozen reference. That means every training step runs two forward passes instead of one — one through the policy, one through the reference — and holds two models in memory, or one model and a cached set of reference log-probabilities.

The cost is roughly double the forward compute of plain supervised fine-tuning, and the memory cost is a second copy of the weights. In practice, the reference log-probabilities are often precomputed once and stored alongside the data, which trades the second forward pass for storage: four numbers per pair, or one number per response if the gap is precomputed.

Either way, the reference is not free, and it is the price of the anchor. A reference-free variant would halve the cost — and Section 10 says what it gives up.

Second, the length trap. A sequence log-probability is a sum over tokens: $\log \pi(y|x) = \sum_{i=1}^{n} \log \pi(y_i | x, y_{<i})$, where $n$ is the number of tokens in the response, $y_i$ is the $i$-th token, and $y_{<i}$ are the tokens before it. Here the sum runs over tokens, so a longer response accumulates more terms, and each term is negative — a log-probability is always zero or below.

That means the margin, which is a difference of sequence sums, scales with length: a per-token improvement of $0.1$ nats is worth $1.0$ nats on a $10$-token response and $0.1$ nats on a $1$-token response. Work it out on numbers. Suppose the policy improves the chosen response by $0.1$ nats per token and leaves the rejected response unchanged, with the reference fixed.

On a $10$-token chosen response, the margin grows by $10 \times 0.1 = 1.0$, and with $\beta = 1$ the loss falls from $0.6931$ to $-\log \sigma(1) \approx 0.3133$. On a $1$-token chosen response, the margin grows by $0.1$, and the loss falls from $0.6931$ to $-\log \sigma(0.1) \approx 0.6444$.

The same per-token improvement buys more than four times as much loss reduction on the long response. The loss does not know about length; it only sees the sum.

The consequence is a known reported issue, stated here as a finding from the literature rather than a measurement in this chapter: DPO training tends to increase response length, because longer responses can accumulate larger margins for the same per-token improvement, and the loss rewards the accumulation. Whether that is a problem depends on the task: longer is not always worse, and a preference dataset in which humans genuinely preferred longer answers will teach lengthening for the right reason.

But when the preference data has a length confound — when the chosen answers happen to be longer for unrelated reasons — the loss will learn the confound. The standard mitigations are length-balanced datasets, where chosen and rejected responses have similar lengths, and length-normalized margins, where the sequence sum is divided by the token count.

Both change the objective, and neither is this chapter's loss: the teaching code uses the plain sequence sum, as the original paper did, and the length question is left as an open problem for the experiment in Section 12.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a mechanism that looks like a pure computation — the margin, the sequence sum — turns out to depend on a modelling choice, and the choice has a cost that the computation cannot see. That is what preference optimization is: the arithmetic is exact, and the uncertainty lives entirely in the data and the assumptions.

<a name="chapter-section-10"></a>

## 10. DPO, RLHF, and supervised fine-tuning

Three ways to use preferences sit on the same spectrum, and choosing between them is easier once you have seen the DPO loss working. They differ in one thing: how many stages stand between the preference data and the policy.

**Supervised fine-tuning on the chosen responses** is the simplest: train the policy to imitate the chosen response, and ignore the rejected one. Its loss is the negative log-probability of the chosen response, $-\log \pi(y_w|x)$, where $y_w$ is the chosen response and $\pi$ is the policy. Its strength is simplicity: one stage, one loss, no reference, no temperature.

Its weakness is that it learns nothing from the rejection: the policy never sees what not to do, and it can happily increase the probability of the chosen response while increasing the rejected one almost as much. Use it as a starting point — DPO itself starts from a supervised fine-tuned reference — not as the preference method.

**RLHF with PPO** is the full pipeline: train a reward model on the preferences, then train the policy against that reward model with PPO, with a KL penalty anchoring it to the reference. Its strength is flexibility: the reward model can be used for rejection sampling, for best-of- $n$ selection, and for online data collection, none of which DPO can do, because DPO never builds a reward model.

Its weakness is cost and fragility: three stages, each with its own failure modes, and the reward model can be gamed by the policy in ways the preference data never anticipated. Use it when you need online learning or a reusable reward model. Do not use it when a single offline loss will do.

**DPO** is the middle: one loss, $-\log \sigma(\beta m)$, where $m$ is the margin and $\beta$ is the temperature, trained directly on frozen preference pairs. Its strength is the derivation in Section 6: under the Bradley–Terry model and the KL-regularized objective, it optimizes the same thing RLHF optimizes, without the reward model and without the RL loop.

Its weakness is exactly what the derivation assumes: it is offline, so it cannot collect new data where the policy is uncertain; it has no reward model, so it cannot score responses at inference time; and its notion of "better" is whatever the preference data says, with no way to correct for annotator bias except through the data itself.

There is also a family of **reference-free variants** — methods that drop the $\pi_{\text{ref}}$ term and train on the raw policy gap, sometimes with a length normalization added. They halve the compute cost, because the reference forward pass disappears, but they give up the anchor: nothing in the objective remembers where the policy started, and the policy can drift. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with DPO when the preference data is frozen and the reference is good — it is the cheapest method that uses both sides of every pair. Move to RLHF when you need online data collection or a reusable reward model. Use supervised fine-tuning to build the reference, not as a substitute for the preference step. And never drop the reference term to save compute unless you have measured what the drift costs.

The common failure is the reverse: building the full RLHF pipeline for a task with a small, frozen preference dataset, and concluding that "preference training doesn't work" when the reward model was the problem. If the data is frozen, the direct loss is the right tool. If the data is streaming, the pipeline earns its complexity.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real training runs.

> **Misunderstanding 1 — "A loss near zero means the model is aligned."** No. The loss measures whether the policy prefers the chosen response over the rejected one, relative to the reference, on the pairs in the batch. It says nothing about whether the chosen responses are true, safe, or helpful. A loss of zero on biased preference data means the policy has perfectly learned the bias. Alignment needs held-out evaluation, not a training curve.

> **Misunderstanding 2 — "DPO does not need a reference policy."** No. The reference is the anchor, and the margin is defined relative to it. Without the reference term, the loss trains the raw policy gap, and the policy can increase the gap by making both responses less likely — the chosen one just more slowly. Reference-free variants exist, but they are a different method with a different objective, not DPO with a term deleted.

> **Misunderstanding 3 — "A larger beta means stronger preference learning."** No. A larger $\beta$ means a sharper loss and a stronger anchor to the reference — two effects, one knob. It pushes harder on each pair, and it also penalizes drifting from the reference more. If the preferences require moving far from the reference, a large $\beta$ can make training worse, not better. Section 7's table shows the sharpening; Section 8's derivation shows the anchoring.

> **Misunderstanding 4 — "The margin uses raw probabilities."** No. The margin uses log-probabilities, and the difference matters: a log-probability difference is a ratio of probabilities, and it is the quantity the optimal-policy formula produces. Using raw probabilities would weight the comparison by the absolute likelihoods, and a pair of unlikely responses would count for almost nothing. Always check that the inputs to the loss are log-probabilities, not probabilities.

> **Misunderstanding 5 — "DPO guarantees the model is truthful."** No. DPO guarantees nothing about truth. It fits the preference data under the Bradley–Terry assumption, and if the annotators preferred confident-sounding falsehoods, the policy will learn to produce confident-sounding falsehoods. Truthfulness needs data that rewards truth, and evaluation that measures it. The loss cannot supply what the data does not contain.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing the loss by hand before trusting code.

### Q1 · Beginner: compute the margin and the loss

**Question.** The policy assigns log-probabilities $-2$ to the chosen response and $-3$ to the rejected one; the reference assigns $-2.5$ and $-3.5$; $\beta = 0.1$. What is the margin, and what is the loss? Here $\beta = 0.1$ is the temperature and the margin is $m$.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The policy gap is $(-2) - (-3) = 1$. The reference gap is $(-2.5) - (-3.5) = 1$. The margin is $m = 1 - 1 = 0$. The loss is $-\log \sigma(\beta m) = -\log \sigma(0) = -\log 0.5 = \log 2 \approx 0.6931$. Raising both policy log-probabilities equally does not change this pairwise margin.

**Answer.** Margin $0$, loss $\log 2 \approx 0.6931$.

**What this teaches.** The loss only sees the margin, never the absolute log-probabilities. Two different starting points with the same margin give the same loss, and a margin of zero always costs $\log 2$, whatever $\beta$ is.

</details>

### Q2 · Calculation: the gradient at three margins

**Question.** With $\beta = 1$, compute the gradient $\frac{dL}{dm} = -\beta \sigma(-\beta m)$ at $m = 0$, $m = 2$, and $m = -2$, and explain what each value means. Here $L$ is the loss, $m$ is the margin, $\beta = 1$ is the temperature, and $\sigma$ is the sigmoid.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** At $m = 0$: $\frac{dL}{dm} = -\sigma(0) = -0.5$. At $m = 2$: $\frac{dL}{dm} = -\sigma(-2) \approx -0.1192$, because $\sigma(-2) = \frac{1}{1 + e^{2}} \approx 0.1192$. At $m = -2$: $\frac{dL}{dm} = -\sigma(2) \approx -0.8808$, because $\sigma(2) \approx 0.8808$. Verify with finite differences, $(L(m + h) - L(m - h)) / (2h)$ with $h = 10^{-6}$: the measured slopes are $-0.5$, $-0.119203$, and $-0.880797$, matching the analytic values to six decimal places.

**Answer.** $-0.5$, $-0.1192$, $-0.8808$.

**What this teaches.** The gradient is always negative — increasing the margin always decreases the loss — but its size depends on where the margin is. A pair the policy already wins ($m = 2$) gets a weak push; a pair it badly loses ($m = -2$) gets a strong push, near the maximum of $-\beta$. The loss spends its gradient where the policy is wrong.

</details>

### Q3 · Coding: implement and test the loss

**Question.** Implement `dpo_loss(chosen, rejected, ref_chosen, ref_rejected, beta)` and add tests for the zero-margin case, the two extremes, and one invalid input.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): validate the inputs, compute $x = -\beta m$ where $m$ is the margin, return the stable softplus $\max(x, 0) + \log(1 + e^{-|x|})$. The tests in [test_lab.py](test_lab.py) check the zero-margin case `dpo_loss(-2, -4, -3, -5, 1) == math.log(2)`, the two extremes `dpo_loss(-1, -1000, -2, -2, 1) < 1e-8` and `dpo_loss(-1001, -1, -2, -2, 1) == 1000`, and one invalid input: `dpo_loss(-1, -2, -1, -2, 0)` must raise `ValueError`, because $\beta = 0$ is not a temperature. Add a second invalid-input test of your own:

```python
def test_nonfinite_input(self):
    import math
    with self.assertRaises(ValueError):
        dpo_loss(math.nan, -2, -1, -2, 1)
```

**What this teaches.** The guard clause is part of the contract, not decoration. A test that only checks correct values cannot catch an implementation that silently accepts $\beta = 0$ and returns $\log 2$ for every pair, or a `NaN` log-probability that poisons the whole batch. Negative tests — tests that something *must* fail — are how you prove the guard works.

</details>

### Q4 · Intermediate: stable versus naive softplus

**Question.** Compute $\text{softplus}(1000)$ two ways: the naive form $\log(1 + e^{1000})$ and the stable form $\max(1000, 0) + \log(1 + e^{-1000})$. Explain the difference. Here softplus is $\log(1 + e^x)$.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The naive form evaluates $e^{1000}$ first. A double cannot represent $e^{1000} \approx 10^{434}$, so Python raises `OverflowError` before the logarithm is ever computed. The stable form evaluates $e^{-1000}$ instead, which is $0$ to within floating-point precision, so the result is $1000 + \log(1 + 0) = 1000$. The two forms are algebraically identical — Section 8 proved the identity — but only one of them runs. Verify with code:

```python
import math
math.log(1 + math.exp(1000))   # OverflowError
max(1000, 0) + math.log1p(math.exp(-abs(1000)))  # 1000.0
```

**Answer.** Naive: `OverflowError`. Stable: $1000.0$.

**What this teaches.** The overflow happens exactly on the pairs the policy gets most wrong — the large negative margins — which are also the pairs the loss cares about most. Numerical stability is not an optimization; it is the difference between a loss that works and a loss that crashes at the worst possible moment.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that DPO training actually helped, rather than merely lowering the loss?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a preference dataset and split it into a training set and a held-out set the model never sees during training. Train with the reference implementation at two temperatures, $\beta = 0.1$ and $\beta = 0.5$, with the same seed, the same number of updates, and the same batch.

After training, record four things on the held-out set: the preference accuracy — the fraction of held-out pairs where the trained policy's margin is positive; the mean KL divergence to the reference, estimated from the log-probability differences; the mean response length, to check for the length effect in Section 9; and the training loss itself.

Then compare the two temperatures and the starting reference on all four numbers. A run whose loss falls while its held-out preference accuracy does not rise has memorized the training pairs, not learned the preference. A run whose held-out accuracy rises while its mean length explodes has learned the length confound, not the preference.

Report all four numbers together — the loss alone is not evidence about alignment, and Section 5 already said why.

**Limits.** A frozen preference dataset establishes mechanism behaviour, not production performance. It has fixed pairs, a fixed reference, and no online data collection, so it cannot say what happens when the policy's outputs drift away from the data distribution. A real deployment has shifting prompts, annotator disagreement, and preferences that change as the model changes. State these limits in the report, alongside the results, and do not present a falling loss as evidence that the model is aligned.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A preference is a comparison, and DPO turns it into a margin: $m = (\log \pi(y_w) - \log \pi(y_l)) - (\log \pi_{\text{ref}}(y_w) - \log \pi_{\text{ref}}(y_l))$, where $y_w$ is the chosen response, $y_l$ is the rejected response, $\pi$ is the policy, and $\pi_{\text{ref}}$ is the frozen reference. The loss is $L = -\log \sigma(\beta m) = \text{softplus}(-\beta m)$, where $\beta$ is the temperature and $\sigma$ is the sigmoid, and the margin is the place where the uncomputable normalizer cancels out — the reference is the reward model, solved for and substituted back.

The gradient is $\frac{dL}{dm} = -\beta \sigma(-\beta m)$, so the loss pushes hardest where the policy is most wrong and barely pushes where it is already right. The stable softplus, $\max(x, 0) + \log(1 + e^{-|x|})$, is what makes the loss computable on the extreme margins, where the naive form overflows.

A loss near zero means the policy has learned the preference data, not that it is aligned — alignment needs held-out evaluation, and the length confound in the sequence sum is the first thing to check. And DPO is one component of alignment, not the whole of it — data collection, the reference, and evaluation sit around it.

**Self-check.** Can you compute the margin and the loss for $(-2, -3, -2.5, -3.5, 0.1)$ without looking at the table? Can you derive $L = -\log \sigma(\beta m)$ from the Bradley–Terry model and the optimal-policy formula, including where the normalizer cancels? Can you explain why the naive softplus overflows at $x = 1000$ while the stable form returns $1000.0$, and why a loss of zero does not mean the model is aligned?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 50-dpo-loss --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into a layered experiment verifying the analytic gradient by finite differences and sweeping $\beta$ on length-balanced pairs. Lesson 51 replaces the learned value baseline with a group of sampled answers — and the margin idea from this chapter is the bridge to it.
