# Discounted returns: how much is tomorrow's reward worth today?

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 18, especially sampling (Lesson 18)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have computed a discounted return by hand and in code, and you will know exactly what a terminal flag does to it. Second pass: Sections 5–9, then run the comparison in the extension design in Section 12 and change one variable at a time.

The mathematics in Sections 6 and 8 is the reason the code in Section 4 scans backwards. Read them in that order and the reverse loop will feel earned rather than arbitrary.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a discount](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the returns](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why discount at all?](#chapter-section-6)
- [7. From code to numbers](#chapter-section-7)
- [8. The mathematics of the discounted sum](#chapter-section-8)
- [9. The cost of computing returns the obvious way](#chapter-section-9)
- [10. Returns, TD targets, and n-step targets](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a discount

An episode ends with a reward of 2; the next episode starts with 9. Should the return of the first episode include any of the 9?

![Three-panel example: Next episode reward — Next step: 9 — It belongs to a different episode / This step is terminal — Reward 2, done = true — The future term is masked out / Return at this step — G = 2 — Adjacent records don't share a return](../../docs/diagrams/textbook/47-mobile-example.svg)
**Figure 47.1.** Adjacent records don't share a return.

Imagine you run a small delivery robot in a warehouse. It picks up a parcel, carries it across the floor, and drops it at the right shelf. Every time it does something useful, it gets a small reward: a point for picking up the parcel, a point for each metre it moves in the right direction, ten points for a correct delivery.

At the end of a shift, you want to know how well it did — not just how many points it collected in total, but how well each individual decision turned out.

That last part is the hard one. Suppose the robot made a wrong turn at the start of a trip and still delivered the parcel, ten minutes late. The delivery earned ten points, but the wrong turn cost time. Was the wrong turn a good decision or a bad one? You cannot answer that by looking at the wrong turn alone. You have to look at everything that happened after it: the wasted minutes, the late delivery, the points that were lost along the way.

So you add up the future. Starting from the wrong turn, you sum every reward that followed it: the small rewards for moving, the big reward for delivering. That sum is the **return** of the wrong turn. It is the only honest score for a decision whose consequences unfold over time.

But now a second problem appears. The sum treats a reward ten steps away as equal to a reward right now. Is that right? A point earned now is certain — the robot already has it. A point ten steps away is a promise: the robot might drop the parcel, the battery might die, the shift might end.

And even if nothing goes wrong, a reward far in the future is worth less to a decision being made now, because the decision-maker cannot spend it yet and cannot be sure it will arrive.

The standard fix is to discount the future. Each step into the future, a reward is worth a little less: multiply it by a number slightly below one, again and again, once per step. A reward one step away keeps most of its value. A reward fifty steps away keeps almost none.

The discount factor is the knob that sets how fast the future fades, and this chapter is about that knob, the sum it produces, and the two edge cases — the end of an episode and the end of a truncated rollout — where the sum has to stop or be completed by a guess.

> **Key idea.** A return is the discounted sum of everything that happens after a decision. The discount says the near future matters more than the far future, and the terminal flag says where the future ends. If you remember one sentence from this chapter, remember that one.

The mechanism that computes it is one short function, and it fits in nine lines. But those nine lines hide three mistakes that confuse almost everyone the first time they meet them: confusing a reward with a return, confusing a true terminal state with a time-limit truncation, and computing the sum forwards instead of backwards. That is the whole chapter, stated in advance.

![A delivery robot on a winding path with three reward coins shrinking with distance and a stop flag at the end](../../docs/diagrams/textbook/47-shrinking-coins.svg)

**Figure 47.2.** A reward right next to the robot is worth its full value; further away it shrinks with distance, and the episode ends at the flag. A return is the discounted sum of everything that happens after a decision.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the reverse loop in Section 4 will look like a trick.

### reward

A reward, written $r_t$, is the number the environment hands out at step $t$. Here $r$ is the reward, $t$ is the time step, and $r_t$ is the reward received at that step. A reward is immediate and local: it says how good one step was, and nothing about the steps that follow.

### return

A return, written $G_t$, is the discounted sum of all rewards from step $t$ onwards. Here $G$ is the return, $t$ is the time step, and $G_t$ is the total future value of being at step $t$. A return is delayed and global: it says how good a decision was, counting everything that happened after it.

### discount factor

The discount factor, written $\gamma$ (gamma), is a number between $0$ and $1$ that shrinks each future reward by one more factor of $\gamma$ per step. Here $\gamma$ is the discount factor, and a reward $k$ steps in the future is multiplied by $\gamma^k$. With $\gamma = 0.9$, a reward one step away keeps $90\%$ of its value, a reward two steps away keeps $81\%$, and a reward ten steps away keeps about $35\%$.

With $\gamma = 0$, only the immediate reward counts. With $\gamma = 1$, the future is not discounted at all.

### terminal mask

A terminal mask, written $d_t$ (for "done"), is $1$ when step $t$ ends the episode and $0$ otherwise. Here $d_t$ is the mask at step $t$, and the factor $(1 - d_t)$ is $0$ at a terminal step and $1$ everywhere else. Multiplying by $(1 - d_t)$ cuts the future off exactly at the end of an episode, so no reward from the next episode can leak into this one.

### bootstrap value

A bootstrap value, written here as the starting value of the backward scan, is an estimate of the return from the step after the last one in the trajectory. Here the bootstrap is a stand-in for a future the trajectory does not contain. It is used when a rollout was cut short by a time limit rather than by a real ending: the value function guesses what the missing future would have been worth.

When the episode genuinely ended, the bootstrap must be $0$, because there is no future to guess about.

Notice what is missing from these definitions. There is no value network, no policy, no advantage, no training loop. That is deliberate. This chapter isolates one component — the discounted return — and studies it until it is boring. Lessons 48 and 49 build on it: Lesson 48 turns returns into advantages, and Lesson 49 turns advantages into a policy update. But the return itself is just a sum, and a sum deserves to be understood on its own.

One more distinction, because it prevents the most expensive confusion in this chapter: a **reward** is what the environment gives you at one step, and a **return** is what a decision is worth counting all future steps. A large reward at step $t$ does not mean step $t$ was a good decision — the return might be small if the reward was followed by disaster.

And a small reward does not mean a bad decision — the return might be large if it set up a big payoff later. Training uses returns, not rewards, precisely because decisions are judged by their consequences.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us compute the returns by hand for the example in the tests. Take rewards $[1, 2, 3]$, a done mask of $[\text{False}, \text{True}, \text{False}]$, a discount factor of $\gamma = 0.5$, and a bootstrap value of $4$. Here $[1, 2, 3]$ are the rewards at steps $0$, $1$, and $2$; $[\text{False}, \text{True}, \text{False}]$ says step $1$ ends an episode and the other steps do not; $\gamma = 0.5$ means each step into the future halves the value; and $4$ is the bootstrap value, the guessed worth of whatever would have followed step $2$.

The rule, applied backwards, is $G_t = r_t + \gamma (1 - d_t) G_{t+1}$. Here $G_t$ is the return at step $t$, $r_t$ is the reward at step $t$, $\gamma$ is the discount factor, $d_t$ is the terminal mask at step $t$, and $G_{t+1}$ is the return at the next step. Start from the end, where $G_3$ is the bootstrap value $4$, and walk backwards one step at a time.

**Step 2 — the last reward.** The reward is $r_2 = 3$, the mask is $d_2 = \text{False}$, so $(1 - d_2) = 1$, and the next return is the bootstrap $G_3 = 4$. Plugging in: $G_2 = 3 + 0.5 \times 1 \times 4 = 3 + 2 = 5$. The last step is worth $5$: its own reward of $3$, plus half of the bootstrapped future of $4$.

**Step 1 — the terminal step.** The reward is $r_1 = 2$, the mask is $d_1 = \text{True}$, so $(1 - d_1) = 0$, and the next return $G_2 = 5$ is multiplied by zero. Plugging in: $G_1 = 2 + 0.5 \times 0 \times 5 = 2 + 0 = 2$. The terminal step is worth exactly its own reward, $2$. The future is cut off — not because the future is worthless, but because this episode ended and the next episode's rewards belong to the next episode.

**Step 0 — the first reward.** The reward is $r_0 = 1$, the mask is $d_0 = \text{False}$, so $(1 - d_0) = 1$, and the next return is $G_1 = 2$. Plugging in: $G_0 = 1 + 0.5 \times 1 \times 2 = 1 + 1 = 2$. The first step is worth $2$: its own reward of $1$, plus half of the $2$ that followed it.

The answer is $[2, 2, 5]$. Check it against the code:

```python
returns([1, 2, 3], [False, True, False], .5, 4)  # [2.0, 2.0, 5.0]
```

| Step | $r_t$ | $d_t$ | $(1 - d_t)$ | Next $G_{t+1}$ | $G_t = r_t + \gamma (1 - d_t) G_{t+1}$ |
|---|---|---|---|---|---|
| 2 | 3 | False | 1 | 4 (bootstrap) | $3 + 0.5 \times 1 \times 4 = 5$ |
| 1 | 2 | True | 0 | 5 | $2 + 0.5 \times 0 \times 5 = 2$ |
| 0 | 1 | False | 1 | 2 | $1 + 0.5 \times 1 \times 2 = 2$ |

Three things in this table deserve attention.

First, **the terminal step resets the future, but the bootstrap survives past it — in the wrong direction**. Look at step 2: it sits after the terminal step, yet its return $G_2 = 5$ includes the bootstrap value $4$. That is correct only if step 2 belongs to a new episode that was truncated: the bootstrap is a guess about that new episode's continuation.

If instead the whole trajectory were one episode that ended at step 1, then step 2 would not exist at all, and the bootstrap would be meaningless. The mask does not erase the bootstrap; it erases the future *across* the boundary. Section 5 returns to this, because it is the easiest way to contaminate a training batch.

Second, **the bootstrap value matters exactly as much as the arithmetic says, no more**. Change the bootstrap from $4$ to $0$ and the answer becomes $[2, 2, 3]$: step 2 is $3 + 0.5 \times 0 = 3$, and steps 0 and 1 are unchanged, because the terminal mask at step 1 blocks the bootstrap from reaching them. That is the point of the mask: a wrong bootstrap can only corrupt the steps after the last terminal flag, never the steps before it.

Third, notice what does not happen. Nobody sums forwards. Nobody computes $G_0$ first. The computation starts at the end because $G_t$ depends on $G_{t+1}$, and $G_{t+1}$ is only known once the later steps are done. The reverse scan is not a stylistic choice. It is forced by the definition.

Now a second worked example, the one from the editorial notes, with no terminal and no bootstrap. Rewards $[1, 0, 2]$, done $[\text{False}, \text{False}, \text{False}]$, $\gamma = 0.5$, bootstrap $0$. Working backwards: $G_2 = 2 + 0.5 \times 1 \times 0 = 2$; $G_1 = 0 + 0.5 \times 1 \times 2 = 1$; $G_0 = 1 + 0.5 \times 1 \times 1 = 1.5$. The answer is $[1.5, 1, 2]$, and the code agrees:

```python
returns([1, 0, 2], [False, False, False], .5, 0)  # [1.5, 1.0, 2.0]
```

Read the first number as a story: the first step earned only $1$, but it set up a $2$ two steps later, and half of that $2$ — discounted once for the step in between, and again? No: $G_0 = 1 + 0.5 \times G_1$ and $G_1 = 0 + 0.5 \times 2$, so the $2$ arrives at step 0 multiplied by $0.5^2 = 0.25$, contributing $0.5$.

The return $1.5$ is $1$ of immediate reward plus $0.5$ of discounted future reward. Every step back multiplies by one more $\gamma$, and that is the whole meaning of discounting.

<a name="chapter-section-4"></a>

## 4. Building the returns

Here is the complete teaching implementation. It is nine lines long, and you should read every one of them, because there is nothing else hiding behind it — no training loop, no value network, no hidden state.

```python
def returns(rewards, done, gamma, bootstrap=0):
    if len(rewards)!=len(done) or not 0<=gamma<=1:
        raise ValueError("invalid trajectory")
    out=[]
    g=bootstrap
    for r,d in zip(reversed(rewards),reversed(done)):
        g=r+gamma*(not d)*g
        out.append(g)
    return out[::-1]
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause checks the inputs before any arithmetic happens. `len(rewards)!=len(done)` rejects a trajectory where the rewards and the done flags do not line up: every step needs exactly one reward and exactly one flag, and a mismatch means the caller built the trajectory wrong. `not 0<=gamma<=1` rejects a discount factor outside $[0, 1]$: here $\gamma$ is the discount factor, and $\gamma < 0$ would make the future alternate in sign, while $\gamma > 1$ would make the future grow without bound. Anything failing these checks raises `ValueError("invalid trajectory")` before a number is ever returned.

`out=[]` creates the answer list. It will be filled backwards — last step first — and reversed at the end. The reversal is the price of scanning backwards, and it is cheap: one pass, linear time.

`g=bootstrap` sets the running return to the bootstrap value before the loop starts. Here $g$ is the running return, initially the bootstrap, and after each iteration it becomes $G_t$, the return at the step just processed. The bootstrap is the value of $G_{T}$, the return "after" the last step — the guessed worth of the future the trajectory does not contain.

When the episode genuinely ended at the last step, the caller should pass $0$, because there is no future to guess about. When the rollout was truncated by a time limit, the caller passes the value function's estimate of the next state.

`for r,d in zip(reversed(rewards),reversed(done))` walks the trajectory backwards, one step at a time, pairing each reward $r$ with its done flag $d$. Here `reversed` flips the order, and `zip` pairs the two lists element by element. The loop visits step $T-1$ first and step $0$ last, which is exactly the order the recursion needs: $G_t$ depends on $G_{t+1}$, and $G_{t+1}$ was computed in the previous iteration.

`g=r+gamma*(not d)*g` is the whole algorithm in one line. Here $r$ is the reward at this step, $\gamma$ is the discount factor, $d$ is the done flag, and $g$ on the right is $G_{t+1}$ while $g$ on the left becomes $G_t$. The expression `(not d)` is $1$ when the step is not terminal and $0$ when it is — the code's way of writing $(1 - d_t)$.

When the step is terminal, the old $g$ is multiplied by zero and forgotten: the return restarts from this step's reward alone. When it is not terminal, the old $g$ is discounted by $\gamma$ and added to this step's reward.

`out.append(g)` records the return for this step, and `return out[::-1]` flips the list back into forward order, so that `out[0]` is $G_0$ and `out[-1]` is $G_{T-1}$. The caller gets the returns in the same order as the rewards it passed in.

### Trying it with the worked examples

Run the two worked examples from Section 3 through the function and check that the answers match your hand computation:

```python
assert returns([1, 2, 3], [False, True, False], .5, 4) == [2, 2, 5]
assert returns([1, 0, 2], [False, False, False], .5, 0) == [1.5, 1, 2]
assert returns([1], [True], .9, 100) == [1]
assert returns([], [], 1) == []
```

The third assertion is worth pausing on: a single terminal step with a bootstrap of $100$ returns $[1]$. Here the reward is $1$, the step is terminal, so the bootstrap of $100$ is multiplied by zero and discarded. A bootstrap of $100$ looks alarming, and it should be — but the mask makes it harmless.

The fourth assertion says an empty trajectory has empty returns, which is the only sensible answer: no steps, no returns. These assertions are the contract, written as checks. If your implementation in [exercise.py](exercise.py) passes them, it agrees with the hand computation. Run them with `python scripts/check.py 47-discounted-returns --exercise`.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A function that only works when the inputs are clean is a demo. The interesting part of the design is the failure modes, because a training pipeline meets far more confusing trajectories in production than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**Mismatched lengths.** If `rewards` has three entries and `done` has two, the trajectory is malformed: one step is missing its flag. The guard raises `ValueError` before any arithmetic. Here the lengths must match because every step needs exactly one reward and exactly one flag, and `zip` would otherwise silently stop at the shorter list and drop a step without telling anyone. The test in [test_lab.py](test_lab.py) checks this: `returns([1], [], .9)` must raise `ValueError`, because one reward and zero flags cannot describe a trajectory.

**A discount factor outside $[0, 1]$.** A $\gamma$ of $1.5$ makes the future grow: a reward ten steps away would be multiplied by $1.5^{10} \approx 57.7$, so the return would be dominated by the most distant rewards, which is the opposite of discounting. A $\gamma$ of $-0.5$ makes the future alternate in sign: a reward two steps away would contribute positively, three steps away negatively, which has no meaning as a value. The guard requires $0 \leq \gamma \leq 1$, where $\gamma$ is the discount factor, and rejects anything else.

**Terminal confused with truncation.** This is the failure mode that costs real training runs, and the code cannot catch it, because the two cases look identical in the inputs. A true terminal state means the episode ended: the agent reached a goal, failed, or the game ended. A truncation means the rollout was cut short by a time limit while the episode was still going.

Both cases set `done` to `True` in many codebases — and that is the bug. If you mark a truncation as terminal and pass a bootstrap of $0$, you throw away a future that still existed: the return at the last step becomes just its own reward, when it should have included the value function's guess about what would have followed.

If you mark a true terminal as non-terminal and pass a nonzero bootstrap, you invent a future that never existed: the return includes a guessed continuation past the end of the episode.

The correct convention is two separate flags, and it is worth stating plainly: one flag says "the episode ended", and a different flag says "this rollout was cut short, bootstrap from the value function". The teaching code has only one flag, `done`, and the caller must decide what it means.

A teaching note, stated as a rule: use `done = True` with bootstrap $0$ for a true terminal, and use `done = False` with the value estimate as bootstrap for a truncation. If your codebase uses a single `done` flag for both, you have a latent bug, and the returns will be wrong in exactly the cases where the episode happened to end near the time limit.

**The bootstrap leaking across an episode boundary.** Take two episodes concatenated in one array: rewards $[1, 2, 10, 20]$, done $[\text{False}, \text{True}, \text{False}, \text{False}]$, $\gamma = 0.9$, bootstrap $0$. The mask at step 1 is terminal, so the returns are $[2.8, 2, 28, 20]$: step 3 is $20$, step 2 is $10 + 0.9 \times 20 = 28$, step 1 is $2$ alone, and step 0 is $1 + 0.9 \times 2 = 2.8$.

Now forget the mask — set all done flags to `False` — and the returns become $[25.48, 27.2, 28, 20]$: step 1 becomes $2 + 0.9 \times 28 = 27.2$, and step 0 becomes $1 + 0.9 \times 27.2 = 25.48$. The second episode's rewards, $10$ and $20$, have leaked backwards across the boundary and inflated the first episode's returns more than tenfold: $25.48$ instead of $2.8$.

The code agrees with both computations; only the mask decides which one is right. In a batched rollout collector, this is the bug to check first whenever returns look suspiciously large.

> **Common mistake.** Treating the bootstrap as a free parameter you can tune to make the numbers look nice. The bootstrap is a value estimate, not a knob. If it is wrong, the returns for every step after the last terminal flag are wrong by $\gamma^k$ times the error, where $k$ is the distance from the step to the end. A bootstrap that is too large inflates the returns; a bootstrap that is too small deflates them. The mask limits the damage to one segment, but inside that segment the bootstrap is load-bearing. Section 9 returns to how much it can hurt.

**The silent danger: $\gamma = 1$ on an unbounded horizon.** With $\gamma = 1$, the return is the undiscounted sum of all future rewards, and on an infinite horizon that sum may not exist. If every step earns a reward of $1$ forever, the return is $1 + 1 + 1 + \cdots$, which diverges.

The code will happily compute it for a finite trajectory — for rewards $[1, 2, 3]$ with $\gamma = 1$ and bootstrap $4$, it returns $[10, 9, 7]$ — but that number is only meaningful because the trajectory is finite. Discounting with $\gamma < 1$ is what makes infinite-horizon returns finite, and Section 6 proves the bound.

<a name="chapter-section-6"></a>

## 6. The hard question: why discount at all?

So far we have used the discount factor. Now let us ask why it exists, because the answer is a piece of arithmetic that explains the whole design — and it also explains when discounting is the wrong tool.

Start with the undiscounted sum. With $\gamma = 1$, the return is $G_t = r_t + r_{t+1} + r_{t+2} + \cdots$, every future reward counted at full value. That looks fair. It is also fragile. If the rewards never stop and never shrink, the sum never converges: an agent earning $1$ per step forever has an infinite return, and infinite returns cannot be compared, optimized, or stored. Discounting fixes this by construction, and the fix is a geometric series.

Assume the rewards are bounded: $|r_t| \leq R$ for every step, where $R$ is the largest reward magnitude. Then the discounted return satisfies

$$|G_t| \leq \sum_{k=0}^{\infty} \gamma^k R = \frac{R}{1 - \gamma}$$

Here $|G_t|$ is the magnitude of the return at step $t$, $R$ is the bound on reward magnitude, $\gamma$ is the discount factor, and the sum $\sum_{k=0}^{\infty} \gamma^k = \frac{1}{1 - \gamma}$ is the geometric series, which converges exactly when $\gamma < 1$. The derivation is one line: each term $|r_{t+k}|$ is at most $R$, and it is multiplied by $\gamma^k$, so the total is at most $R$ times the geometric sum.

With rewards bounded by $R = 1$ and $\gamma = 0.9$, no return can exceed $\frac{1}{1 - 0.9} = 10$. With $\gamma = 0.99$, the bound is $100$. With $\gamma = 0.5$, it is $2$.

That bound is the first reason to discount: **discounting makes returns finite**. The second reason is the effective horizon. The weights $\gamma^k$ fall off exponentially, so only the near future contributes meaningfully. The standard measure is $\frac{1}{1 - \gamma}$, the effective horizon: the number of steps over which the weights add up to about one step's worth of full-weight reward.

Here $\frac{1}{1 - \gamma}$ is the effective horizon and $\gamma$ is the discount factor. For $\gamma = 0.5$ the horizon is $2$ steps; for $\gamma = 0.9$ it is $10$ steps; for $\gamma = 0.99$ it is $100$ steps.

A sharper version of the same idea: how many steps until a reward's weight falls below $1\%$? Solve $\gamma^k < 0.01$, which gives $k > \frac{\log 0.01}{\log \gamma}$, where $\log$ is the natural logarithm. For $\gamma = 0.5$, that is about $6.6$ steps — a reward seven steps away keeps less than $1\%$ of its value.

For $\gamma = 0.9$, it is about $43.7$ steps. For $\gamma = 0.99$, it is about $458.2$ steps. These are hand-computed from the formula, not measured, and they say the same thing three ways: the discount factor is a horizon knob, and turning it from $0.9$ to $0.99$ does not make the agent ten percent more patient — it makes it ten times more patient.

> **Key idea.** The discount factor is a horizon knob, not a fudge factor. $\gamma = 0.9$ means the agent effectively cares about the next ten steps; $\gamma = 0.99$ means the next hundred. Choose $\gamma$ by asking how far ahead the decisions in your task actually matter, and check the answer against the $\frac{1}{1 - \gamma}$ horizon.

Now the honest caveat, because it matters as much as the formula. Discounting changes the task. An agent maximizing discounted return is not the same as an agent maximizing total reward: it will prefer a small reward now over a larger reward later, and with a short horizon it may never learn a behaviour whose payoff arrives after the horizon.

If the real objective is the undiscounted total — a game score, a delivery completed — then discounting is an approximation, and the approximation error is the price of finite returns and stable learning. In episodic tasks with a true terminal state, the tension is milder: the episode ends, the sum is finite anyway, and $\gamma$ mostly controls how much credit propagates backwards across steps.

In continuing tasks with no terminal state, there is no undiscounted return to compare against, and discounting is not an approximation — it is the definition of the task. Know which case you are in before you pick $\gamma$.

![Three timelines for gamma 0.5, 0.9 and 0.99 with reward coins shrinking along each line](../../docs/diagrams/textbook/47-gamma-horizons.svg)

**Figure 47.3.** The effective horizon is 1/(1 − γ): 2 steps for γ = 0.5, 10 for γ = 0.9, 100 for γ = 0.99. Turning γ from 0.9 to 0.99 makes the agent ten times more patient, not ten percent.

<a name="chapter-section-7"></a>

## 7. From code to numbers

The discount factor is a knob, so let us turn it and watch the numbers move. Fix the rewards at $[1, 2, 3]$, the done mask at all `False`, and the bootstrap at $0$, and sweep $\gamma$ across its full range. Every value below is the actual output of the code, not a sketch.

| $\gamma$ | $G_0$ | $G_1$ | $G_2$ | What changed |
|---|---|---|---|---|
| $0$ | $1$ | $2$ | $3$ | Only the immediate reward counts |
| $0.5$ | $2.75$ | $3.5$ | $3$ | The future contributes a little |
| $0.9$ | $5.23$ | $4.7$ | $3$ | The future dominates $G_0$ |
| $1$ | $6$ | $5$ | $3$ | The plain sum, no discount at all |

Check the $\gamma = 0.5$ row by hand: $G_2 = 3$, $G_1 = 2 + 0.5 \times 3 = 3.5$, $G_0 = 1 + 0.5 \times 3.5 = 2.75$. Check the $\gamma = 0.9$ row: $G_2 = 3$, $G_1 = 2 + 0.9 \times 3 = 4.7$, $G_0 = 1 + 0.9 \times 4.7 = 5.23$. Check the $\gamma = 1$ row: $G_2 = 3$, $G_1 = 2 + 3 = 5$, $G_0 = 1 + 5 = 6$. The code returns exactly these values:

```python
returns([1, 2, 3], [False, False, False], 0, 0)    # [1, 2, 3]
returns([1, 2, 3], [False, False, False], .5, 0)   # [2.75, 3.5, 3.0]
returns([1, 2, 3], [False, False, False], .9, 0)   # [5.23, 4.7, 3.0]
returns([1, 2, 3], [False, False, False], 1, 0)    # [6, 5, 3]
```

Read the table and notice three things.

First, $G_2$ never changes. The last step has no future inside the trajectory, and the bootstrap is $0$, so $G_2 = r_2 = 3$ for every $\gamma$. The discount factor only matters for steps that have a future. That sounds trivial, and it is the check to run first whenever a sweep looks wrong: if the last return moves when you change $\gamma$ with a zero bootstrap, something else is broken.

Second, the growth of $G_0$ is not linear in $\gamma$. From $\gamma = 0$ to $\gamma = 0.5$, $G_0$ grows from $1$ to $2.75$. From $\gamma = 0.5$ to $\gamma = 0.9$, it grows from $2.75$ to $5.23$ — nearly doubling for a $0.4$ change in $\gamma$. From $\gamma = 0.9$ to $\gamma = 1$, it grows from $5.23$ to $6$.

The curve is steepest in the middle and flat at the ends, because each additional step of future contributes $\gamma^k$, and the higher powers only matter when $\gamma$ is already close to $1$. A small change in $\gamma$ near $0.99$ moves the effective horizon far more than the same change near $0.5$.

Third, compare the $\gamma = 0.9$ row with the bootstrap experiment in Section 3. There, with a bootstrap of $4$ and a terminal mask, the answer was $[2, 2, 5]$. Here, with no terminal and no bootstrap, $\gamma = 0.9$ gives $[5.23, 4.7, 3]$. The two computations differ in every input — the mask, the bootstrap, and $\gamma$ — and the answers differ accordingly.

Never compare returns across runs unless the mask, the bootstrap, and $\gamma$ are all the same. A return is meaningless without its discount factor and its termination convention attached.

One more sweep, on the rewards $[1, 0, 2]$ from Section 3, to show that the pattern is not specific to one reward sequence. With bootstrap $0$: $\gamma = 0.5$ gives $[1.5, 1, 2]$, and $\gamma = 0.9$ gives $[2.62, 1.8, 2]$. Check the $\gamma = 0.9$ row by hand: $G_2 = 2$, $G_1 = 0 + 0.9 \times 2 = 1.8$, $G_0 = 1 + 0.9 \times 1.8 = 2.62$.

The zero reward at step 1 does not zero out the return: $G_1 = 1.8$ comes entirely from the future, and $G_0 = 2.62$ is mostly future as well. A step with no immediate reward can still have a large return, and a step with a large immediate reward can still have a small return. That is the difference between reward and return, measured.

<a name="chapter-section-8"></a>

## 8. The mathematics of the discounted sum

Everything so far has been about one short trajectory. Now step back and expand the recursion into the sum it really is, because the expansion shows where each piece comes from — and why the reverse scan is the only sane way to compute it.

Start with the recursion, $G_t = r_t + \gamma (1 - d_t) G_{t+1}$, where $G_t$ is the return at step $t$, $r_t$ is the reward, $\gamma$ is the discount factor, $d_t$ is the terminal mask, and $G_{t+1}$ is the next return. Assume for a moment that there is no terminal step, so $(1 - d_t) = 1$ everywhere.

Unroll it once: $G_t = r_t + \gamma G_{t+1}$. Unroll it again, substituting $G_{t+1} = r_{t+1} + \gamma G_{t+2}$: $G_t = r_t + \gamma r_{t+1} + \gamma^2 G_{t+2}$. Unroll it a third time: $G_t = r_t + \gamma r_{t+1} + \gamma^2 r_{t+2} + \gamma^3 G_{t+3}$. The pattern is visible after three steps, and it continues until the trajectory ends:

$$G_t = \sum_{k=0}^{T-1-t} \gamma^k r_{t+k} + \gamma^{T-t} \cdot \text{bootstrap}$$

Here $G_t$ is the return at step $t$, $T$ is the trajectory length, $r_{t+k}$ is the reward $k$ steps after $t$, $\gamma$ is the discount factor, $\gamma^k$ is the weight on a reward $k$ steps away, and the last term is the bootstrap value discounted by $\gamma^{T-t}$, the number of steps from $t$ to the end.

With no terminal step and a zero bootstrap, the sum is just the discounted rewards. With a terminal step at position $s$, the sum stops at $s$: every term after the terminal step is cut off by the mask, and the bootstrap term vanishes, because the recursion restarts at the terminal step and never reaches the end.

The expansion also proves the geometric bound from Section 6, in one more step. If $|r_{t+k}| \leq R$ for all $k$, then $|G_t| \leq R \sum_{k=0}^{\infty} \gamma^k = \frac{R}{1 - \gamma}$, where $R$ is the reward bound and $\gamma < 1$ is what makes the infinite sum converge. The proof is the triangle inequality applied to the expansion: the magnitude of a sum is at most the sum of the magnitudes, and the sum of the magnitudes is the geometric series.

Now the complexity, because it is the reason the code scans backwards. The naive way to compute every $G_t$ is to evaluate the sum separately for each $t$: for step $0$, sum $T$ terms; for step $1$, sum $T - 1$ terms; and so on down to step $T - 1$, which sums $1$ term.

The total number of terms added is $T + (T-1) + \cdots + 1 = \frac{T(T+1)}{2}$, which is $O(T^2)$ in the usual notation, where $T$ is the trajectory length. For $T = 100$ steps, that is $5{,}050$ term-additions. For $T = 1{,}000$ steps, it is $500{,}500$. The reverse scan computes each $G_t$ from $G_{t+1}$ in one multiply-add, so the total work is $T$ operations, or $O(T)$: $1{,}000$ operations for a $1{,}000$-step trajectory, five hundred times less than the naive sum.

The two methods compute the same numbers — the recursion and the sum are the same object — but one of them does quadratic work and the other does linear work. That is not an optimization detail. On a rollout of ten thousand steps, the naive sum does about fifty million term-additions, and the reverse scan does ten thousand.

There is one more subtlety in the expansion, and it is worth naming: the bootstrap term $\gamma^{T-t} \cdot \text{bootstrap}$ is discounted by the distance from $t$ to the end. A bootstrap error of $e$ at the end of the trajectory corrupts $G_t$ by $\gamma^{T-t} e$, which shrinks as $t$ moves away from the end.

The earliest steps are the most protected from a wrong bootstrap, and the latest steps are the most exposed. That is a useful property — the steps whose returns matter most for credit assignment are usually the early ones — but it is not a excuse for a bad bootstrap.

Section 5 already said the bootstrap is load-bearing inside its segment; the expansion says exactly how load-bearing, step by step.

![A row of reward coins with values folding backwards, and the naive suffix sums beside the backward scan](../../docs/diagrams/textbook/47-backward-scan.svg)

**Figure 47.4.** Each coin's value flows left into the return before it, multiplied by γ at each hop. The naive method adds up every suffix separately (O(T²)); the backward scan does one hop per step (O(T)).

<a name="chapter-section-9"></a>

## 9. The cost of computing returns the obvious way

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what happens when the obvious implementation — compute each return by summing its own suffix — meets a real rollout.

Section 8 already counted the work: the naive suffix sum does $\frac{T(T+1)}{2}$ term-additions, or $O(T^2)$, while the reverse scan does $T$, or $O(T)$. Put numbers on it for the sizes that show up in practice. A short rollout of $T = 100$ steps costs $5{,}050$ additions naively and $100$ by reverse scan — a factor of about $50$.

A medium rollout of $T = 1{,}000$ steps costs $500{,}500$ additions naively and $1{,}000$ by reverse scan — a factor of about $500$. A long rollout of $T = 10{,}000$ steps costs about $50$ million additions naively and $10{,}000$ by reverse scan — a factor of about $5{,}000$. The naive method is not a little slower.

It is slower by a factor that grows with the trajectory, and at the sizes where reinforcement learning actually runs, it is the difference between a function that returns instantly and a function that dominates the training step.

The memory cost is the same either way, and it is worth stating: the returns need $O(T)$ storage, one number per step, because the training step consumes the return of every step. There is no way to avoid storing them — unless the algorithm consumes each return as it is computed, which the reverse scan cannot do, because it computes the last return first.

That ordering is a real constraint: if a pipeline needs $G_0$ before $G_{T-1}$, it must wait for the whole scan. In practice that is fine, because training consumes the whole batch at once.

The batched case adds one more cost, and it is the mask again. A rollout collector usually runs many episodes in parallel and packs them into fixed-length arrays, padding short episodes to the batch length. The padding steps are not real steps: they have no rewards, no decisions, and no returns.

If the mask does not exclude them, the reverse scan will happily compute returns for padding — returns that mix real rewards from one episode with zeros from the padding of another, or worse, with the start of the next episode packed into the same row. The fix is the same as Section 5's: a mask per step, applied in the scan, so that padded and cross-episode steps never contribute.

The cost of forgetting is not a crash. It is silently wrong training data, which is worse.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-step cost, repeated across a horizon, becomes a structural problem. The response is also the same in both cases: do not just try harder. Change the structure — scan backwards instead of summing suffixes, mask the boundaries instead of trusting the packing. That is what agent engineering is, at this scale: the arithmetic decides the implementation, not the other way round.

<a name="chapter-section-10"></a>

## 10. Returns, TD targets, and n-step targets

Three ways to score a decision sit on the same spectrum, and choosing between them is easier once you have seen the discounted return working. They differ in one thing: how much of the future they sample, and how much they guess.

A **Monte Carlo return** is the discounted return from this chapter: $G_t = \sum_{k=0}^{\infty} \gamma^k r_{t+k}$, where $r_{t+k}$ is the reward $k$ steps after $t$ and $\gamma$ is the discount factor. It samples the whole future and guesses nothing. Its strength is unbiasedness: if the rewards are real, the return is the true discounted sum, with no value function involved.

Its weakness is variance: the whole future is noisy, and a return that sums a hundred noisy rewards is itself noisy. It also has to wait: the return is only known when the episode ends, so learning cannot start until then.

A **one-step TD target** is the opposite extreme: $r_t + \gamma V(s_{t+1})$, where $r_t$ is the immediate reward, $\gamma$ is the discount factor, and $V(s_{t+1})$ is the value function's estimate of the next state. It samples one reward and guesses the rest. Its strength is low variance and immediacy: it is available after a single step. Its weakness is bias: if the value function is wrong, the target is wrong, and the error is baked into every update. Lesson 48 is about the middle ground between these two extremes.

An **n-step target** sits between them: $r_t + \gamma r_{t+1} + \cdots + \gamma^{n-1} r_{t+n-1} + \gamma^n V(s_{t+n})$, where the first $n$ rewards are sampled and the rest is guessed by the value function. Here $n$ is the number of sampled steps, $r$ are the rewards, $\gamma$ is the discount factor, and $V(s_{t+n})$ is the value estimate $n$ steps ahead.

A larger $n$ means more sampling and less guessing: less bias, more variance, longer wait. A smaller $n$ means the reverse. The Monte Carlo return is the limit $n \to \infty$ with no value function at all, and the one-step TD target is $n = 1$.

These three compose in history, not in code: TD learning uses one-step targets because they are cheap and immediate, Monte Carlo uses full returns because they are unbiased, and n-step methods tune the trade-off per task. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with the full discounted return when episodes are short and rewards are reliable — it is the ground truth everything else approximates. Move to shorter targets when episodes are long, rewards are noisy, or learning cannot wait for the episode to end. The return is the reference; the targets are approximations of it.

The common failure is the reverse: using a one-step TD target with a value function that was never trained, and concluding that "the returns are wrong" when the target was never the return in the first place. If the value function is bad, shorten nothing — fix the value function, or use the full return until it is good enough to trust.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real training runs.

> **Misunderstanding 1 — "The return is the total reward."** No. The return is the *discounted* sum of future rewards, and the discount changes the answer. For rewards $[1, 2, 3]$ with $\gamma = 0.5$ and no bootstrap, the return at step 0 is $2.75$, not the plain sum $6$. The plain sum is the special case $\gamma = 1$, not the definition.

> **Misunderstanding 2 — "A reward and a return are the same thing, just at different times."** No. A reward is what one step earned. A return is what a decision is worth, counting everything after it. A step with a reward of $0$ can have a return of $1.8$ — Section 7 showed exactly that — because the future did the work. Training on rewards instead of returns credits each step only for itself, which is not credit assignment at all.

> **Misunderstanding 3 — "Setting done to True always means the bootstrap is zero."** No. A true terminal means the episode ended and the bootstrap is $0$. A time-limit truncation means the episode was cut short and the bootstrap is the value function's estimate of what would have followed. Using one flag for both cases is the single most common returns bug in rollout collectors, and the code in this chapter cannot catch it — only the caller's convention can.

> **Misunderstanding 4 — "A discount factor of 1 means no discounting, so it is the safe default."** No. With $\gamma = 1$ the return is the undiscounted sum, which diverges on an infinite horizon and gives the most distant rewards the same weight as the nearest ones. It is the right choice only when episodes are short, finite, and the true objective really is the plain sum. Everywhere else it is the choice that removes the only mechanism bounding the return.

> **Misunderstanding 5 — "Returns should be computed forwards, from the first step."** No. The return at step $t$ depends on the return at step $t+1$, so the only order that works in one pass is backwards. Computing forwards means re-summing every suffix from scratch, which is $O(T^2)$ work instead of $O(T)$ — Section 8 counted it: $500{,}500$ term-additions instead of $1{,}000$ for a thousand-step trajectory.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing a return by hand before trusting code.

### Q1 · Beginner: compute returns by hand

**Question.** Rewards $[1, 0, 2]$, $\gamma = 0.5$, no terminal, no bootstrap. Compute the returns for each position. Here $\gamma = 0.5$ is the discount factor and the returns are $G_0$, $G_1$, $G_2$.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Work backwards from the last step. $G_2 = 2 + 0.5 \times 1 \times 0 = 2$. Then $G_1 = 0 + 0.5 \times 1 \times 2 = 1$. Then $G_0 = 1 + 0.5 \times 1 \times 1 = 1.5$. Each step adds its own reward to half of the next return.

**Answer.** $[1.5, 1, 2]$.

**What this teaches.** The zero reward at step 1 does not produce a zero return: $G_1 = 1$ comes entirely from the future. Reward and return are different quantities, and the return is the one that measures a decision.

</details>

### Q2 · Calculation: sweep the discount factor

**Question.** For rewards $[1, 2, 3]$, no terminal, no bootstrap, compute the returns at $\gamma = 0$, $\gamma = 0.5$, $\gamma = 0.9$, and $\gamma = 1$. Here $\gamma$ is the discount factor.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** At $\gamma = 0$, only the immediate reward counts: $[1, 2, 3]$. At $\gamma = 0.5$: $G_2 = 3$, $G_1 = 2 + 0.5 \times 3 = 3.5$, $G_0 = 1 + 0.5 \times 3.5 = 2.75$. At $\gamma = 0.9$: $G_2 = 3$, $G_1 = 2 + 0.9 \times 3 = 4.7$, $G_0 = 1 + 0.9 \times 4.7 = 5.23$.

At $\gamma = 1$: $G_2 = 3$, $G_1 = 2 + 3 = 5$, $G_0 = 1 + 5 = 6$. Verify with code: `returns([1, 2, 3], [False, False, False], g, 0)` returns $[1, 2, 3]$, $[2.75, 3.5, 3.0]$, $[5.23, 4.7, 3.0]$, and $[6, 5, 3]$ for $g = 0$, $0.5$, $0.9$, and $1$.

**Answer.** $[1, 2, 3]$, $[2.75, 3.5, 3]$, $[5.23, 4.7, 3]$, $[6, 5, 3]$.

**What this teaches.** The last return never moves, because the last step has no future. The first return moves the most, because it accumulates the most discounted future. The growth is not linear in $\gamma$: the effective horizon $\frac{1}{1 - \gamma}$ is $1$, $2$, $10$, and infinite across the four values.

</details>

### Q3 · Coding: implement and test the returns

**Question.** Implement `returns(rewards, done, gamma, bootstrap=0)` and add tests for the worked example, a single terminal step, and one invalid input.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): validate the inputs, scan backwards accumulating $g = r + \gamma (1 - d) g$, reverse the result. The tests in [test_lab.py](test_lab.py) check the worked example `returns([1, 2, 3], [False, True, False], .5, 4) == [2, 2, 5]`, the single terminal step `returns([1], [True], .9, 100) == [1]`, the empty trajectory `returns([], [], 1) == []`, and one invalid input: `returns([1], [], .9)` must raise `ValueError`, because one reward and zero flags cannot describe a trajectory. Add a second invalid-input test of your own:

```python
def test_invalid_gamma(self):
    with self.assertRaises(ValueError):
        returns([1, 2], [False, False], 1.5)
```

**What this teaches.** The guard clause is part of the contract, not decoration. A test that only checks correct values cannot catch an implementation that silently accepts a discount factor of $1.5$ and returns nonsense. Negative tests — tests that something *must* fail — are how you prove the guard works.

</details>

### Q4 · Intermediate: terminal versus truncation

**Question.** Rewards $[1, 2, 3]$, $\gamma = 0.5$, bootstrap $4$. First compute the returns when the last step is truly terminal, done $[\text{False}, \text{False}, \text{True}]$. Then compute them when nothing is terminal, done $[\text{False}, \text{False}, \text{False}]$. Explain the difference. Here $\gamma = 0.5$ is the discount factor and $4$ is the bootstrap value.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Terminal at the last step: $G_2 = 3 + 0.5 \times 0 \times 4 = 3$, because the mask zeroes the bootstrap; $G_1 = 2 + 0.5 \times 3 = 3.5$; $G_0 = 1 + 0.5 \times 3.5 = 2.75$. The answer is $[2.75, 3.5, 3]$. Nothing terminal: $G_2 = 3 + 0.5 \times 4 = 5$; $G_1 = 2 + 0.5 \times 5 = 4.5$; $G_0 = 1 + 0.5 \times 4.5 = 3.25$.

The answer is $[3.25, 4.5, 5]$. Verify with code: `returns([1, 2, 3], [False, False, True], .5, 4)` returns $[2.75, 3.5, 3.0]$, and `returns([1, 2, 3], [False, False, False], .5, 4)` returns $[3.25, 4.5, 5.0]$.

**Answer.** Terminal: $[2.75, 3.5, 3]$. Truncated: $[3.25, 4.5, 5]$.

**What this teaches.** One flag changes every return in the trajectory: the terminal version is smaller at every step, because the bootstrap of $4$ is discarded instead of discounted in. If the last step really ended the episode, the correct answer is $[2.75, 3.5, 3]$ — the deep dive's counterexample says exactly this: if the last step is truly terminal, the final return is $3$, not $5$. If the rollout was merely cut short, the correct answer is $[3.25, 4.5, 5]$. The inputs look almost identical. The meanings are opposite.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that a discount factor is well chosen for a task, rather than merely convenient?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a short episodic task with a known optimal behaviour — a chain where the agent must pass through several unrewarded steps to reach a large reward at the end is enough. For each candidate $\gamma$ in $\{0.5, 0.9, 0.99, 1.0\}$, compute the returns of a fixed set of recorded trajectories with the reference implementation, and record three things: the effective horizon $\frac{1}{1 - \gamma}$, the spread of returns across trajectories, and whether the return ranking of two trajectories — one that reaches the goal and one that does not — agrees with the true outcome.

Then train a small policy on each $\gamma$ with the same seed, the same number of updates, and the same batch, and record whether the policy learns the delayed behaviour at all. A $\gamma$ whose horizon is shorter than the delay to the goal should fail to learn it, and the returns should show why: the goal's reward is discounted to near zero by the time it propagates back to the decisions that matter.

A $\gamma$ whose horizon covers the delay should learn it. Report the horizon, the return values, and the learning outcome together — the horizon is the mechanism, the learning outcome is the consequence.

**Limits.** A toy chain establishes mechanism behaviour, not production performance. It has deterministic rewards, a known delay, and no value-function error, so the bootstrap plays no role. A real task has stochastic rewards, unknown delays, and a value function whose error interacts with $\gamma$ in both directions. State these limits in the report, alongside the results, and do not present toy numbers as evidence about a production task.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A return is the discounted sum of everything that happens after a decision: $G_t = r_t + \gamma (1 - d_t) G_{t+1}$, where $r_t$ is the reward, $\gamma$ is the discount factor, $d_t$ is the terminal mask, and $G_{t+1}$ is the next return. The discount factor is a horizon knob — $\frac{1}{1 - \gamma}$ steps of effective patience — and it is what makes infinite-horizon returns finite.

The terminal mask cuts the future off at the end of an episode, and it must never be confused with a time-limit truncation, which bootstraps from a value estimate instead. The return is computed by a reverse scan in $O(T)$ time, because the naive suffix sum costs $O(T^2)$ and the recursion only runs backwards.

A reward is one step's payment and a return is a decision's worth, and training uses the return because decisions are judged by their consequences. And the return is the ground truth that TD targets and n-step targets approximate — the reference everything else is measured against.

**Self-check.** Can you compute $[2, 2, 5]$ by hand from $[1, 2, 3]$, done $[\text{False}, \text{True}, \text{False}]$, $\gamma = 0.5$, bootstrap $4$, without looking at the table? Can you explain why the terminal version of the last-step example gives $[2.75, 3.5, 3]$ while the truncated version gives $[3.25, 4.5, 5]$? Can you derive the bound $\frac{R}{1 - \gamma}$ and the $O(T)$ versus $O(T^2)$ counts from the expansion?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 47-discounted-returns --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into termination semantics and a layered experiment on truncation bias. Lesson 48 turns these returns into advantages — the TD residual, the $\lambda$ knob, and the bias–variance trade-off that decides how much of the future to trust.
