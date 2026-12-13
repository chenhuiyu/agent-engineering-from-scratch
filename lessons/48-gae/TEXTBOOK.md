# GAE: one knob between a guess and the whole future

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 47, especially discounted returns (Lesson 47)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have computed an advantage by hand and in code, and you will know exactly what $\lambda$ does to it. Second pass: Sections 5–9, then run the comparison in the extension design in Section 12 and change one variable at a time.

The mathematics in Sections 6 and 8 is the reason the code in Section 4 scans backwards with a decaying weight. Read them in that order and the recursion will feel earned rather than arbitrary.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a judge](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the advantages](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why does lambda interpolate bias and variance?](#chapter-section-6)
- [7. From code to numbers](#chapter-section-7)
- [8. The mathematics of telescoping](#chapter-section-8)
- [9. The cost of a wrong value function](#chapter-section-9)
- [10. GAE, Monte Carlo, and TD(0)](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a judge

The terminal step gives reward 3 and current value 1, but the next array entry says value 10. What does the terminal flag do to GAE?

![Three-panel example: Current and next values — Reward 3; V=1, V′=10 — This step ends the episode / Apply terminal mask — Future value is zeroed out — It also cuts off future advantages / Advantage at this step — A = 3 − 1 = 2 — The array entry 10 doesn't inflate it](../../docs/diagrams/textbook/48-mobile-example.svg)
**Figure 48.1.** The array entry 10 doesn't inflate it.

Imagine you coach a chess player. After every move, you want to tell them whether that move was good — not whether they eventually won the game, but whether *that move* helped. The final result is too coarse: a player can win despite a bad move, and lose despite a brilliant one. What you need is a judgement per move, made while the game is still going.

Lesson 47 gave you the return: the discounted sum of everything after a decision. The return judges a move by its consequences, and it is the ground truth. But it has a practical problem: it needs the whole future. You cannot compute it until the episode ends, and when you finally can, it is noisy — a hundred future rewards, each with its own randomness, summed into one number.

The alternative is to guess. A value function looks at a position and estimates how well things will go from there. If the estimate is good, you can judge a move immediately: compare what actually happened — one reward plus the value of the next position — against what was expected. The difference is the surprise, and the surprise is the judgement. But if the estimate is bad, the judgement is bad, and no amount of cleverness downstream can fix it.

> **Key idea.** An advantage is a judgement of one action, built from surprises. Each surprise is one step's reward plus the change in the value estimate. $\lambda$ sets how many surprises to add up before stopping. If you remember one sentence from this chapter, remember that one.

The mechanism that computes it is one short function, and it fits in eleven lines. But those eleven lines hide three mistakes that confuse almost everyone the first time they meet them: forgetting that the values list is one longer than the rewards list, forgetting the terminal mask and letting the next episode's value leak in, and believing that $\lambda = 1$ is always best. That is the whole chapter, stated in advance.

![Chess coach pointing at three moves, each with a surprise bubble, and a lambda slider](../../docs/diagrams/textbook/48-chess-coach.svg)

**Figure 48.2.** The coach judges one surprise per move (+, −, +); the λ slider runs from a single surprise (λ = 0) to the whole row (λ = 1).

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the recursion in Section 4 will look like a trick.

### value

A value, written $V(s)$, is the estimated return of being in state $s$. Here $V$ is the value function, $s$ is a state, and $V(s)$ is the expected discounted sum of future rewards from $s$ onwards. A value is a guess about the future, made by a function that was trained on past experience. In this chapter the values are given as numbers, $V_0, V_1, \ldots, V_T$, one per step plus one for the state after the last step.

### TD residual

A TD residual, written $\delta_t$ (delta), is the surprise at step $t$: the reward plus the change in value. In symbols, $\delta_t = r_t + \gamma (1 - d_t) V_{t+1} - V_t$, where $r_t$ is the reward at step $t$, $\gamma$ is the discount factor, $d_t$ is the terminal mask, $V_{t+1}$ is the value of the next state, and $V_t$ is the value of the current state.

A positive $\delta_t$ means things turned out better than the value function expected; a negative $\delta_t$ means worse. The name "TD" stands for temporal difference: the difference between two value estimates one step apart, plus the reward that arrived in between.

### advantage

An advantage, written $A_t$, is the judgement of the action at step $t$: how much better or worse it was than expected. In symbols, $A_t = Q(s_t, a_t) - V(s_t)$, where $s_t$ is the state, $a_t$ is the action taken, $Q(s_t, a_t)$ is the estimated return of taking that action, and $V(s_t)$ is the estimated return of the average action.

A positive advantage means the action beat expectations, so its probability should go up. A negative advantage means it fell short, so its probability should go down. Lesson 49 is about what to do with $A_t$ once you have it; this chapter is about estimating it.

### lambda

Lambda, written $\lambda$, is a number between $0$ and $1$ that sets how far the advantage reaches into the future. Here $\lambda$ is the mixing knob, and the weight on a surprise $k$ steps ahead is $(\gamma \lambda)^k$. With $\lambda = 0$, only the immediate surprise counts. With $\lambda = 1$, every future surprise counts, discounted only by $\gamma$. In between, the weights decay by one more factor of $\gamma \lambda$ per step.

### gamma-lambda product

The product $\gamma \lambda$ is the per-step decay of the weights in the advantage sum. Here $\gamma$ is the discount factor and $\lambda$ is the mixing knob, so $\gamma \lambda$ is a single number between $0$ and $1$ that controls how fast old surprises stop mattering. With $\gamma = 0.9$ and $\lambda = 0.5$, the product is $0.45$: a surprise one step ahead counts at $45\%$, two steps ahead at $20.25\%$, three steps ahead at about $9\%$.

Notice what is missing from these definitions. There is no policy, no ratio, no clip, no training loop. That is deliberate. This chapter isolates one component — the advantage estimate — and studies it until it is boring. Lesson 49 takes the estimate and turns it into a policy update. But the estimate itself is just a weighted sum of surprises, and a weighted sum deserves to be understood on its own.

One more distinction, because it prevents a common confusion later: the **TD residual** $\delta_t$ is the surprise at one step, and the **advantage** $A_t$ is the weighted sum of surprises from step $t$ onwards. With $\lambda = 0$ they are the same thing, $A_t = \delta_t$. With $\lambda > 0$ they differ, and the difference is the whole point of the chapter: the advantage looks further ahead than any single surprise.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us compute the advantages by hand for the example in the tests. Take rewards $[1, 2]$, values $[0.5, 1, 9]$, a done mask of $[\text{False}, \text{True}]$, a discount factor of $\gamma = 0.9$, and $\lambda = 0.5$. Here $[1, 2]$ are the rewards at steps $0$ and $1$; $[0.5, 1, 9]$ are the values $V_0 = 0.5$, $V_1 = 1$, $V_2 = 9$, one per step plus one for the state after the last step; $[\text{False}, \text{True}]$ says step $1$ ends an episode; $\gamma = 0.9$ is the discount factor; and $\lambda = 0.5$ is the mixing knob.

First compute the TD residuals, one per step, with $\delta_t = r_t + \gamma (1 - d_t) V_{t+1} - V_t$.

**Step 1 — the terminal step.** The reward is $r_1 = 2$, the mask is $d_1 = \text{True}$, so $(1 - d_1) = 0$, the next value $V_2 = 9$ is multiplied by zero, and the current value is $V_1 = 1$. Plugging in: $\delta_1 = 2 + 0.9 \times 0 \times 9 - 1 = 2 + 0 - 1 = 1$.

The surprise is $1$: the step earned $2$ where the value function expected $1$, and the value of the next state does not matter, because the episode ended. Notice the $9$ sitting in the values list, unused. It is the value of the state after the episode ended — a number that belongs to the next episode, and the mask keeps it out.

**Step 0 — the first step.** The reward is $r_0 = 1$, the mask is $d_0 = \text{False}$, so $(1 - d_0) = 1$, the next value is $V_1 = 1$, and the current value is $V_0 = 0.5$. Plugging in: $\delta_0 = 1 + 0.9 \times 1 \times 1 - 0.5 = 1 + 0.9 - 0.5 = 1.4$. The surprise is $1.4$: the step earned $1$ and moved to a state worth $1$, discounted to $0.9$, where the value function had expected only $0.5$.

Now combine the residuals into advantages with the recursion $A_t = \delta_t + \gamma \lambda (1 - d_t) A_{t+1}$. Here $A_t$ is the advantage at step $t$, $\delta_t$ is the surprise, $\gamma \lambda$ is the per-step decay, $d_t$ is the terminal mask, and $A_{t+1}$ is the next advantage. Work backwards from the last step, where $A_2 = 0$ because there is no step after the last one.

**Step 1.** $A_1 = \delta_1 + \gamma \lambda (1 - d_1) A_2 = 1 + 0.9 \times 0.5 \times 0 \times 0 = 1$. The last advantage is just its own surprise: the terminal mask cuts off everything after it.

**Step 0.** $A_0 = \delta_0 + \gamma \lambda (1 - d_0) A_1 = 1.4 + 0.9 \times 0.5 \times 1 \times 1 = 1.4 + 0.45 = 1.85$. The first advantage is its own surprise of $1.4$, plus $45\%$ of the next advantage of $1$.

The answer is $[1.85, 1]$. Check it against the code:

```python
gae([1, 2], [.5, 1, 9], [False, True], .9, .5)  # [1.85, 1.0]
```

| Step | $r_t$ | $V_t$ | $V_{t+1}$ | $d_t$ | $\delta_t$ | $A_t$ |
|---|---|---|---|---|---|---|
| 0 | 1 | 0.5 | 1 | False | $1 + 0.9 \times 1 - 0.5 = 1.4$ | $1.4 + 0.45 \times 1 = 1.85$ |
| 1 | 2 | 1 | 9 | True | $2 + 0.9 \times 0 \times 9 - 1 = 1$ | $1$ |

Three things in this table deserve attention.

First, **the value $9$ is a trap, and the mask springs it**. $V_2 = 9$ is ten times larger than any other number in the example. If the mask forgot it — if step 1 were marked non-terminal — then $\delta_1$ would be $2 + 0.9 \times 9 - 1 = 9.1$ instead of $1$, and $A_0$ would be $1.4 + 0.45 \times 9.1 = 5.495$ instead of $1.85$.

The code confirms both: with the mask forgotten, the answer is $[5.495, 9.1]$. One wrong flag inflates the advantages fivefold. The $9$ is there on purpose, in the tests, to catch exactly this mistake.

Second, **the advantage at step 0 is larger than either surprise alone**. It is $1.85$, while $\delta_0 = 1.4$ and $\delta_1 = 1$. That is the point of the sum: a good action followed by another good outcome is better than either in isolation. The weight $0.45$ says how much the future surprise counts: less than half, because it is one step away and $\lambda = 0.5$ says to trust the guess halfway.

Third, notice what does not happen. Nobody computes the return $G_t$ first and subtracts $V_t$. The recursion works directly on the residuals, one step at a time, backwards. Section 8 proves that with $\lambda = 1$ the result equals the return minus the value — but the code never computes the return. The residual recursion is the efficient form, and the return-minus-value identity is a check on it, not the implementation.

Now the two endpoints, on the same numbers, to show what $\lambda$ does. With $\lambda = 0$, the recursion stops after one surprise: $A_1 = 1$, $A_0 = \delta_0 = 1.4$. The answer is $[1.4, 1]$. With $\lambda = 1$, the weights decay only by $\gamma$: $A_1 = 1$, $A_0 = 1.4 + 0.9 \times 1 \times 1 = 2.3$. The answer is $[2.3, 1]$. The code agrees with both:

```python
gae([1, 2], [.5, 1, 9], [False, True], .9, 0)  # [1.4, 1.0]
gae([1, 2], [.5, 1, 9], [False, True], .9, 1)  # [2.3, 1.0]
```

Read the three answers as a story: $\lambda = 0$ trusts the value function completely and looks one step ahead, giving $1.4$. $\lambda = 0.5$ splits the difference, giving $1.85$. $\lambda = 1$ trusts the sampled future completely and looks all the way ahead, giving $2.3$. The knob moves the answer smoothly between the guess and the data, and Section 6 explains what that movement costs.

<a name="chapter-section-4"></a>

## 4. Building the advantages

Here is the complete teaching implementation. It is eleven lines long, and you should read every one of them, because there is nothing else hiding behind it — no training loop, no policy, no hidden state.

```python
def gae(rewards,values,done,gamma,lam):
    if len(values)!=len(rewards)+1 or len(done)!=len(rewards) or not (0<=gamma<=1 and 0<=lam<=1):
        raise ValueError("invalid trajectory")
    out=[0.0]*len(rewards)
    a=0
    for t in reversed(range(len(rewards))):
        m=not done[t]
        delta=rewards[t]+gamma*m*values[t+1]-values[t]
        a=delta+gamma*lam*m*a
        out[t]=a
    return out
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause checks the inputs before any arithmetic happens. `len(values)!=len(rewards)+1` rejects a values list of the wrong length: there must be one value per step, plus one more for the state after the last step, because the residual at the last step needs $V_{T}$. Here $T$ is the number of steps, so the values list has $T + 1$ entries and the rewards list has $T$. `len(done)!=len(rewards)` rejects a done list that does not line up with the rewards, for the same reason as Lesson 47: every step needs exactly one flag. `not (0<=gamma<=1 and 0<=lam<=1)` rejects a discount factor or a $\lambda$ outside $[0, 1]$: here $\gamma$ is the discount factor and $\lambda$ is the mixing knob, and either one outside $[0, 1]$ would make the weights grow or alternate in sign. Anything failing these checks raises `ValueError("invalid trajectory")` before a number is ever returned.

`out=[0.0]*len(rewards)` creates the answer list, one advantage per step, filled with zeros for now. Unlike Lesson 47, the scan writes into fixed positions instead of appending and reversing: `out[t]=a` puts each advantage exactly where it belongs, so no reversal is needed at the end.

`a=0` sets the running advantage to zero before the loop starts. Here $a$ is the running advantage, initially $A_T = 0$, the advantage "after" the last step, and after each iteration it becomes $A_t$, the advantage at the step just processed. There is no bootstrap value in this function — the scan starts from zero, not from a value estimate — because the residual at the last step already uses $V_T$ through the $\delta$ formula, and the advantage past the end of the trajectory is defined as zero.

`for t in reversed(range(len(rewards)))` walks the step indices backwards, from $T - 1$ down to $0$. Here $t$ is the step index, and the reverse order is forced by the recursion: $A_t$ depends on $A_{t+1}$, and $A_{t+1}$ was computed in the previous iteration.

`m=not done[t]` computes the mask for this step: $1$ when the step is not terminal, $0$ when it is. Here $m$ is the mask, the code's way of writing $(1 - d_t)$. It is computed once and used twice — once in the residual, once in the recursion — which is the whole point of giving it a name: the same mask must cut the future in both places, or the two halves of the formula will disagree.

`delta=rewards[t]+gamma*m*values[t+1]-values[t]` is the TD residual: $\delta_t = r_t + \gamma (1 - d_t) V_{t+1} - V_t$. Here $r_t$ is the reward, $\gamma$ is the discount factor, $m$ is the mask, $V_{t+1}$ is the next value, and $V_t$ is the current value. At a terminal step, $m = 0$ zeroes the next value, so the residual is just the reward minus the current value. Everywhere else, the residual is the reward plus the discounted change in value.

`a=delta+gamma*lam*m*a` is the advantage recursion: $A_t = \delta_t + \gamma \lambda (1 - d_t) A_{t+1}$. Here $\delta_t$ is the surprise just computed, $\gamma \lambda$ is the per-step decay, $m$ is the mask, and $a$ on the right is $A_{t+1}$ while $a$ on the left becomes $A_t$. At a terminal step, $m = 0$ zeroes the carried advantage, so the advantage restarts from this step's surprise alone. Everywhere else, the carried advantage is decayed by $\gamma \lambda$ and added to this step's surprise.

`out[t]=a` records the advantage for this step, and `return out` hands back the list in forward order, so that `out[0]` is $A_0$ and `out[-1]` is $A_{T-1}$.

### Trying it with the worked examples

Run the three cases from Section 3 through the function and check that the answers match your hand computation:

```python
assert abs(gae([1, 2], [.5, 1, 9], [False, True], .9, .5)[0] - 1.85) < 1e-9
assert gae([1, 2], [.5, 1, 9], [False, True], .9, 0)[0] == 1.4
assert gae([1, 2], [.5, 1, 9], [False, True], .9, 1)[0] == 2.3
assert gae([1, 5], [0, 0, 0], [True, True], 1, 1) == [1, 5]
```

The last assertion is worth pausing on: rewards $[1, 5]$, all values zero, both steps terminal, $\gamma = 1$, $\lambda = 1$. Here the values are all zero, so every residual is just its reward: $\delta_0 = 1$, $\delta_1 = 5$. Both steps are terminal, so nothing carries across: $A_1 = 5$, $A_0 = 1$.

The answer $[1, 5]$ says each advantage is exactly its own reward — which is correct, because with zero values there is no expectation to beat, and with terminal masks there is no future to add. These assertions are the contract, written as checks. If your implementation in [exercise.py](exercise.py) passes them, it agrees with the hand computation. Run them with `python scripts/check.py 48-gae --exercise`.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A function that only works when the inputs are clean is a demo. The interesting part of the design is the failure modes, because a training pipeline meets far more confusing trajectories in production than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**The values list is the wrong length.** The most common error in this chapter is passing $T$ values for $T$ rewards. The function needs $T + 1$: one value per step, plus one for the state after the last step, because the residual at the last step needs $V_T$. Here $T$ is the number of steps and $V_T$ is the value of the state after the last step.

Pass only $T$ values and the guard raises `ValueError` — and it should, because without $V_T$ the last residual cannot be computed at all. The test in [test_lab.py](test_lab.py) checks this: `gae([1], [0], [False], 1, 1)` must raise `ValueError`, because one reward needs two values, not one. If your value function returns one value per state and you have $T + 1$ states in a $T$-step trajectory, you already have the right count; if it returns one value per step, you are one short, and the missing one is the value of the state the trajectory ends in.

**A discount factor or a lambda outside $[0, 1]$.** A $\lambda$ of $1.5$ makes the weights $(\gamma \lambda)^k$ grow with $k$ instead of shrinking: a surprise ten steps ahead would count more than the immediate surprise, which reverses the entire meaning of the sum. A $\lambda$ of $-0.5$ makes the weights alternate in sign. The guard requires $0 \leq \gamma \leq 1$ and $0 \leq \lambda \leq 1$, where $\gamma$ is the discount factor and $\lambda$ is the mixing knob, and rejects anything else.

**The terminal mask forgotten.** This is the failure mode that costs real training runs, and Section 3 already measured it. With the mask forgotten on the worked example — done $[\text{False}, \text{False}]$ instead of $[\text{False}, \text{True}]$ — the next-episode value $V_2 = 9$ leaks into the residual: $\delta_1$ becomes $2 + 0.9 \times 9 - 1 = 9.1$ instead of $1$, and $A_0$ becomes $1.4 + 0.45 \times 9.1 = 5.495$ instead of $1.85$.

The code returns $[5.495, 9.1]$, and nothing in the function complains, because the inputs are formally valid: the lengths match, the ranges are fine, and the arithmetic is correct. Only the meaning is wrong. The value $9$ was placed in the tests precisely to catch this: it is large enough that a leaked mask shows up immediately in the answer, and small enough to look plausible if you are not checking.

In a batched collector, the same leak happens whenever episodes are concatenated and the boundary flag is dropped — and the symptom is the same: advantages that are far too large, concentrated at the steps just before episode boundaries.

**Truncation confused with termination, again.** Lesson 47's distinction returns here with a second edge. At a time-limit truncation, the trajectory ends but the episode does not, and the correct treatment needs two separate masks: one for the bootstrap — whether $V_{T}$ should be used in the last residual — and one for the trace — whether the advantage should carry across the boundary.

The teaching code has only one flag, `done`, and it applies the same mask to both the residual and the recursion. That is correct for a true terminal, where both must stop. It is wrong for a truncation, where the bootstrap should continue but the trace must still stop at the batch boundary, because the next episode's surprises belong to the next episode.

A production collector keeps these two masks separate. A teaching note, stated as a rule: use `done = True` for a true terminal, and handle truncation by passing the value estimate as $V_T$ with `done = False` at the last step, while still cutting the trace where the batch ends.

> **Common mistake.** Treating the advantage as a property of the state. It is not. The advantage $A_t$ is a property of the *action* taken at step $t$: it says how much better that action was than the average action in that state. Two different actions in the same state have different advantages, and the value $V_t$ is the same for both. If you find yourself computing one advantage per state and reusing it for every action, you have collapsed the distinction the advantage exists to make.

**The silent danger: a biased value function.** Nothing in this chapter's code checks whether $V$ is right. If the value function systematically overestimates a particular kind of state — say, every state just before a big reward — then every residual in those states is systematically too small, every advantage is systematically too small, and Lesson 49's update will faithfully push the policy away from the actions that lead there.

The clip in Lesson 49 cannot fix a wrong advantage; it can only limit how far one update moves on the basis of it. A broken value function is a training problem, not a clipping problem, and the symptom to watch for is advantages that are consistently one-signed: if nearly every advantage in a batch is positive, the value function is probably underestimating, and if nearly every one is negative, it is probably overestimating.

<a name="chapter-section-6"></a>

## 6. The hard question: why does lambda interpolate bias and variance?

So far we have used $\lambda$. Now let us derive what it does, because the derivation is where the bias–variance trade-off stops looking like folklore.

Expand the recursion. The advantage is $A_t = \delta_t + \gamma \lambda (1 - d_t) A_{t+1}$, where $\delta_t$ is the surprise, $\gamma \lambda$ is the per-step decay, $d_t$ is the terminal mask, and $A_{t+1}$ is the next advantage. Assume no terminal step, so the mask is $1$ everywhere. Unroll it once: $A_t = \delta_t + \gamma \lambda A_{t+1}$. Unroll it again: $A_t = \delta_t + \gamma \lambda \delta_{t+1} + (\gamma \lambda)^2 A_{t+2}$. The pattern is visible after two steps, and it continues to the end of the trajectory:

$$A_t = \sum_{l=0}^{\infty} (\gamma \lambda)^l \delta_{t+l}$$

Here $A_t$ is the advantage at step $t$, $\delta_{t+l}$ is the surprise $l$ steps after $t$, $\gamma$ is the discount factor, $\lambda$ is the mixing knob, and $(\gamma \lambda)^l$ is the weight on a surprise $l$ steps ahead. The advantage is an exponentially weighted sum of surprises, and $\lambda$ sets the decay rate. That is the whole mechanism, in one formula.

Now the two endpoints. With $\lambda = 0$, the weight $(\gamma \lambda)^l$ is $1$ for $l = 0$ and $0$ for every $l > 0$, so the sum collapses to $A_t = \delta_t$. Here $\delta_t$ is the immediate surprise and $A_t$ is the advantage. The advantage is the one-step TD residual: it uses one sampled reward and the value function's guess for everything after.

Its variance is low — only one reward's noise enters — but its bias is whatever bias the value function has, because the guess does all the work.

With $\lambda = 1$, the weight is $\gamma^l$, so the sum is $A_t = \sum_{l=0}^{\infty} \gamma^l \delta_{t+l}$. Here $\delta_{t+l}$ are the future surprises and $\gamma^l$ is the discount. Section 8 proves this telescopes to the discounted return minus the value, $A_t = G_t - V_t$, where $G_t$ is the return from Lesson 47 and $V_t$ is the current value.

The advantage uses every sampled reward and the value function only once, at the start. Its bias is low — the sampled future replaces the guess — but its variance is high, because every future reward's noise enters the sum.

Between the endpoints, $\lambda$ trades one against the other, smoothly. A larger $\lambda$ means more sampled future and less guess: less bias, more variance. A smaller $\lambda$ means more guess and less sampled future: less variance, more bias. There is no universally correct $\lambda$; the right value depends on how good the value function is and how noisy the rewards are.

The original GAE paper (Schulman et al., 2015) reports $\lambda = 0.95$ as a good default for the tasks it studied — a teaching note, not a law: it says the value function was good enough that reaching far into the future was worth the variance, on those tasks.

Watch the trade-off move on fixed numbers. Take the residuals $\delta = [1, 2, 3]$ with $\gamma = 0.9$ and no terminal step, and compute $A_0$ for four values of $\lambda$. The explicit sum is $A_0 = \delta_0 + \gamma \lambda \delta_1 + (\gamma \lambda)^2 \delta_2$, where $\delta_0 = 1$, $\delta_1 = 2$, $\delta_2 = 3$, and $\gamma \lambda$ is the per-step decay:

| $\lambda$ | $\gamma \lambda$ | $A_0 = 1 + \gamma \lambda \cdot 2 + (\gamma \lambda)^2 \cdot 3$ |
|---|---|---|
| $0$ | $0$ | $1$ |
| $0.5$ | $0.45$ | $1 + 0.9 + 0.6075 = 2.5075$ |
| $0.9$ | $0.81$ | $1 + 1.62 + 1.9683 = 4.5883$ |
| $1$ | $0.9$ | $1 + 1.8 + 2.43 = 5.23$ |

Check the $\lambda = 0.5$ row by hand: $\gamma \lambda = 0.45$, so $A_0 = 1 + 0.45 \times 2 + 0.45^2 \times 3 = 1 + 0.9 + 0.2025 \times 3 = 1 + 0.9 + 0.6075 = 2.5075$. The code agrees — running the function on rewards $[1, 2, 3]$ with all values zero, done $[\text{False}, \text{False}, \text{True}]$, $\gamma = 0.9$, returns $[2.5075, 3.35, 3.0]$ for $\lambda = 0.5$, $[4.5883, 4.43, 3.0]$ for $\lambda = 0.9$, and $[5.23, 4.7, 3.0]$ for $\lambda = 1$.

Here the values are all zero, so each residual is just its reward, and the advantage is the weighted sum of the rewards. The $\lambda = 0.5$ row matches the editorial notes exactly: $A_2 = 3$, $A_1 = 2 + 0.45 \times 3 = 3.35$, $A_0 = 1 + 0.45 \times 3.35 = 2.5075$.

> **Key idea.** $\lambda$ is a dial between trusting the value function and trusting the sampled future. $\lambda = 0$ trusts the guess completely; $\lambda = 1$ trusts the data completely. The right setting depends on which one is more wrong on your task, and the only way to know is to measure — Section 12's experiment is designed for exactly that.

![Balance scale weighing the value guess against the sampled reward road](../../docs/diagrams/textbook/48-bias-variance-scale.svg)

**Figure 48.3.** λ is a dial between the value guess (tight cloud: biased, low variance) and the sampled rewards (spread cloud: unbiased, high variance); λ = 0 trusts the guess, λ = 1 trusts the data.

<a name="chapter-section-7"></a>

## 7. From code to numbers

The knob is $\lambda$, so let us turn it and watch the numbers move. Fix the worked example — rewards $[1, 2]$, values $[0.5, 1, 9]$, done $[\text{False}, \text{True}]$, $\gamma = 0.9$ — and sweep $\lambda$ across its full range. Every value below is the actual output of the code, not a sketch.

| $\lambda$ | $A_0$ | $A_1$ | What changed |
|---|---|---|---|
| $0$ | $1.4$ | $1$ | Only the immediate surprise counts |
| $0.5$ | $1.85$ | $1$ | Half the next surprise is added |
| $1$ | $2.3$ | $1$ | The full discounted future is added |

Check the $\lambda = 1$ row by hand: $A_1 = 1$, and $A_0 = 1.4 + 0.9 \times 1 \times 1 = 2.3$. The code returns $[1.4, 1.0]$, $[1.85, 1.0]$, and $[2.3, 1.0]$ for $\lambda = 0$, $0.5$, and $1$.

Read the table and notice three things.

First, $A_1$ never changes. The last step has no future inside the trajectory, and the terminal mask cuts off everything after it, so $A_1 = \delta_1 = 1$ for every $\lambda$. The knob only matters for steps that have a future. That is the check to run first whenever a sweep looks wrong: if the last advantage moves when you change $\lambda$, something else is broken.

Second, the growth of $A_0$ is linear in the weight, not in $\lambda$ itself. From $\lambda = 0$ to $\lambda = 0.5$, $A_0$ grows from $1.4$ to $1.85$ — an increase of $0.45$, which is exactly $\gamma \lambda A_1 = 0.45 \times 1$. From $\lambda = 0.5$ to $\lambda = 1$, it grows from $1.85$ to $2.3$ — another $0.45$.

The advantage is the immediate surprise plus a weight times the future, and the weight is $\gamma \lambda$. On this short example the relationship is a straight line, because there is only one future surprise to add. On a longer trajectory the higher powers $(\gamma \lambda)^2$, $(\gamma \lambda)^3$ enter, and the curve bends — Section 6's table showed exactly that bend, with $A_0$ growing from $1$ to $2.5075$ to $4.5883$ to $5.23$ as $\lambda$ went from $0$ to $0.5$ to $0.9$ to $1$.

Third, compare the $\lambda = 1$ value with the return. The discounted return from step 0 is $G_0 = 1 + 0.9 \times 2 = 2.8$, because step 1 is terminal, so the return stops there. Subtract the value: $G_0 - V_0 = 2.8 - 0.5 = 2.3$, which is exactly $A_0$ with $\lambda = 1$.

And at step 1: $G_1 = 2$, $V_1 = 1$, so $G_1 - V_1 = 1$, which is exactly $A_1$. The identity $A_t = G_t - V_t$ holds at both steps. Section 8 proves it in general; here it is a number you can check.

One more sweep, on the discount factor itself, to show that $\gamma$ and $\lambda$ are separate knobs. Fix $\lambda = 0.5$ on the worked example and vary $\gamma$: with $\gamma = 0$, the residuals are $\delta_0 = 1 - 0.5 = 0.5$ and $\delta_1 = 2 - 1 = 1$, and the advantages are $[0.5, 1]$, because the carried weight $\gamma \lambda = 0$ kills the future entirely.

With $\gamma = 0.9$, the advantages are $[1.85, 1]$. The code agrees: `gae([1, 2], [.5, 1, 9], [False, True], 0, .5)` returns $[0.5, 1.0]$. Two knobs, two effects: $\gamma$ discounts the future, $\lambda$ decides how much of it to use.

<a name="chapter-section-8"></a>

## 8. The mathematics of telescoping

Everything so far has been about one short trajectory. Now step back and prove the identity the numbers keep suggesting: with $\lambda = 1$, the advantage is the discounted return minus the value. The proof is a telescoping sum, and it is worth seeing once, slowly, because it is the reason GAE is a generalization rather than a new idea.

Start with the residual, $\delta_t = r_t + \gamma V_{t+1} - V_t$, where $r_t$ is the reward, $\gamma$ is the discount factor, $V_{t+1}$ is the next value, and $V_t$ is the current value. Assume no terminal step, so the mask is $1$ everywhere. With $\lambda = 1$, the advantage is the discounted sum of residuals:

$$A_t = \sum_{l=0}^{\infty} \gamma^l \delta_{t+l}$$

Write out the first three terms, expanding each residual:

$$A_t = (r_t + \gamma V_{t+1} - V_t) + \gamma (r_{t+1} + \gamma V_{t+2} - V_{t+1}) + \gamma^2 (r_{t+2} + \gamma V_{t+3} - V_{t+2}) + \cdots$$

Now collect the value terms. The term $\gamma V_{t+1}$ from the first residual cancels the term $-\gamma V_{t+1}$ from the second residual: they are equal and opposite. The term $\gamma^2 V_{t+2}$ from the second cancels $-\gamma^2 V_{t+2}$ from the third. Every intermediate value appears twice, once positive and once negative, and cancels. This is the telescoping: the sum collapses like a folding telescope, leaving only the first term and the tail. What remains is:

$$A_t = \sum_{l=0}^{\infty} \gamma^l r_{t+l} - V_t + \lim_{l \to \infty} \gamma^l V_{t+l}$$

Here $\sum_{l=0}^{\infty} \gamma^l r_{t+l}$ is the discounted return $G_t$ from Lesson 47, $V_t$ is the current value, and the limit term is the discounted value infinitely far in the future. With $\gamma < 1$ and bounded values, that limit is zero: the discount kills it. So the identity is:

$$A_t = G_t - V_t \quad (\lambda = 1)$$

Here $A_t$ is the advantage, $G_t$ is the discounted return, and $V_t$ is the value. The advantage with $\lambda = 1$ is exactly how much better the sampled future turned out than the value function expected. Check it on the worked example, as Section 7 did: $G_0 = 2.8$, $V_0 = 0.5$, so $A_0 = 2.3$, matching the code.

The same telescoping argument explains the intermediate values of $\lambda$. With $\lambda < 1$, the weights are $(\gamma \lambda)^l$ instead of $\gamma^l$, and the cancellation is partial: each intermediate value survives multiplied by $(1 - \lambda)$, so the advantage becomes a mixture of the return-minus-value and the one-step residual. The general form is a weighted average of $n$-step returns minus the value, with weights $(1 - \lambda) \lambda^{n-1}$ on the $n$-step return — the standard textbook statement of GAE, and the reason it is called "generalized": one formula, and $\lambda$ selects the mixture.

There is one more identity worth carrying out of this section, because it is the check you will actually run. The residual recursion and the explicit sum compute the same numbers — the recursion and the sum are the same object, as in Lesson 47 — and the telescoping identity gives a third way to check them: compute the return with Lesson 47's function, subtract the value, and compare against $\lambda = 1$.

On the worked example: Lesson 47's function gives $G = [2.8, 2]$ for rewards $[1, 2]$ with $\gamma = 0.9$ and no bootstrap past the terminal step, and subtracting $V = [0.5, 1]$ gives $[2.3, 1]$, which is exactly what this chapter's function returns for $\lambda = 1$. Three computations, one answer. When they disagree, one of them has a mask wrong.

![Value signposts V0 to V3 with cancelling arrow pairs, leaving V0 and the rewards](../../docs/diagrams/textbook/48-telescoping.svg)

**Figure 48.4.** Every intermediate value appears once positive and once negative and cancels, leaving only V0 and the rewards: at λ = 1, advantage = return − value (A = G − V).

<a name="chapter-section-9"></a>

## 9. The cost of a wrong value function

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what happens when the value function — the guess the whole method leans on — is wrong, and how the cost of that error depends on $\lambda$.

Start with the bias. Suppose the value function overestimates every state by the same amount $e$: $V_t = V_t^* + e$, where $V_t^*$ is the true value and $e$ is the error. Then the residual is $\delta_t = r_t + \gamma (V_{t+1}^* + e) - (V_t^* + e) = \delta_t^* + (\gamma - 1) e$, where $\delta_t^*$ is the true residual.

Here $e$ is the overestimation and $\gamma$ is the discount factor. With $\gamma = 0.9$, the residual error is $-0.1 e$: a constant overestimation shrinks every residual slightly, because the next state's overestimation is discounted while the current state's is not. That is a small effect, and it mostly cancels.

But now suppose the error is not constant: the value function overestimates one state by $e$ and the next by nothing. Then the residual at the first step is off by $-e$, and the residual at the next step is off by $+\gamma e$. The errors do not cancel; they move between steps, and the advantage — which sums the residuals — inherits them with weights $(\gamma \lambda)^l$.

A short $\lambda$ confines the damage to nearby steps. A long $\lambda$ spreads it across the trajectory.

Now the variance. The advantage with $\lambda = 1$ sums every future reward, so its variance grows with the horizon: each additional reward adds its own noise, discounted by $\gamma^l$ but still present. The advantage with $\lambda = 0$ uses one reward and the value function, so its variance is the variance of one reward plus the variance of the value estimate.

The trade-off from Section 6 is quantitative, not just qualitative: variance grows with the effective number of residuals summed, which is about $\frac{1}{1 - \gamma \lambda}$ steps, and bias shrinks with the same quantity. With $\gamma = 0.9$ and $\lambda = 0.5$, the effective count is $\frac{1}{1 - 0.45} \approx 1.8$ residuals.

With $\lambda = 0.95$, it is $\frac{1}{1 - 0.855} \approx 6.9$ residuals. With $\lambda = 1$, it is $\frac{1}{1 - 0.9} = 10$ residuals. The knob does not just change the answer; it changes how many noisy quantities the answer depends on.

The computation itself is cheap, and it is worth stating: the backward scan is $O(T)$ time and $O(T)$ memory, one residual and one multiply-add per step, exactly like Lesson 47's return scan. The cost of GAE is not in the scan. It is in the value function: training it, storing it, and calling it once per state.

And there is one more cost, paid in production rather than in this chapter: advantage normalization. Most PPO implementations standardize the advantages in each batch — subtract the mean, divide by the standard deviation — before using them, so that the update size does not depend on the reward scale.

Here the mean and standard deviation are computed over the batch, and the normalized advantage is $\hat{A}_t = \frac{A_t - \mu}{\sigma}$, where $\mu$ is the batch mean and $\sigma$ is the batch standard deviation. This chapter's function does not normalize, because normalization is a batch-level operation, not a per-trajectory one.

But if you wire these advantages into a real update without normalizing, a task with large rewards will take enormous steps and a task with small rewards will take tiny ones.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a mechanism that looks like a pure computation — the telescoping sum, the backward scan — turns out to depend on a guess, and the guess has a cost that the computation cannot see. That is what advantage estimation is: the arithmetic is exact, and the uncertainty lives entirely in the value function.

<a name="chapter-section-10"></a>

## 10. GAE, Monte Carlo, and TD(0)

Three ways to estimate an advantage sit on the same spectrum, and choosing between them is easier once you have seen the $\lambda$ knob working. They differ in one thing: how many surprises they add up before trusting the value function.

A **Monte Carlo advantage** is the $\lambda = 1$ endpoint: $A_t = G_t - V_t$, where $G_t$ is the discounted return from Lesson 47 and $V_t$ is the current value. It samples the whole future and guesses nothing after the current state. Its strength is low bias: the sampled future replaces the value function everywhere except the starting point.

Its weakness is high variance and delay: it needs the whole episode, and every future reward's noise enters the sum. Use it when episodes are short and rewards are reliable — it is the ground truth everything else approximates.

A **TD(0) advantage** is the $\lambda = 0$ endpoint: $A_t = \delta_t = r_t + \gamma V_{t+1} - V_t$, where $r_t$ is the reward, $\gamma$ is the discount factor, $V_{t+1}$ is the next value, and $V_t$ is the current value. It samples one reward and guesses the rest. Its strength is low variance and immediacy: it is available after a single step, and only one reward's noise enters.

Its weakness is bias: if the value function is wrong, the advantage is wrong by the full error, with no sampled future to correct it. Use it when the value function is good and the rewards are noisy — or when learning cannot wait for the episode to end.

**GAE** is the middle: $A_t = \sum_{l=0}^{\infty} (\gamma \lambda)^l \delta_{t+l}$, where $\delta_{t+l}$ are the future surprises and $(\gamma \lambda)^l$ are the decaying weights. A larger $\lambda$ moves towards Monte Carlo; a smaller $\lambda$ moves towards TD(0). The original paper's default of $\lambda = 0.95$ sits close to the Monte Carlo end, which says something about the tasks it studied: their value functions were good enough that reaching far into the future was worth the variance.

There is a fourth option worth naming, for when there is no value function at all: the **reward-to-go baseline**. Instead of subtracting a learned value $V_t$, subtract the average return of the batch. It removes the need for a value network entirely, and it is the idea behind Lesson 51's group-relative advantages.

Its weakness is that a batch average is a crude baseline: it does not know which states are good and which are bad, so the advantages it produces are noisier than GAE's. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with GAE and $\lambda = 0.95$ when you have a value function. Drop to $\lambda = 0$ when the value function is good and the rewards are noisy. Raise to $\lambda = 1$ when episodes are short and the value function is the weakest link. If you have no value function at all, use a batch baseline — and accept that the advantages will be noisier.

The common failure is the reverse: tuning $\lambda$ up and down while the value function is broken, and concluding that "GAE doesn't work" when the advantage was never the problem. If the advantages are consistently one-signed, fix the value function first. The knob cannot fix a broken guess.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real training runs.

> **Misunderstanding 1 — " $\lambda = 1$ is always best, because it is unbiased."** No. $\lambda = 1$ has the lowest bias and the highest variance. On a long, noisy trajectory, the variance dominates: the advantage sums a hundred noisy rewards, and the update chases noise. The right $\lambda$ depends on the noise and on the value function, and on most tasks it is below $1$.

> **Misunderstanding 2 — "The advantage is the return."** No. The advantage is the return *minus the value*: $A_t = G_t - V_t$ at $\lambda = 1$, and a weighted sum of surprises in general. The return says how good the future was. The advantage says how much better it was than expected. Training on returns instead of advantages pushes up the probability of every action in a good trajectory, including the bad ones. The baseline is the whole point.

> **Misunderstanding 3 — "The values list has one entry per step."** No. It has one entry per step, plus one more for the state after the last step. A $T$-step trajectory needs $T + 1$ values, because the residual at the last step needs $V_T$. The guard clause enforces this, and the test checks it — but the error message will not tell you *why* you are one short, so remember the reason.

> **Misunderstanding 4 — "GAE fixes a bad value function."** No. GAE *limits the damage* of a bad value function by mixing in sampled rewards, and $\lambda = 1$ removes the value function from everywhere except the starting point. But the starting point remains: $A_t = G_t - V_t$ still subtracts $V_t$, and a biased $V_t$ biases every advantage. A broken value function is a training problem, not a $\lambda$ problem.

> **Misunderstanding 5 — "The TD residual uses the next value even at a terminal step."** No. At a terminal step the next state's value belongs to the next episode, and the mask zeroes it: $\delta_t = r_t - V_t$. Forgetting the mask on the worked example turns $\delta_1 = 1$ into $9.1$ and $A_0 = 1.85$ into $5.495$ — Section 3 measured it, and Section 5 named it the most expensive silent bug in the chapter.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing an advantage by hand before trusting code.

### Q1 · Beginner: compute the residuals and the advantages

**Question.** Rewards $[1, 2]$, values $[0.5, 1, 9]$, done $[\text{False}, \text{True}]$, $\gamma = 0.9$, $\lambda = 0.5$. Compute $\delta_0$, $\delta_1$, $A_0$, and $A_1$. Here $\gamma = 0.9$ is the discount factor and $\lambda = 0.5$ is the mixing knob.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Start with the residuals. At step 1, the mask is terminal, so $\delta_1 = 2 + 0.9 \times 0 \times 9 - 1 = 1$. At step 0, the mask is not terminal, so $\delta_0 = 1 + 0.9 \times 1 \times 1 - 0.5 = 1.4$. Then the advantages, backwards: $A_1 = \delta_1 = 1$, and $A_0 = \delta_0 + \gamma \lambda A_1 = 1.4 + 0.45 \times 1 = 1.85$.

**Answer.** $\delta = [1.4, 1]$, $A = [1.85, 1]$.

**What this teaches.** The residual is the surprise at one step; the advantage is the weighted sum of surprises from that step onwards. The value $9$ never enters, because the terminal mask zeroes it — and if you let it in, $\delta_1$ becomes $9.1$ and the whole answer changes.

</details>

### Q2 · Calculation: the lambda endpoints

**Question.** On the same numbers — rewards $[1, 2]$, values $[0.5, 1, 9]$, done $[\text{False}, \text{True}]$, $\gamma = 0.9$ — compute the advantages for $\lambda = 0$ and $\lambda = 1$, and verify the $\lambda = 1$ answer against the return minus the value. Here $\gamma = 0.9$ is the discount factor and $\lambda$ is the mixing knob.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** With $\lambda = 0$, each advantage is its own residual: $A_1 = 1$, $A_0 = \delta_0 = 1.4$. With $\lambda = 1$, the carried weight is $\gamma = 0.9$: $A_1 = 1$, $A_0 = 1.4 + 0.9 \times 1 = 2.3$. Verify against the return: the discounted return from step 0 is $G_0 = 1 + 0.9 \times 2 = 2.8$, because step 1 is terminal, so the return stops there.

Subtract the value: $G_0 - V_0 = 2.8 - 0.5 = 2.3$, which matches $A_0$. At step 1: $G_1 = 2$, $V_1 = 1$, so $G_1 - V_1 = 1$, which matches $A_1$.

**Answer.** $\lambda = 0$: $[1.4, 1]$. $\lambda = 1$: $[2.3, 1]$, and $G - V = [2.3, 1]$.

**What this teaches.** The two endpoints are the one-step guess and the full sampled future, and the telescoping identity $A_t = G_t - V_t$ at $\lambda = 1$ is a check you can run on any example. When the recursion and the return-minus-value disagree, one of them has a mask wrong.

</details>

### Q3 · Coding: implement and test GAE

**Question.** Implement `gae(rewards, values, done, gamma, lam)` and add tests for the worked example, the all-terminal case, and one invalid input.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): validate the inputs, scan backwards computing $\delta_t$ and accumulating $a = \delta_t + \gamma \lambda (1 - d_t) a$, write each advantage into its position. The tests in [test_lab.py](test_lab.py) check the worked example — `gae([1, 2], [.5, 1, 9], [False, True], .9, .5)` is approximately $[1.85, 1]$ and `gae([1, 2], [.5, 1, 9], [False, True], .9, 0)[0]` is approximately $1.4$ — the all-terminal case `gae([1, 5], [0, 0, 0], [True, True], 1, 1) == [1, 5]`, and one invalid input: `gae([1], [0], [False], 1, 1)` must raise `ValueError`, because one reward needs two values, not one. Add a second invalid-input test of your own:

```python
def test_invalid_lambda(self):
    with self.assertRaises(ValueError):
        gae([1], [0, 0], [False], 0.9, 1.5)
```

**What this teaches.** The guard clause is part of the contract, not decoration. A test that only checks correct values cannot catch an implementation that silently accepts $\lambda = 1.5$ and lets the weights grow with distance. Negative tests — tests that something *must* fail — are how you prove the guard works.

</details>

### Q4 · Intermediate: the forgotten mask

**Question.** On the worked example — rewards $[1, 2]$, values $[0.5, 1, 9]$, $\gamma = 0.9$, $\lambda = 0.5$ — compute the advantages twice: once with the correct done mask $[\text{False}, \text{True}]$, and once with the mask forgotten, $[\text{False}, \text{False}]$. Explain the difference. Here $\gamma = 0.9$ is the discount factor and $\lambda = 0.5$ is the mixing knob.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** With the correct mask, the answer is $[1.85, 1]$: $\delta_1 = 1$, $\delta_0 = 1.4$, $A_0 = 1.4 + 0.45 \times 1 = 1.85$. With the mask forgotten, the next-episode value leaks in: $\delta_1 = 2 + 0.9 \times 9 - 1 = 9.1$, and $A_1 = 9.1$; then $A_0 = 1.4 + 0.45 \times 9.1 = 1.4 + 4.095 = 5.495$. The answer is $[5.495, 9.1]$. Verify with code: `gae([1, 2], [.5, 1, 9], [False, False], .9, .5)` returns $[5.495, 9.1]$.

**Answer.** Correct mask: $[1.85, 1]$. Forgotten mask: $[5.495, 9.1]$.

**What this teaches.** One wrong flag inflates the advantages fivefold, and nothing in the function complains, because the inputs are formally valid. The value $9$ in the tests is there to catch exactly this: it is large enough that a leaked mask shows up immediately, and the symptom — advantages far too large, concentrated just before episode boundaries — is the first thing to check in a batched collector.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that a $\lambda$ value is well chosen for a task, rather than merely conventional?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a seeded environment with a known true value function — a small chain where the true values are computed by hand is enough — and a noisy value estimator built by adding controlled noise to the true values. For each candidate $\lambda$ in $\{0, 0.5, 0.9, 0.95, 1.0\}$, compute the advantages on a fixed set of recorded trajectories with the reference implementation, and record three things: the bias, measured as the mean difference between the estimated advantage and the true advantage $G_t - V_t^*$; the variance, measured as the spread of the estimated advantage across repeated trajectories with the same start; and the mean squared error, which combines the two.

Then repeat with a larger noise level in the value estimator. The bias should fall as $\lambda$ rises and the variance should rise, and the mean squared error should have a minimum somewhere in between — that minimum is the well-chosen $\lambda$ for that noise level. Report the bias, the variance, and the mean squared error together for every $\lambda$ and every noise level.

**Limits.** A toy chain establishes mechanism behaviour, not production performance. It has a known true value function, a controlled noise level, and no policy learning, so the advantages are never used to update anything. A real task has an unknown true value function, a value estimator whose error is correlated across states rather than independent noise, and a policy that changes as training proceeds, which changes the trajectories the advantages are computed on.

State these limits in the report, alongside the results, and do not present toy numbers as evidence about a production task.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

An advantage is a judgement of one action, built from TD residuals: $\delta_t = r_t + \gamma (1 - d_t) V_{t+1} - V_t$, where $r_t$ is the reward, $\gamma$ is the discount factor, $d_t$ is the terminal mask, and $V_{t+1}$ and $V_t$ are the next and current values. The residuals are combined with exponentially decaying weights, $A_t = \sum_{l=0}^{\infty} (\gamma \lambda)^l \delta_{t+l}$, where $\lambda$ is the knob that sets how far into the future the judgement reaches. $\lambda = 0$ trusts the value function completely and $\lambda = 1$ trusts the sampled future completely, and the telescoping identity $A_t = G_t - V_t$ at $\lambda = 1$ ties the advantage back to Lesson 47's return.

The terminal mask must cut the future in both the residual and the recursion, or the next episode's value leaks in — Section 3 measured the leak at fivefold. The computation is a $O(T)$ backward scan, and the real cost is the value function: its bias becomes the advantage's bias, and its quality decides where $\lambda$ should sit.

And the advantage is the input to Lesson 49's clipped objective, not an end in itself — it says which direction to move, and the objective decides how far.

**Self-check.** Can you compute $[1.85, 1]$ by hand from $[1, 2]$, $[0.5, 1, 9]$, $[\text{False}, \text{True}]$, $\gamma = 0.9$, $\lambda = 0.5$, without looking at the table? Can you derive $A_0 = 2.5075$ from $\delta = [1, 2, 3]$ with $\gamma \lambda = 0.45$, and explain why $\lambda = 1$ gives $5.23$? Can you prove the telescoping identity $A_t = G_t - V_t$ for $\lambda = 1$, and say exactly which terms cancel?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 48-gae --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into a layered experiment sweeping $\lambda$ against a noisy value estimator. Lesson 49 takes these advantages and turns them into a policy update — the clipped surrogate objective, and the sign flip that decides which end of the clip binds.
