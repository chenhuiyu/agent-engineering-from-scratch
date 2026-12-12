# Q-learning: learn values from experience, not from a map

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 47 and 70, especially discounted returns (Lesson 47) and value iteration (Lesson 70)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have computed one Q-learning update by hand and in code, and you will know exactly why the target uses the best next action rather than the action actually taken.

Second pass: Sections 5–9, which explain the failure modes, the off-policy idea, the overestimation bias, and the cost of learning one transition at a time. The mathematics in Sections 6 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the formulas will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs learning](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the update](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why the maximum, and why it is off-policy](#chapter-section-6)
- [7. From code to the overestimation bias](#chapter-section-7)
- [8. The mathematics of the stochastic update](#chapter-section-8)
- [9. The cost of learning one transition at a time](#chapter-section-9)
- [10. Q-learning, SARSA, and value iteration](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs learning

The last move pays 2, but the stored next-state row still has old Q values. Should the update target use them?

![Three-panel example: Nonterminal transition — Target: r + γ max Q — Another action is still possible / Terminal transition — Target is 2 — No future reward after termination / Update the current value — Q=0, rate ½ → Q=1 — Ignore stale terminal Q values](../../docs/diagrams/textbook/71-mobile-example.svg)
**Figure 71.1.** Ignore stale terminal Q values.

Imagine the same delivery robot from Lesson 70, but this time the warehouse map is gone. Nobody gave the robot the transition probabilities. It does not know that going left succeeds nine times out of ten and slips the tenth time. It only knows what it has tried: it went left, it earned a reward, it ended up somewhere. How can it learn the value of going left from that?

It cannot run value iteration, because value iteration needs the whole model: every probability, every reward, every next state. What it can do is smaller and more practical. Every time it takes an action, it sees one reward and one next state. It can use that single sample to nudge its estimate of the action's value a little bit in the right direction. Do that thousands of times, and the nudges add up to the truth — if the step size is right and the robot tries everything often enough.

That nudge is the Q-learning update, and it is the whole subject of this chapter. One sample, one target, one small step. The rest of the chapter is the engineering that makes that step safe: how the target is built, why it uses the best next action instead of the one actually taken, what happens at the end of an episode, and why the maximum in the target systematically overestimates.

> **Key idea.** Q-learning learns from one transition at a time: it compares its old estimate with a target built from the observed reward plus its best guess about the future, and it moves a fraction of the way toward the target. If you remember one sentence from this chapter, remember that one.

The contrast with Lesson 70 is the point. Value iteration plans with a model; Q-learning learns without one. The two algorithms estimate the same numbers — the optimal action values — but they get their information from opposite places: one from a map, the other from experience. Everything in this chapter follows from that single difference.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the update rule will look like a typo.

### action value

The action value $Q(s, a)$ is the expected discounted sum of future rewards if the agent takes action $a$ in state $s$ and then acts optimally. Here $Q$ is the action-value function, $s$ is the state, and $a$ is the action. Q-learning stores one number per state-action pair, and updates one number per observed transition.

### TD target

The TD target is the one-sample estimate of what the action value should be: $y = r + \gamma \max_{a'} Q(s', a')$ for a non-terminal transition, and $y = r$ for a terminal one. Here $y$ is the target, $r$ is the observed reward, $\gamma$ is the discount factor, $s'$ is the observed next state, and $a'$ ranges over the actions in $s'$. The target is built from one sample plus old estimates, so it is noisy — and the update treats it as a suggestion, not as the truth.

### TD error

The TD error is the difference between the target and the old estimate: $\delta = y - Q(s, a)$, where $\delta$ (delta) is the TD error, $y$ is the TD target, and $Q(s, a)$ is the old estimate. A positive error means the action turned out better than expected, so the estimate should rise. A negative error means it turned out worse, so the estimate should fall.

### learning rate

The learning rate $\alpha$ (alpha) is a number in $(0, 1]$ that says how far the estimate moves toward the target: the update is $Q(s, a) \leftarrow Q(s, a) + \alpha \delta$. Here $\alpha$ is the learning rate and $\delta$ is the TD error. With $\alpha = 1$ the estimate jumps all the way to the target; with $\alpha = 0.1$ it moves a tenth of the way. The learning rate is the algorithm's trust in a single sample.

### off-policy

Q-learning is off-policy: the target uses the best next action, $\max_{a'} Q(s', a')$, even if the behavior policy actually took a different, exploratory action in $s'$. Here $a'$ ranges over the actions in $s'$, and "behavior policy" is the policy that generated the data. The learned values describe the optimal policy, not the policy that collected the data. That separation is the whole idea of Section 6.

Notice what is missing from these definitions. There is no transition model, no sweep over states, no expectation over all outcomes. That is deliberate. Q-learning replaces the model's expectation with one sample and the sweep with one update. Lesson 70 computed the expectation exactly; this chapter estimates it from experience, one transition at a time.

One more distinction, because it prevents a common confusion later: the **target** is not the truth. It is built from the same estimates it is trying to improve, so it inherits their errors — a problem called bootstrapping. Q-learning chases a moving target, and the learning rate is what keeps the chase stable. Section 8 makes this precise.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us compute one Q-learning update by hand, twice: once for an ordinary transition and once for a terminal transition. The numbers come from the lab tests, so you can check every step against the code.

![Robot taking one Q-learning step](../../docs/diagrams/textbook/71-one-step.svg)
**Figure 71.2.** One step from s to s′ with reward r = 1: the best next action is worth 4, so Q nudges from 2 toward the target y = 3, landing at 2.1.

**Case 1 — an ordinary transition.** The old estimate is $Q = 2$, the observed reward is $r = 1$, the next state's action values are $[4, 3]$, the discount is $\gamma = 0.5$, and the learning rate is $\alpha = 0.1$. Here $Q$ is the old estimate, $r$ is the reward, $\gamma$ is the discount factor, and $\alpha$ is the learning rate.

First the target: the best next value is $\max(4, 3) = 4$, so $y = 1 + 0.5 \times 4 = 3$. Here $y$ is the TD target. Then the TD error: $\delta = 3 - 2 = 1$. Then the update: $Q \leftarrow 2 + 0.1 \times 1 = 2.1$.

The code returns exactly $2.1$. The estimate moved a tenth of the way from $2$ toward the target $3$ — a small, cautious step, because one sample is weak evidence.

**Case 2 — a terminal transition.** The same old estimate $Q = 2$, the same reward $r = 1$, the same $\alpha = 0.1$, but now the episode ends: $done$ is true and there are no next values. The target is just the reward: $y = 1$, because there is no future to add.

The TD error is $\delta = 1 - 2 = -1$, and the update is $Q \leftarrow 2 + 0.1 \times (-1) = 1.9$. The code returns exactly $1.9$. Notice the sign flip: the same reward that raised the estimate in Case 1 lowers it here, because in Case 1 the future was worth $2$ and here there is no future at all.

| Case | Old $Q$ | Reward $r$ | Next values | $\gamma$ | $\alpha$ | Target $y$ | TD error $\delta$ | New $Q$ |
|---|---|---|---|---|---|---|---|---|
| 1. Ordinary | 2 | 1 | [4, 3] | 0.5 | 0.1 | 3 | 1 | 2.1 |
| 2. Terminal | 2 | 1 | [] | 0.5 | 0.1 | 1 | -1 | 1.9 |
| 3. Deep-dive setting | 2 | 1 | [4] | 0.9 | 0.5 | 4.6 | 2.6 | 3.3 |
| 4. Terminal, deep-dive | 2 | 1 | [] | 0.9 | 0.5 | 1 | -1 | 1.5 |

Cases 3 and 4 use the deep dive's numbers: with $\gamma = 0.9$ and $\alpha = 0.5$, the same old estimate and reward give a target of $y = 1 + 0.9 \times 4 = 4.6$, an error of $\delta = 2.6$, and a new value of $Q = 2 + 0.5 \times 2.6 = 3.3$.

The terminal version gives $y = 1$ and $Q = 1.5$. The larger learning rate moves halfway to the target instead of a tenth of the way — faster, and noisier, because the target itself is built from estimates that may be wrong.

**What the learning rate does.** Fix the target at $y = 4.6$ and the old estimate at $Q = 2$, so the error is $\delta = 2.6$. With $\alpha = 0.1$ the new value is $2.26$; with $\alpha = 0.5$ it is $3.3$; with $\alpha = 1.0$ it is $4.6$, the target itself.

All three were verified against the code. The learning rate interpolates between ignoring the sample and believing it completely. Neither extreme is right in general: $\alpha = 1$ trusts one noisy sample entirely, and $\alpha = 0.1$ needs many visits to the same pair before the estimate catches up.

**What the discount does.** Fix the old estimate at $Q = 0$, the reward at $r = 1$, the best next value at $4$, and $\alpha = 0.5$. With $\gamma = 0$ the target is $1$ and the new value is $0.5$ — the future is ignored entirely. With $\gamma = 0.5$ the target is $3$ and the new value is $1.5$.

With $\gamma = 0.9$ the target is $4.6$ and the new value is $2.3$. With $\gamma = 1.0$ the target is $5$ and the new value is $2.5$. All four were verified against the code. The discount factor is the same knob as in Lesson 70: it sets how much the future matters.

But note that this chapter's code allows $\gamma = 1$, while Lesson 70's code forbids it — Section 5 explains why that difference is safe here and dangerous there.

**The same transition, five times.** Take Case 1's transition again — old $Q = 2$, reward $1$, next values $[4]$, $\gamma = 0.5$, $\alpha = 0.1$ — and apply it five times in a row, feeding each new value back in as the old estimate. The target stays $3$ throughout, because the next values are fixed at $[4]$.

The values are $2.1$, $2.19$, $2.271$, $2.3439$, $2.4095$. Each step closes a tenth of the remaining gap to $3$: the gap after $n$ updates is $1 \times 0.9^n$. After five updates the gap is still $0.5905$. Learning one transition at a time is slow by design — the algorithm trades speed for the ability to learn without a model.

Three things in these cases deserve attention.

First, **the target uses the maximum, not the action taken**. In Case 1 the next values are $[4, 3]$, and the target uses $4$, the best. If the behavior policy had actually taken the action worth $3$ in the next state — the SARSA target, from Section 6 — the target would be $1 + 0.5 \times 3 = 2.5$ and the new value $2.05$, not $2.1$.

Q-learning evaluates the action as if the agent will act optimally from now on, whatever it actually did. That "as if" is the off-policy idea.

Second, **the terminal case is a different formula, not a special value**. The code does not pass a next value of zero and let the arithmetic work out; it branches on `done` and uses $y = r$. The distinction matters when a time limit cuts an episode short: a truncation is not a termination, and bootstrapping across it is a modeling choice, not a law of nature. Section 5 returns to this.

Third, **one update barely moves the estimate**. With $\alpha = 0.1$, five repeats of the same transition moved the value from $2$ to $2.4095$, still $0.5905$ away from the target $3$. Q-learning needs many visits to each state-action pair, which is why exploration — trying actions you do not yet believe in — is not optional. Lesson 74 is entirely about how to choose what to try next.

<a name="chapter-section-4"></a>

## 4. Building the update

Here is the complete teaching implementation. It is short, and you should read every line of it, because there is nothing else hiding behind it — no model, no sweep, no hidden state.

```python
def q_update(old,reward,next_values,done,alpha,gamma):
    import math
    if not 0<alpha<=1 or not 0<=gamma<=1 or not all(math.isfinite(x) for x in (old,reward)):
        raise ValueError("invalid settings")
    if not done and (not next_values or not all(math.isfinite(x) for x in next_values)):
        raise ValueError("missing next values")
    target=reward if done else reward+gamma*max(next_values)
    return old+alpha*(target-old)
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The first guard clause checks the settings: the learning rate must satisfy $0 < \alpha \leq 1$, the discount must satisfy $0 \leq \gamma \leq 1$, and both the old estimate and the reward must be finite. Here $\alpha$ is the learning rate, $\gamma$ is the discount factor, `old` is the current estimate $Q(s, a)$, and `reward` is the observed reward $r$.

A learning rate of zero would learn nothing; a learning rate above one would overshoot the target; a non-finite number would poison every later update. Anything failing raises `ValueError("invalid settings")`.

The second guard clause checks the next values, but only when they are needed: if the transition is not terminal, `next_values` must be non-empty and all finite. Here `done` marks a terminal transition and `next_values` holds the action values $Q(s', a')$ in the next state. If `done` is true, the list is ignored entirely — the code never looks at it, so passing a stale or empty list at termination is harmless.

That asymmetry is deliberate: a terminal target needs no future, so demanding next values there would be demanding something meaningless. Anything failing raises `ValueError("missing next values")`.

The target line is the whole algorithm in one expression: `target=reward if done else reward+gamma*max(next_values)`. Read it as two cases. If `done`, the target is the reward alone: $y = r$. If not `done`, the target is the reward plus the discounted best next value: $y = r + \gamma \max_{a'} Q(s', a')$.

Here $y$ is the TD target, $r$ is the reward, $\gamma$ is the discount factor, $s'$ is the next state, and $a'$ ranges over its actions. The `max` is the off-policy choice from Section 2: the target assumes optimal play from the next state onward, whatever the behavior policy did.

The return line is the nudge: `return old+alpha*(target-old)`. Here `old` is the current estimate, `alpha` is the learning rate, and `target` is the TD target. The difference `target-old` is the TD error $\delta$, and the update moves the estimate by $\alpha \delta$ toward the target. With $\alpha = 1$ it lands exactly on the target; with $\alpha = 0.1$ it moves a tenth of the way.

The function returns a new number and changes nothing else: there is no stored table here, no sweep, no memory. The caller owns the table; this function owns one update.

### Trying it with the worked cases

Run the cases from Section 3 through the function and check that the answers match your hand computation:

```python
assert q_update(2, 1, [4, 3], False, 0.1, 0.5) == 2.1
assert q_update(2, 1, [], True, 0.1, 0.5) == 1.9
assert q_update(2, 1, [4], False, 0.5, 0.9) == 3.3
assert q_update(2, 1, [], True, 0.5, 0.9) == 1.5
```

These assertions are the contract, written as checks. If your implementation in [exercise.py](exercise.py) passes them, it agrees with the hand computation. Run them with `python scripts/check.py 71-q-learning --exercise`.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

An update that only works when the inputs are clean is a demo. The interesting part of the design is the failure modes, because a learner meets far more confusing transitions in production than clean ones. There are five failure modes in this chapter, and one silent danger outside the code.

**Missing next values.** Calling the update on a non-terminal transition with an empty `next_values` list raises `ValueError("missing next values")`. The test in [test_lab.py](test_lab.py) checks exactly this: `q_update(2, 1, [], False, 0.1, 0.5)` must raise. Without the guard, `max` of an empty sequence would raise a bare `ValueError` anyway — but with a message that says nothing about what went wrong. The explicit check exists so the error names the missing data, not the failed builtin.

**Bootstrapping across a terminal.** If the caller forgets to set `done` at the end of an episode and passes the next episode's first state as `next_values`, the update adds $\gamma \max Q$ from a different episode to this episode's reward. The numbers still compute; nothing raises; the values quietly absorb rewards that belong to another episode.

In Case 2 the correct new value is $1.9$; bootstrapping across the boundary with next values $[4]$ and $\gamma = 0.5$ would give $2.1$ instead — the same number as the non-terminal case, for the wrong reason. Marking termination correctly is the caller's job, and this function cannot check it. That is the most dangerous failure in the chapter, because it is silent.

**Truncation is not termination.** A time limit that cuts an episode short at step 100 is not the same as the episode ending. If the agent would have continued, the state after the cutoff still has future value, and setting `done` to true throws that value away. The correct treatment is a modeling choice: either bootstrap with the next state's values, treating the cutoff as an ordinary transition, or mark it as terminal and accept the bias.

The code cannot decide for you. It only obeys the flag. Document which choice your environment makes, and make the same choice everywhere.

**A learning rate that never decays.** A constant $\alpha = 0.1$ keeps every update moving a tenth of the way toward a noisy target, forever. The estimates never settle: they jitter around the truth by an amount set by the noise and by $\alpha$. The classical fix is the Robbins-Monro condition: the step sizes must satisfy $\sum \alpha_t = \infty$ and $\sum \alpha_t^2 < \infty$, where $\alpha_t$ is the learning rate at visit $t$.

The first sum says the steps must add up to enough total movement to reach the truth from anywhere; the second says they must shrink fast enough for the noise to average out. A constant $\alpha$ satisfies the first and fails the second. In practice, many implementations keep $\alpha$ constant and accept the jitter, or decay it on a schedule. Either way, say which one you chose.

**A discount of $\gamma = 1$ in a continuing task.** This chapter's code allows $\gamma = 1$, and Section 3 showed the arithmetic still works for one update: with $Q = 0$, $r = 1$, next value $4$, and $\alpha = 0.5$, the new value is $2.5$. But if the task never terminates and rewards keep coming, the true values are infinite, and no finite number of updates can represent them.

Lesson 70 forbade $\gamma = 1$ because planning needs finite values; this chapter allows it because one update is always finite. The difference is real: allowing $\gamma = 1$ in the update function does not make $\gamma = 1$ safe in a continuing task. It only moves the responsibility to the caller.

> **Common mistake.** Treating the TD target as the truth and setting $\alpha = 1$ "to learn faster". The target is built from old estimates that may be wrong, so jumping all the way to it imports their errors at full strength. With $\alpha = 1$, Case 1's update would land on $3$ in one step — and the next sample, if the reward had been $0$ instead of $1$, would land on $2$. Fast learning from single samples is fast forgetting of everything else. The learning rate is a trust knob, not a speed knob.

**The silent danger: the data distribution.** Nothing in this chapter's code checks which state-action pairs the behavior policy visits. If the behavior policy never tries a particular action, its Q value never updates, and the greedy policy extracted at the end is a guess about an action nobody tried. Q-learning is off-policy, so it can learn from any behavior — but "any behavior" still has to cover the actions that matter.

Coverage is a property of the data, not of the update, and no update rule can fix data that never arrives.

<a name="chapter-section-6"></a>

## 6. The hard question: why the maximum, and why it is off-policy

So far we have used the `max` in the target. Now let us derive what it means, because the derivation is where the off-policy idea stops looking like a trick.

![Greedy road versus walked road](../../docs/diagrams/textbook/71-two-paths.svg)
**Figure 71.3.** The greedy road is worth 4, the road actually walked is worth 3 — and the learned value follows the crowned road, not the walked one.

Start with the Bellman optimality equation from Lesson 70: $Q^*(s, a) = \mathbb{E}[r + \gamma \max_{a'} Q^*(s', a')]$, where $Q^*$ is the optimal action-value function, $s$ is the state, $a$ is the action, $r$ is the reward, $\gamma$ is the discount factor, $s'$ is the next state, $a'$ ranges over the actions in $s'$, and $\mathbb{E}$ is the expectation over the environment's randomness.

The expectation is over what the environment does — the next state and the reward — not over what the agent does next. The agent's next action is already decided by the equation: it is the best one, $\max_{a'}$. That is why the target uses the maximum. It is not a choice the algorithm makes; it is what the equation for optimal values demands.

Q-learning turns that equation into a stochastic update by replacing the expectation with one sample: the observed reward $r$ and the observed next state $s'$. The update is $Q(s, a) \leftarrow Q(s, a) + \alpha[r + \gamma \max_{a'} Q(s', a') - Q(s, a)]$, where $Q$ is the current estimate, $\alpha$ is the learning rate, $r$ is the sampled reward, $\gamma$ is the discount factor, $s'$ is the sampled next state, and $a'$ ranges over its actions.

One sample replaces the whole expectation. That is the entire leap from planning to learning: the model gave the expectation in Lesson 70, and experience gives one sample of it here.

Now compare with SARSA, the on-policy cousin. SARSA's target uses the action actually taken next: $y = r + \gamma Q(s', a')$, where $y$ is the target, $r$ is the reward, $\gamma$ is the discount factor, $s'$ is the next state, and $a'$ is the action the behavior policy actually took in $s'$.

If the behavior policy explored and took the action worth $3$ while the best was worth $4$, SARSA's target with $r = 1$ and $\gamma = 0.5$ is $1 + 0.5 \times 3 = 2.5$, and the update from $Q = 2$ with $\alpha = 0.1$ gives $2.05$. Q-learning's target for the same transition is $3$, giving $2.1$.

The difference is $0.05$ on one update — small, but it compounds: SARSA evaluates the exploratory policy, Q-learning evaluates the optimal one. If the behavior policy is timid, SARSA learns timid values. Q-learning learns what the agent could do if it stopped exploring, even while it is still exploring.

> **Key idea.** Q-learning separates what you do from what you learn. The behavior policy can explore freely, and the learned values still describe the optimal policy. That separation is what makes off-policy learning powerful — and it is also what makes the maximum in the target a source of bias, which Section 7 explains.

<a name="chapter-section-7"></a>

## 7. From code to the overestimation bias

Up to now we have talked about the update as arithmetic. It is useful to step back and ask what the `max` does to noise, because the answer is a systematic bias that no amount of data removes on its own.

The target uses $\max_{a'} Q(s', a')$, where $Q$ is the current estimate and $a'$ ranges over the actions in $s'$. But the current estimates are noisy: each one is built from a finite number of samples, so each one is the truth plus some error. The maximum of noisy estimates is biased upward, because the maximum picks the action whose error happens to be largest.

In symbols, $\mathbb{E}[\max_{a'} \hat{Q}(s', a')] \geq \max_{a'} \mathbb{E}[\hat{Q}(s', a')]$, where $\hat{Q}$ is the noisy estimate, $\mathbb{E}$ is the expectation, and $a'$ ranges over the actions. The left side is what the target uses; the right side is the maximum of the true values. Even if every estimate is unbiased on its own, the maximum of the estimates is biased high. The more actions there are, and the noisier the estimates, the larger the bias.

A concrete check makes it tangible. Suppose two actions in the next state both have a true value of $0$, and the estimates are $+1$ and $-1$ because of sampling noise — one overestimated, one underestimated, averaging to the truth. The target uses $\max(1, -1) = 1$, which is $1$ above the true maximum of $0$.

The noise averaged out across the two actions, but the maximum kept only the lucky one. Now the update pushes the current state's value toward a target that is $1$ too high, and that inflated value becomes the next state's estimate for some other update. Overestimation propagates backwards through the state space, one update at a time.

The standard fix is Double Q-learning: keep two independent estimates, use one to choose the best action and the other to evaluate it. If $Q^A$ chooses the action and $Q^B$ evaluates it, the target becomes $y = r + \gamma Q^B(s', \arg\max_{a'} Q^A(s', a'))$, where $y$ is the target, $r$ is the reward, $\gamma$ is the discount factor, $s'$ is the next state, and $a'$ ranges over its actions.

The choosing estimate's lucky error no longer inflates the evaluation, because the evaluation comes from an independent estimate. Double Q-learning does not remove all bias — the two estimates are rarely fully independent in practice — but it removes the systematic upward push. The deep dive asks you to test it on noisy zero-mean actions, where the bias is easiest to see.

<a name="chapter-section-8"></a>

## 8. The mathematics of the stochastic update

Everything so far has been about one update. Now step back and ask what thousands of updates converge to, because the answer shows where the guarantees live — and where they stop.

Write the update as $Q_{t+1}(s, a) = Q_t(s, a) + \alpha_t [y_t - Q_t(s, a)]$, where $Q_t$ is the estimate after $t$ updates, $\alpha_t$ is the learning rate at update $t$, and $y_t$ is the target built from the $t$-th sampled transition. The bracket is the TD error $\delta_t = y_t - Q_t(s, a)$.

Take the expectation over the sampled transition, holding the current estimates fixed: $\mathbb{E}[y_t] = \sum_{s'} P(s'|s, a)[r + \gamma \max_{a'} Q_t(s', a')]$, where $P(s'|s, a)$ is the transition probability, $r$ is the reward, $\gamma$ is the discount factor, and $Q_t$ is the current estimate. The expected update is therefore the Bellman optimality operator applied to the current estimates, minus the current estimates — exactly the direction value iteration moves, but with one sample instead of the full expectation.

That expectation is the key to the convergence theorem. In a finite, stationary MDP, if every state-action pair is visited infinitely often and the learning rates satisfy the Robbins-Monro conditions $\sum \alpha_t = \infty$ and $\sum \alpha_t^2 < \infty$, then tabular Q-learning converges to the optimal action values $Q^*$ with probability one.

Here $\alpha_t$ is the learning rate at visit $t$ and $Q^*$ is the optimal action-value function. The conditions are load-bearing: infinite visits mean the behavior policy must keep exploring forever, and the decaying step sizes mean the noise must eventually average out. A constant $\alpha = 0.1$ violates the second condition, so the theorem does not cover the constant-rate version most people actually run — it jitters forever around the truth instead of settling on it. The theorem describes the ideal; the implementation is an approximation of the ideal.

Now the limits, because they matter as much as the theorem. The theorem needs a finite table, one number per state-action pair. With function approximation — a neural network standing in for the table — the convergence proof breaks: the update to one pair changes the values of other pairs, the contraction argument fails, and Q-learning with a neural network can diverge.

That combination, deep Q-learning, works in practice only with extra machinery: a replay buffer, a frozen target network, and careful tuning. The theorem also needs a stationary MDP. If the environment changes while the agent learns — a warehouse that rearranges its shelves — old estimates become stale, and the algorithm must keep learning forever rather than converge.

A teaching update on one transition is the beginning of that design, not the end of it.

![Staircase of estimates](../../docs/diagrams/textbook/71-staircase.svg)
**Figure 71.4.** Wobbly estimates climb toward the true value while the learning rate α shrinks with every step.

<a name="chapter-section-9"></a>

## 9. The cost of learning one transition at a time

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what learning costs when information arrives one transition at a time.

**Cost per update.** One update is $O(|A|)$ work, where $|A|$ is the number of actions in the next state: the `max` scans the next values once. Memory is $O(|S| \cdot |A|)$ for the table, where $|S|$ is the number of states and $|A|$ is the number of actions per state.

Compare that with Lesson 70: one value-iteration sweep costs $O(|S| \cdot |A| \cdot B)$ and updates every state at once, where $B$ is the branching factor. Q-learning's update is far cheaper — but it updates one pair, not all of them. The cheapness is per update, not per unit of progress.

**Number of updates.** Value iteration's error shrinks by $\gamma$ per sweep, deterministically. Q-learning's error shrinks only in expectation, and only as fast as the visits arrive. In the five-repeat experiment from Section 3, the gap to the target after $n$ updates was $0.9^n$ — the same geometric decay as value iteration, but for one pair only, and only because the target was frozen.

In a real run the target moves as the next state's estimates change, so progress is slower and noisier. There is no honest universal number for "how many updates": it depends on the size of the state space, the exploration policy, the learning rate, and the noise. What can be said honestly is the scaling: doubling the state-action pairs roughly doubles the visits needed to cover them, and a learning rate of $\alpha$ needs on the order of $1 / \alpha$ visits to one pair before its estimate catches up to a fixed target.

**When one transition at a time is not the answer.** The update in this chapter throws each sample away after using it once. Experience replay keeps samples in a buffer and reuses them, which is strictly more sample-efficient on a fixed dataset — at the cost of memory and of learning from stale data.

Eligibility traces propagate one reward backwards across several past pairs in a single update, which speeds up credit assignment in long chains. And when the state space is large, the table itself is the bottleneck, which is where function approximation begins. The update in this chapter is the baseline everything else is measured against, not the final word.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a mechanism that looks like a guarantee — the convergence theorem, the cheap update — turns out to have conditions, and the conditions are where the engineering lives. That is what agent engineering is: the update gives you a rule, and the conditions tell you whether the rule applies.

<a name="chapter-section-10"></a>

## 10. Q-learning, SARSA, and value iteration

Three methods sit on the same spectrum, and choosing between them is easier once you have seen the Q-learning update working. They differ in one thing: where the target comes from.

**Q-learning** is off-policy: its target is $y = r + \gamma \max_{a'} Q(s', a')$, where $y$ is the target, $r$ is the reward, $\gamma$ is the discount factor, $s'$ is the next state, and $a'$ ranges over its actions. It learns the optimal values while behaving arbitrarily, which makes it the right choice when exploration is expensive or when the data comes from another policy — for example, from human demonstrations or from an older version of the agent.

Its weakness is the overestimation bias from Section 7, and the fact that it learns about a policy it never executes, which can make its values optimistic about actions it has never tried.

**SARSA** is on-policy: its target is $y = r + \gamma Q(s', a')$, where $a'$ is the action the behavior policy actually takes next. It learns the values of the policy it executes, including its exploration, which makes it the right choice when the behavior policy is the product — for example, a robot that must not fall off a cliff while it is still learning.

Its weakness is that it learns timid values when the behavior is timid, and it cannot reuse data collected by a different policy. Q-learning is the method you implement first. SARSA is the method you reach for when the exploration itself has consequences.

**Value iteration** (Lesson 70) is planning, not learning: it computes the same optimal values from a known model, sweeping all states at once. It needs no data and no exploration, but it needs the model. Use it when the model is known and small. Use Q-learning when the model is unknown and must be learned from experience. Use SARSA when the policy being executed is the thing you need to evaluate.

These three compose in history, not in code: value iteration is the planning baseline, Q-learning is what you get when the model is taken away, and SARSA is what you get when the behavior policy matters as much as the optimum. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Learn the optimal values when you can afford to explore freely. Learn the behavior's values when exploration itself can hurt. Plan when you have the model. The target you choose is the policy you end up evaluating.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real training runs.

> **Misunderstanding 1 — "Q-learning learns from the action it took."** No. It learns from the best next action, not the one taken. The action taken decides which pair gets updated; the maximum over the next state's actions decides the target. Confusing the two turns Q-learning into SARSA without noticing.

> **Misunderstanding 2 — "A bigger learning rate learns faster."** No. A bigger learning rate trusts single samples more, which makes the estimates noisier, not better. With $\alpha = 1$, one unlucky reward swings the estimate all the way to a target built from possibly wrong values. Speed comes from coverage and from a decaying schedule, not from a large $\alpha$.

> **Misunderstanding 3 — "The TD target is the truth."** No. The target is built from the same estimates it is trying to improve, so it inherits their errors. That is bootstrapping, and it is why the maximum overestimates and why the learning rate must be less than one. A target is a suggestion from the current estimates, not a measurement of the world.

> **Misunderstanding 4 — "Terminal and truncated are the same flag."** No. A terminal state has no future; a truncated episode was cut short by a time limit and its last state still has future value. Setting `done` on a truncation throws that value away and biases every estimate that bootstraps from it. The flag is a modeling decision, not a formality.

> **Misunderstanding 5 — "Q-learning converges, so the implementation converges."** No. The theorem needs infinite visits to every pair and decaying step sizes. A constant $\alpha = 0.1$ violates the decay condition, a behavior policy that never tries an action violates the coverage condition, and a neural network instead of a table violates the tabular condition. The theorem describes the ideal; check the conditions before claiming the guarantee.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing an update by hand before trusting code.

### Q1 · Beginner: one update by hand

**Question.** The old estimate is $Q = 2$, the reward is $r = 1$, the next state's action values are $[4, 3]$, the discount is $\gamma = 0.5$, and the learning rate is $\alpha = 0.1$. The transition is not terminal. What is the new value? Here $Q$ is the old estimate, $r$ is the reward, $\gamma$ is the discount factor, and $\alpha$ is the learning rate.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The best next value is $\max(4, 3) = 4$. The target is $y = 1 + 0.5 \times 4 = 3$. The TD error is $\delta = 3 - 2 = 1$. The update is $Q \leftarrow 2 + 0.1 \times 1 = 2.1$.

**Answer.** $2.1$.

**What this teaches.** The target uses the maximum over the next state's actions, not the action the behavior policy took. If you used $3$ instead of $4$, you computed the SARSA target, and your answer would be $2.05$ — a different algorithm's answer to the same transition.

</details>

### Q2 · Calculation: terminal versus non-terminal

**Question.** With $Q = 2$, $r = 1$, $\gamma = 0.9$, and $\alpha = 0.5$, compute the new value for a terminal transition and for a non-terminal transition whose next values are $[4]$. Here $Q$ is the old estimate, $r$ is the reward, $\gamma$ is the discount factor, and $\alpha$ is the learning rate. Explain why the same reward moves the estimate in opposite directions.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Terminal: the target is $y = 1$, the error is $\delta = 1 - 2 = -1$, and the new value is $2 + 0.5 \times (-1) = 1.5$. Non-terminal: the target is $y = 1 + 0.9 \times 4 = 4.6$, the error is $\delta = 4.6 - 2 = 2.6$, and the new value is $2 + 0.5 \times 2.6 = 3.3$.

Both were verified against the code. The reward is the same, but the future differs: in the terminal case there is no future, so a reward of $1$ is disappointing against an old estimate of $2$; in the non-terminal case the future is worth $3.6$ after discounting, so the same reward is good news.

**Answer.** Terminal: $1.5$. Non-terminal: $3.3$.

**What this teaches.** The reward alone never decides the direction of an update; the target does, and the target includes the future. Forgetting the `done` flag does not just change a number — it changes the sign of the learning signal.

</details>

### Q3 · Coding: implement and test the update

**Question.** Implement `q_update(old, reward, next_values, done, alpha, gamma)` and add tests for the terminal case, the missing-values error, and an invalid learning rate.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): validate the settings, validate the next values only when the transition is not terminal, build the target with the `max`, and move a fraction $\alpha$ of the way toward it. The tests in [test_lab.py](test_lab.py) check the two lab values and the missing-values error.

Add a test for an invalid learning rate of your own: `q_update(2, 1, [4], False, 0, 0.5)` must raise `ValueError`, because $\alpha = 0$ would learn nothing, and `q_update(2, 1, [4], False, 1.5, 0.5)` must raise `ValueError`, because $\alpha = 1.5$ would overshoot the target.

```python
def test_invalid_alpha(self):
    with self.assertRaises(ValueError):
        q_update(2, 1, [4], False, 0, 0.5)
    with self.assertRaises(ValueError):
        q_update(2, 1, [4], False, 1.5, 0.5)
```

**What this teaches.** The guard clauses are part of the contract, not decoration. A test that only checks correct values cannot catch an implementation that silently accepts a learning rate of zero — an implementation that runs, returns numbers, and learns nothing at all.

</details>

### Q4 · Intermediate: Q-learning versus SARSA on one transition

**Question.** A transition has old estimate $Q = 2$, reward $r = 1$, next values $[4, 3]$, $\gamma = 0.5$, and $\alpha = 0.1$. The behavior policy took the action worth $3$ in the next state. Compute the Q-learning update and the SARSA update, and say which policy each one evaluates. Here $Q$ is the old estimate, $r$ is the reward, $\gamma$ is the discount factor, and $\alpha$ is the learning rate.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Q-learning uses the maximum: the target is $y = 1 + 0.5 \times 4 = 3$, the error is $1$, and the new value is $2.1$. SARSA uses the action actually taken: the target is $y = 1 + 0.5 \times 3 = 2.5$, the error is $0.5$, and the new value is $2.05$. Q-learning evaluates the optimal policy — what the agent could do if it always picked the best action. SARSA evaluates the behavior policy — what the agent actually does, exploration included.

**Answer.** Q-learning: $2.1$, evaluating the optimal policy. SARSA: $2.05$, evaluating the behavior policy.

**What this teaches.** The two algorithms differ by one number in the target — the maximum versus the taken action — and that one number is the whole difference between off-policy and on-policy learning. If you cannot say which policy an update evaluates, you cannot say what its values mean.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that Q-learning actually learns the optimal values, rather than merely moving numbers around?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Build a small stochastic gridworld with a known optimal value function computed by value iteration from Lesson 70 — that is the oracle. Train tabular Q-learning and SARSA on the same grid with the same exploration schedules and seeds, and after fixed numbers of episodes record three things: the mean return of the greedy policy extracted from the learned values, the largest absolute error between the learned Q values and the oracle, and how often the greedy policy takes an unsafe path, if the grid has one.

Sweep the learning rate over $0.05$, $0.1$, and $0.5$, and the exploration schedule over fixed and decaying rates. Then add noise: give two actions in one state the same true value but noisy estimates, and measure the overestimation by comparing the learned maximum with the oracle maximum. If Q-learning's greedy policy reaches the oracle return while its Q error stays large, say so — the policy can be right while the values are wrong, and that distinction is a finding, not a failure to report.

**Limits.** A gridworld with a value-iteration oracle establishes mechanism behavior, not production performance. It has a small state space, a stationary environment, and full coverage by construction. A real task has a large state space, a changing environment, and coverage that depends on the behavior policy. State these limits in the report, alongside the results, and do not present simulator numbers as evidence about a deployed agent. This is a reference experiment design, not a claim that it was run.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Q-learning learns action values from single sampled transitions, without a model: each update builds a target from the observed reward plus the discounted best next value, and moves the old estimate a fraction $\alpha$ of the way toward it. The target uses the maximum over next actions, which makes the algorithm off-policy — it learns the optimal values while behaving arbitrarily — and the terminal case drops the future entirely, so the same reward can move the estimate up or down.

The maximum also injects an upward bias, because the maximum of noisy estimates keeps the lucky error; Double Q-learning is the standard fix. Convergence needs infinite visits and decaying step sizes, conditions a constant learning rate violates, and the update costs $O(|A|)$ per transition while value iteration costs $O(|S| \cdot |A| \cdot B)$ per sweep.

And the learned values are only as good as the data that produced them: no update rule can fix coverage that never arrives. The next step is exploration itself — Lesson 74 asks how to choose what to try next, so the visits Q-learning needs actually happen.

**Self-check.** Can you compute the update for $Q = 2$, $r = 1$, next values $[4, 3]$, $\gamma = 0.5$, $\alpha = 0.1$ without looking at the table? Can you explain why bootstrapping across a terminal changes the sign of the learning signal? Can you derive the overestimation inequality and say why two estimates fix it?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 71-q-learning --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into off-policy targets, exploration, and the Double Q fix for overestimation. Lesson 74 decides which action to try next when the values are still uncertain.
