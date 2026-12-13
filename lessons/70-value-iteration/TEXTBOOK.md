# Value iteration: plan first, then act

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 47–48, especially discounted returns (Lesson 47)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have run value iteration by hand and in code, and you will know exactly why the discount factor decides whether the answer is finite at all. Second pass: Sections 5–9, which prove the convergence, derive the error bound, and count the cost.

The mathematics in Sections 6 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the formulas will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a plan](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the iteration](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why does it converge?](#chapter-section-6)
- [7. From code to a fixed point](#chapter-section-7)
- [8. The mathematics of the geometric series](#chapter-section-8)
- [9. The cost of sweeping](#chapter-section-9)
- [10. Value iteration, policy iteration, and Q-learning](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a plan

One path pays 3 now; the other pays 5 next step. Does the same action win after you change the discount?

![Three-panel example: Immediate payoff — Receive 3 now — No extra value after termination / Delayed payoff — Receive 5 next step — At this state it is worth 5γ / Try two discounts — γ=0.5: pick 3 —  0.9: pick 5;Delayed values are 2.5 and 4.5](../../docs/diagrams/textbook/70-mobile-example.svg)
**Figure 70.1.**  0.9: pick 5;Delayed values are 2.5 and 4.5.

Imagine a delivery robot in a small warehouse. It stands at a shelf, and it must choose: go left toward the loading dock, or go right toward the packing station. Going left usually earns a small reward quickly. Going right earns nothing now, but it puts the robot next to a shelf where a big reward waits on the next step. Which move is better?

A greedy robot picks the move with the biggest immediate reward, so it goes left. A planning robot asks a different question: what is each move worth, counting everything that follows? The move to the right earns nothing now and a big reward next, so its total is larger. The greedy robot takes the small prize forever. The planning robot waits one step and takes the big one.

That question — what is a state worth, counting everything that follows — is the whole subject of this chapter. The answer is a number called the **value** of the state. Value iteration is the algorithm that computes it, one sweep at a time, by repeatedly asking every state what its best move is worth.

> **Key idea.** A state's value is its future, discounted and added up. The best action is not the one with the biggest immediate reward; it is the one whose immediate reward plus discounted future value is biggest. If you remember one sentence from this chapter, remember that one.

The rest of this chapter is the engineering that makes that idea exact: how the update is written, why it converges, how far the answer can be from the truth after a given number of sweeps, and what breaks when the model is wrong. No learning happens here — the robot is given the map. Learning from experience without a map is Lesson 71.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the Bellman equation will look like a typo.

### Markov decision process (MDP)

An MDP is a model of a sequential decision problem: a set of states, a set of actions in each state, transition probabilities, and rewards. Here the state is where the agent is, the action is what it can do there, the transition probability says how likely each next state is, and the reward is what the agent earns for the move.

### value function

The value $V(s)$ of a state $s$ is the expected discounted sum of all future rewards starting from $s$ and acting optimally afterwards. Here $V$ is the value function, $s$ is the state, and "optimally afterwards" means every later decision is also the best one. The value is a property of the state, not of a single action.

### action value

The action value $Q(s, a)$ is the expected discounted sum of future rewards if the agent takes action $a$ in state $s$ and then acts optimally. Here $Q$ is the action-value function, $s$ is the state, and $a$ is the action. The value of a state is the best action value in that state: $V(s) = \max_a Q(s, a)$.

### discount factor

The discount factor $\gamma$ (gamma) is a number in $[0, 1)$ that shrinks rewards earned later: a reward $r$ earned $k$ steps from now is worth $\gamma^k r$ today. Here $\gamma$ is the discount factor, $r$ is the reward, and $k$ is how many steps away it is. A reward one step away is worth $\gamma r$; a reward ten steps away is worth $\gamma^{10} r$.

### Bellman optimality equation

The Bellman optimality equation says the value of a state equals the best action value in it: $V(s) = \max_a \sum_{s'} P(s'|s, a)[r + \gamma V(s')]$. Here $s$ is the current state, $a$ is the action, $s'$ is the next state, $P(s'|s, a)$ is the probability of moving to $s'$ after taking $a$ in $s$, $r$ is the immediate reward, and $V(s')$ is the value of the next state. The equation is a fixed-point condition: the true values are the numbers that satisfy it exactly.

Notice what is missing from these definitions. There is no neural network, no sampling, no exploration. That is deliberate. Value iteration is planning with a known model: the probabilities and rewards are given, and the algorithm is pure arithmetic. Lesson 71 removes the model and learns the same numbers from samples instead.

One more distinction, because it prevents a common confusion later: the **value** of a state is about the future, and the **reward** is about one step. A state with a reward of zero can have a large value if it leads somewhere good, and a state with a large immediate reward can have a small value if it leads nowhere. Confusing the two is the same mistake as the greedy robot in Section 1.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us compute value iteration by hand for the smallest interesting MDP: one state that loops back to itself, earning a reward of $1$ every step. Call the state $s$. There is one action, and it always stays in $s$ with reward $1$. Start all values at zero and sweep.

![One state looping on itself with reward 1, values climbing toward 2](../../docs/diagrams/textbook/70-self-loop.svg)

**Figure 70.2.** One state looping on itself with reward 1: the values climb 0, 1, 1.5, 1.75 toward 2.

**Case 1 — discount $\gamma = 0.5$.** The Bellman equation is $V = 1 + 0.5 V$, where $V$ is the value of $s$, $1$ is the reward each step, and $0.5$ is the discount factor. Solving gives $V = 2$: the true value is $2$. The iterates from zero are $V_0 = 0$, $V_1 = 1$, $V_2 = 1.5$, $V_3 = 1.75$.

Each sweep closes half the remaining gap, because the error after $k$ sweeps is $2 \times 0.5^k$. After 10 sweeps the code returns $1.998046875$, which is $2 - 2 \times 0.5^{10}$, an error of $0.001953125$. After 40 sweeps it returns $1.999999999998181$, an error of about $2 \times 10^{-12}$.

**Case 2 — discount $\gamma = 0.9$.** The equation is $V = 1 + 0.9 V$, where $V$ is the value and $0.9$ is the discount factor, so $V = 10$. The iterates are $V_1 = 1$, $V_2 = 1.9$, $V_3 = 2.71$, $V_5 = 4.0951$, $V_{10} = 6.513215599$. The error after $k$ sweeps is $10 \times 0.9^k$.

After 10 sweeps the error is still $3.486784401$ — more than a third of the true value — even though the same 10 sweeps with $\gamma = 0.5$ left an error of $0.001953125$. After 40 sweeps the code returns $9.852191170585655$, an error of $0.147808829$. The discount factor did not change the algorithm. It changed how many sweeps the algorithm needs.

| Discount $\gamma$ | True value $V$ | After 1 sweep | After 3 sweeps | After 10 sweeps | After 40 sweeps |
|---|---|---|---|---|---|
| 0.5 | 2 | 1 | 1.75 | 1.998046875 | 1.999999999998181 |
| 0.9 | 10 | 1 | 2.71 | 6.513215599 | 9.852191170585655 |
| 0.99 | 100 | 1 | 2.9701 | 9.561792499 | not run here |

The third row is worth a pause. With $\gamma = 0.99$ the true value is $100$, but after 10 sweeps the estimate is only $9.561792499$ — less than a tenth of the truth. The formula explains it: the error after $k$ sweeps is $100 \times 0.99^k$, and $0.99^{10} \approx 0.904$, so almost all of the error is still there.

Section 9 turns this into a sweep count: reaching an error below $0.01$ takes 8 sweeps at $\gamma = 0.5$, 66 sweeps at $\gamma = 0.9$, and 917 sweeps at $\gamma = 0.99$.

**Case 3 — two actions, one state.** Now give state $s$ two actions, both leading to a terminal state $e$ that has no actions. Action $a$ goes to $e$ with probability $0.5$ and reward $2$, and with probability $0.5$ and reward $0$. Action $b$ goes to $e$ with probability $1$ and reward $0.5$.

With $\gamma = 0.9$ and one sweep from zero, the value of $e$ is $0$, so action $a$ is worth $0.5 \times 2 + 0.5 \times 0 = 1$, action $b$ is worth $0.5$, and the state value is $\max(1, 0.5) = 1$. The code returns exactly $1$ for $s$ and $0$ for $e$.

Notice that action $a$ wins even though half the time it pays nothing: the expectation, not the worst case and not the best case, is what the Bellman update uses.

**Case 4 — a three-state chain.** States $s_0$, $s_1$, $s_2$ form a chain: $s_0$ goes to $s_1$ with reward $0$, $s_1$ goes to $s_2$ with reward $1$, and $s_2$ is terminal. With $\gamma = 0.9$, after one sweep $V(s_1) = 1$ and $V(s_0) = 0$, because $s_0$ only sees the old value of $s_1$, which was zero.

After two sweeps $V(s_0) = 0.9$, and it never changes again: the true values are $V(s_0) = 0.9$, $V(s_1) = 1$, $V(s_2) = 0$. The reward needs one sweep per step of distance to propagate backwards. A chain of length $n$ needs at least $n$ sweeps before the start state learns anything at all — and that delay is the price of synchronous updates, which Section 4 explains.

Three things in these cases deserve attention.

First, **the value of a terminal state is zero by construction**. State $e$ and state $s_2$ have no actions, so there is no future to add up. The code returns $0$ for them through the `default=0.` in the `max`, not through any arithmetic. A terminal state is a place where the episode ends, and its value is the absence of future reward.

Second, **the first sweep only sees immediate rewards**. After one sweep, every value is an expected immediate reward, because all the future values it could add were still zero. The second sweep sees one step of future, the third sees two steps, and so on. Value iteration builds the future one step at a time, which is why the chain in Case 4 takes two sweeps to fill in.

Third, **the discount factor sets the effective horizon**. With $\gamma = 0.5$, rewards more than a few steps away are worth almost nothing, so the algorithm converges in a handful of sweeps. With $\gamma = 0.99$, rewards a hundred steps away still matter, so the algorithm needs hundreds of sweeps. Choosing $\gamma$ is choosing how far ahead the agent cares about — and how long planning takes.

<a name="chapter-section-4"></a>

## 4. Building the iteration

Here is the complete teaching implementation. It is short, and you should read every line of it, because there is nothing else hiding behind it — no sampling, no learning rate, no hidden state.

```python
def value_iteration(mdp,gamma,steps):
    import math
    if not 0<=gamma<1 or type(steps) is not int or steps<0:raise ValueError("invalid settings")
    for actions in mdp.values():
        for transitions in actions.values():
            if not transitions or not math.isclose(sum(p for p,_,_ in transitions),1,abs_tol=1e-9) or any(not math.isfinite(p) or p<0 or s not in mdp or not math.isfinite(r) for p,s,r in transitions):
                raise ValueError("invalid transition")
    values={s:0. for s in mdp}
    for _ in range(steps):
        values={s:max((sum(p*(r+gamma*values[t]) for p,t,r in tr) for tr in actions.values()),default=0.) for s,actions in mdp.items()}
    return values
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause `if not 0<=gamma<1 or type(steps) is not int or steps<0` rejects three bad settings before any arithmetic: a discount $\gamma$ outside $[0, 1)$, a step count that is not an integer, and a negative step count. Here $\gamma$ is the discount factor and `steps` is the number of sweeps.

The check `type(steps) is not int` is strict on purpose: a boolean or a float such as $5.0$ is rejected even though it looks like a count, because a sweep count must be an exact integer. Anything failing raises `ValueError("invalid settings")`.

The validation loop then checks every transition list in the whole MDP. A list must be non-empty; its probabilities must sum to $1$ within $10^{-9}$; every probability must be finite and non-negative; every next state must exist in the MDP; every reward must be finite. Here $p$ is a transition probability, $s$ is a next state, and $r$ is a reward.

The tolerance $10^{-9}$ matters: probabilities written as decimals such as $0.1 + 0.2 + 0.7$ do not sum to exactly $1$ in floating point, so an exact equality check would reject honest models. Anything failing raises `ValueError("invalid transition")`.

`values={s:0. for s in mdp}` starts every state at zero. Zero is the honest starting point for this algorithm: before any sweep, the agent knows nothing about the future, so every value is the value of earning nothing. Starting from a different guess would still converge — Section 6 proves it — but zero makes the first sweep exactly the expected immediate reward, which is the cleanest way to read the trace.

The update line is the whole algorithm in one expression, so read it from the inside out. For one transition triple $(p, t, r)$, the term `p*(r+gamma*values[t])` is the probability-weighted contribution of that outcome: here $p$ is the probability, $r$ is the immediate reward, $\gamma$ is the discount factor, and `values[t]` is the current value of the next state $t$.

The `sum(...)` over one action's transitions is the expected action value $Q(s, a)$ for that action. The generator over `actions.values()` produces one such expectation per action, and `max(...)` takes the best one — the Bellman optimality update. The `default=0.` handles a state with no actions: `max` of an empty sequence would raise an error, so the default makes a terminal state's value zero, exactly as Section 3 required.

The update is **synchronous**: the whole new `values` dictionary is built from the old one, because the dict comprehension reads `values[t]` while the old dictionary is still in place, and the name `values` is only rebound after the comprehension finishes. Every state in one sweep sees the same old values.

That is why the chain in Section 3 needed two sweeps for the reward to travel two steps. An in-place update, which writes each new value back immediately, would let the reward travel further in one sweep — but it would also make the result depend on the order states happen to be stored in, which is harder to reason about and harder to test. Section 9 compares the two.

### Trying it with the worked cases

Run the cases from Section 3 through the function and check that the answers match your hand computation:

```python
assert value_iteration({"s": {"a": [(1, "s", 1)]}}, 0.5, 40)["s"] == 1.999999999998181
assert value_iteration({"s": {"a": [(1, "s", 1)]}}, 0.9, 10)["s"] == 6.5132155990000005
assert value_iteration({"s": {"a": [(.5, "e", 2), (.5, "e", 0)], "b": [(1, "e", .5)]}, "e": {}}, 0.9, 1)["s"] == 1
assert value_iteration({"s0": {"go": [(1, "s1", 0)]}, "s1": {"go": [(1, "s2", 1)]}, "s2": {}}, 0.9, 2) == {"s0": 0.9, "s1": 1.0, "s2": 0.0}
```

These assertions are the contract, written as checks. The first two are the exact floating-point values the code returns, not rounded ideals: $1.999999999998181$ and $6.5132155990000005$. If your implementation in [exercise.py](exercise.py) passes them, it agrees with the hand computation to the last bit. Run them with `python scripts/check.py 70-value-iteration --exercise`.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

An algorithm that only works when the model is clean is a demo. The interesting part of the design is the failure modes, because a planner meets far more broken models in production than clean ones. There are five failure modes in this chapter, and one silent danger outside the code.

**A discount of $\gamma = 1$.** The guard rejects $\gamma = 1$ before any arithmetic, and it should. With $\gamma = 1$ and a positive reward every step, the value is infinite: $1 + 1 + 1 + \ldots$ never stops growing. The code would happily iterate forever, returning larger and larger numbers that mean nothing.

The test in [test_lab.py](test_lab.py) does not check this case, so add your own: `value_iteration({"s": {"a": [(1, "s", 1)]}}, 1.0, 5)` must raise `ValueError`. The restriction $\gamma < 1$ is not a quirk of the code. It is what makes the value finite.

**Probabilities that do not sum to one.** A transition list such as $[(0.5, s, 1), (0.4, s, 1)]$ sums to $0.9$, not $1$. Here $0.5$ and $0.4$ are the two probabilities and $s$ is the next state. The code rejects it with `ValueError("invalid transition")`. That is the right response: a probability distribution with a missing $0.1$ is not a model, it is a typo, and planning on it would silently undervalue every action that uses it. The $10^{-9}$ tolerance exists only for floating-point dust, not for real gaps.

**A next state that does not exist.** If a transition points to a state that is not a key of the MDP, the code raises `ValueError` during validation, before any sweep runs. Without that check, the first sweep would crash with a `KeyError` halfway through building the new values — or worse, a sloppy implementation might silently treat the missing state as worth zero and return a plausible-looking wrong answer. Validate the model first, then plan.

**An empty transition list.** An action with no outcomes is not a valid action: it says nothing about what happens next, so its expected value is undefined. The code rejects it. Do not confuse this with a terminal state, which has no actions at all and is worth zero. An action that exists but leads nowhere is a broken model; a state with no actions is a finished episode.

**Too few sweeps.** This failure is silent, which makes it the most dangerous one. Nothing raises. The code returns a dictionary of numbers that look finished, but with $\gamma = 0.9$ and 10 sweeps the self-loop value is $6.513215599$ against a truth of $10$ — wrong by a third. The only defense is the residual check from Section 6: compute how much the values would change on one more sweep, and do not stop until that change is small. A fixed sweep count is a guess. A residual threshold is a measurement.

> **Common mistake.** Extracting a policy from values that have not converged, and trusting it. After one sweep of the chain in Section 3, $V(s_0) = 0$ and $V(s_1) = 1$, so a greedy policy at $s_0$ sees no reason to prefer any action — yet the true value of going to $s_1$ is $0.9$. Unconverged values can recommend arbitrary actions. Check the residual before you trust the policy, not after.

**The silent danger: the model is wrong.** Nothing in this chapter's code checks whether the transition probabilities match the real world. If the warehouse map says the left corridor is open and it is actually blocked, value iteration will confidently return the optimal policy for a warehouse that does not exist. Planning is only as good as the model, and a wrong model fails silently with a correct-looking answer. That is why Lesson 71 learns values from experience instead of trusting a map.

<a name="chapter-section-6"></a>

## 6. The hard question: why does it converge?

So far we have watched value iteration converge on examples. Now let us prove it, because the proof is short, and it explains both the speed of convergence and the stopping rule.

Define the Bellman operator $T$ by $T(V)(s) = \max_a \sum_{s'} P(s'|s, a)[r + \gamma V(s')]$. Here $T$ is the operator that maps one value function to the next, $V$ is a value function, $s$ is a state, $a$ is an action, $s'$ is a next state, $P(s'|s, a)$ is the transition probability, $r$ is the reward, and $\gamma$ is the discount factor. One sweep of value iteration is one application of $T$: $V_{k+1} = T(V_k)$, where $V_k$ is the value function after $k$ sweeps.

![Two value hills squeezed narrower by the discount factor toward the fixed point](../../docs/diagrams/textbook/70-contraction.svg)

**Figure 70.3.** Each sweep multiplies the gap between value landscapes by the discount factor γ, squeezing them toward the fixed point.

**The contraction.** Take two value functions $V$ and $W$. For any state $s$, the difference $T(V)(s) - T(W)(s)$ is a difference of two maxima, and a difference of maxima is at most the maximum of the differences: $|\max_a f(a) - \max_a g(a)| \leq \max_a |f(a) - g(a)|$. Here $f$ and $g$ are the action values under $V$ and $W$.

Each action value is an expectation over next states, so its difference is at most $\gamma$ times the largest difference between $V$ and $W$ anywhere. The result is the contraction inequality $\|T(V) - T(W)\|_\infty \leq \gamma \|V - W\|_\infty$, where $\|\cdot\|_\infty$ is the largest absolute difference over all states. One sweep shrinks the distance between any two value functions by a factor of $\gamma$.

Apply that inequality to $V_k$ and the true value $V^*$, which satisfies $T(V^*) = V^*$ because it is the fixed point. Then $\|V_{k+1} - V^*\|_\infty \leq \gamma \|V_k - V^*\|_\infty$, and repeating $k$ times gives $\|V_k - V^*\|_\infty \leq \gamma^k \|V_0 - V^*\|_\infty$. Here $V^*$ is the true optimal value function, $V_0$ is the starting guess, and $k$ is the number of sweeps.

Starting from zero, $\|V_0 - V^*\|_\infty$ is the largest true value, so the error after $k$ sweeps is at most $\gamma^k$ times the largest true value. Check it against Section 3: with $\gamma = 0.9$ and $V^* = 10$, the bound after 10 sweeps is $10 \times 0.9^{10} \approx 3.487$, and the actual error was $3.486784401$ — the bound is essentially tight here, because the self-loop attains the worst case at every state.

**The residual bound.** The error bound above needs $V^*$, which is what we are trying to compute, so it cannot be used as a stopping rule. The residual can. Define the residual $\delta = \|T(V) - V\|_\infty$, the largest change one more sweep would make. Here $\delta$ (delta) is the residual and $T(V)$ is one more sweep applied to $V$.

A short argument using the contraction inequality gives $\|V - V^*\|_\infty \leq \delta / (1 - \gamma)$, where $V$ is the current estimate, $V^*$ is the truth, $\delta$ is the residual, and $\gamma$ is the discount factor. The residual is measurable — it is just the change from the last sweep — and it bounds the unknown error.

That is the stopping rule: sweep until $\delta$ is small enough that $\delta / (1 - \gamma)$ is below your tolerance.

Check it on the numbers. For the self-loop with $\gamma = 0.9$ after 10 sweeps, $V_{10} = 6.513215599$, so one more sweep gives $T(V_{10}) = 1 + 0.9 \times 6.513215599 = 6.861894039$. The residual is $\delta = 6.861894039 - 6.513215599 = 0.34867844$, and the bound is $\delta / (1 - 0.9) = 3.4867844$.

The true error is $10 - 6.513215599 = 3.486784401$. The bound matches the error to seven decimal places — again because the self-loop is the worst case. After 3 sweeps the same check gives $V_3 = 2.71$, $T(V_3) = 3.439$, $\delta = 0.729$, a bound of $7.29$, and a true error of $7.29$.

The residual bound is not a loose safety margin here. It is the error, computed without knowing the answer.

> **Key idea.** Every sweep multiplies the error by $\gamma$. That single fact gives the convergence proof, the error bound, and the stopping rule. If you remember one piece of mathematics from this chapter, remember that one.

<a name="chapter-section-7"></a>

## 7. From code to a fixed point

Up to now we have talked about value iteration as code. It is useful to step back and describe it as a walk through value space, because the walk makes the design's promises explicit — and explicit promises can be tested.

Picture every possible assignment of values to states as one point in a large space. The true values $V^*$ are one point in that space. The Bellman operator $T$ is a map from the space to itself: it takes any point and moves it to a new point. Value iteration is the walk $V_0, V_1, V_2, \ldots$ produced by applying $T$ again and again.

The contraction inequality says $T$ is a shrinking map: it moves any two points closer together by a factor of $\gamma$ each time. A shrinking map on a complete space has exactly one fixed point, and every walk converges to it. That is the Banach fixed-point theorem, stated in one sentence, and it is the whole convergence story.

The walk also explains the chain delay from Section 3. Starting from zero, the walk begins at the origin of value space. After one sweep it has moved one step's worth of reward in every direction; after two sweeps, two steps' worth. Information travels one edge per sweep because each sweep only looks one transition ahead. The walk is not slow because the code is slow. It is slow because each step of the walk only sees one step of the future.

Once the walk has converged, the policy falls out for free. The greedy policy at state $s$ is $\pi(s) = \arg\max_a \sum_{s'} P(s'|s, a)[r + \gamma V^*(s')]$, where $\pi$ is the policy, $s$ is the state, $a$ is an action, $s'$ is a next state, $P(s'|s, a)$ is the transition probability, $r$ is the reward, $\gamma$ is the discount factor, and $V^*$ is the converged value function.

Here $\arg\max_a$ means "the action $a$ that makes the expression largest". In the two-action case from Section 3, the greedy policy picks action $a$, because $1 > 0.5$. Two warnings apply: ties need a rule, because several actions can share the maximum, and the policy is only as good as the values it was extracted from — Section 5 already showed that unconverged values recommend arbitrary actions.

<a name="chapter-section-8"></a>

## 8. The mathematics of the geometric series

Everything so far has been about the operator. Now step back and derive the self-loop values from scratch, because the derivation shows where the numbers in Section 3 come from — and where the finiteness condition lives.

The self-loop earns reward $1$ every step forever. Its value is the infinite sum $V = 1 + \gamma + \gamma^2 + \gamma^3 + \ldots$, where $\gamma$ is the discount factor and $\gamma^k$ is the discount applied to the reward $k$ steps away. This is a geometric series. Multiply both sides by $\gamma$: $\gamma V = \gamma + \gamma^2 + \gamma^3 + \ldots$.

Subtract: $V - \gamma V = 1$, so $V(1 - \gamma) = 1$ and $V = 1 / (1 - \gamma)$. Here $V$ is the value and $\gamma$ is the discount factor. With $\gamma = 0.5$, $V = 2$. With $\gamma = 0.9$, $V = 10$. With $\gamma = 0.99$, $V = 100$.

The division by $1 - \gamma$ is where the finiteness condition lives: it works only when $\gamma < 1$. When $\gamma = 1$, the subtraction gives $0 = 1$, which is false, and the series diverges — exactly the failure Section 5 warned about.

The iterates have a closed form too. After $k$ sweeps from zero, the value is the partial sum $V_k = 1 + \gamma + \ldots + \gamma^{k-1} = (1 - \gamma^k) / (1 - \gamma)$, where $V_k$ is the value after $k$ sweeps, $k$ is the sweep count, and $\gamma$ is the discount factor.

The error is $V - V_k = \gamma^k / (1 - \gamma) = \gamma^k V$. Check it: with $\gamma = 0.9$ and $k = 10$, $V_{10} = (1 - 0.9^{10}) / 0.1 = 6.513215599$, matching the code exactly. With $\gamma = 0.5$ and $k = 3$, $V_3 = (1 - 0.125) / 0.5 = 1.75$, matching Section 3.

The closed form is a teaching tool, not a replacement for the algorithm: it works only for this one-state MDP, while the algorithm works for any finite MDP.

Now generalize one step. For any finite MDP with rewards bounded by $R_{\max}$ in absolute value, the largest possible value is $R_{\max} / (1 - \gamma)$, where $R_{\max}$ is the largest absolute reward and $\gamma$ is the discount factor. That bound is the reason the error bound in Section 6 is finite: starting from zero, the initial error is at most $R_{\max} / (1 - \gamma)$, and every sweep multiplies it by $\gamma$.

With $R_{\max} = 1$ and $\gamma = 0.99$, the values can reach $100$ while the per-sweep shrinkage is only $1$ percent — which is why Section 9 counts 917 sweeps. The same $1 / (1 - \gamma)$ factor appears in the value scale, in the error bound, and in the residual bound. It is the most important number in the chapter after $\gamma$ itself.

![One hundred coins shrinking to a short bar worth 1/(1 − γ)](../../docs/diagrams/textbook/70-discount-tail.svg)

**Figure 70.4.** A hundred coins of future reward shrink under discounting to a short bar worth 1/(1 − γ).

<a name="chapter-section-9"></a>

## 9. The cost of sweeping

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what a sweep costs, and how many sweeps are needed.

**Cost per sweep.** One sweep visits every state, every action in that state, and every outcome of that action. If the MDP has $|S|$ states, $|A|$ actions per state, and at most $B$ outcomes per action, one sweep costs $O(|S| \cdot |A| \cdot B)$ operations, where $|S|$ is the number of states, $|A|$ is the number of actions, and $B$ is the branching factor.

Memory is $O(|S|)$: two value dictionaries, the old one and the new one, each holding one number per state. The synchronous update needs both dictionaries at once, which is the price of its order-independence from Section 4. An in-place update needs only one dictionary, but its result depends on the order states are visited, so the same code can return different intermediate values on different runs if the dictionary order changes.

**Number of sweeps.** The error after $k$ sweeps is at most $\gamma^k$ times the initial error, so reaching an error below $\epsilon$ needs $k \geq \log(\epsilon / V_{\max}) / \log(\gamma)$ sweeps, where $\epsilon$ (epsilon) is the target error, $V_{\max}$ is the largest true value, $k$ is the sweep count, and $\gamma$ is the discount factor.

For the self-loop with reward $1$ and target error $0.01$, the counts are 8 sweeps at $\gamma = 0.5$, 66 sweeps at $\gamma = 0.9$, and 917 sweeps at $\gamma = 0.99$. All three were verified against the code: at those sweep counts the returned values are $1.9921875$, $9.990449950492035$, and $99.99005800716175$, each within $0.01$ of the truth.

The sweep count grows like $1 / (1 - \gamma)$ as $\gamma$ approaches $1$: doubling the horizon roughly doubles the work, and the work is multiplied by the per-sweep cost above.

**When sweeps are not the answer.** Value iteration sweeps the whole state space, including states the agent will never visit. For a warehouse with a million shelves, that is wasteful. Two standard responses exist, and both are honest trade-offs rather than free wins. Asynchronous updates sweep only the states that matter — for example, states reachable from the start — but they lose the clean synchronous analysis.

Real-time dynamic programming updates only the states on the agent's actual trajectory, but its convergence guarantees are weaker. And when the state space is continuous or enormous, tabular values do not fit at all, which is where function approximation begins — a subject for later chapters. The algorithm in this chapter is the baseline everything else is measured against, not the final word.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-step quantity — the discount, the sweep cost — repeated across a horizon, becomes a structural problem. The response is also the same in both cases: do not just try harder. Change the structure — fewer sweeps through better stopping, fewer states through asynchrony, or a different representation entirely. That is what agent engineering is.

<a name="chapter-section-10"></a>

## 10. Value iteration, policy iteration, and Q-learning

Three methods sit on the same spectrum, and choosing between them is easier once you have seen value iteration working. They differ in one thing: what is updated, and how often the policy is extracted.

**Value iteration** updates values with the Bellman optimality operator and extracts the policy once, at the end: $V_{k+1} = T(V_k)$, where $T$ is the Bellman optimality operator and $V_k$ is the value function after $k$ sweeps. It is simple, it needs no policy at all during the run, and every sweep is cheap. Its weakness is the one this chapter measured: it can take many sweeps to converge when $\gamma$ is close to $1$, and it spends work on states nobody visits.

**Policy iteration** alternates two steps: evaluate the current policy exactly, then improve it greedily. Policy evaluation solves a linear system instead of iterating, so each round is expensive, but the number of rounds is usually small — often far smaller than the number of value-iteration sweeps. Its weakness is cost: exact evaluation on a large state space is a linear solve in $|S|$ unknowns, where $|S|$ is the number of states, which is impractical when $|S|$ is large.

Value iteration is the method you implement first. Policy iteration is the method you compare it against.

**Q-learning** (Lesson 71) learns the same action values without a model, one sampled transition at a time: $Q(s, a) \leftarrow Q(s, a) + \alpha[r + \gamma \max_{a'} Q(s', a') - Q(s, a)]$, where $Q$ is the action-value function, $\alpha$ (alpha) is the learning rate, $r$ is the sampled reward, $\gamma$ is the discount factor, $s'$ is the sampled next state, and $a'$ ranges over the actions in $s'$.

It needs no transition probabilities, but it pays for that freedom with sampling noise, a learning rate to tune, and convergence that is slower and noisier than planning. Use value iteration when the model is known and small. Use Q-learning when the model is unknown and must be learned from experience.

These three compose in history, not in code: value iteration is the planning baseline, policy iteration is its exact cousin, and Q-learning is what you get when the model is taken away. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** If you have the model, plan with it. If you do not have the model, learn from samples. Never pretend a learned estimate is a planned one, and never plan on a model you have not validated.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real planning runs.

> **Misunderstanding 1 — "The value is the reward."** No. The reward is one step; the value is the discounted future. A state with zero immediate reward can be worth $0.9$, as the chain in Section 3 showed, and a state with a large immediate reward can be worth little. Planning on rewards instead of values is the greedy robot's mistake.

> **Misunderstanding 2 — "More sweeps always help."** No. More sweeps help only until the residual is small. After 40 sweeps with $\gamma = 0.5$, the error is about $2 \times 10^{-12}$ — further sweeps change nothing the application can feel. Sweeps are a budget to spend where they matter, and the residual tells you where that is.

> **Misunderstanding 3 — "Value iteration learns."** No. Nothing here learns from experience. The model is given, and the algorithm is arithmetic on that model. Learning means updating from sampled transitions without knowing the probabilities, which is Lesson 71. Calling planning "learning" hides the fact that a wrong model produces a wrong plan with no warning.

> **Misunderstanding 4 — "A discount of $\gamma = 1$ just means caring about the far future."** No. With $\gamma = 1$ and any continuing positive reward, the value is infinite and the Bellman equation has no finite solution. Caring about the far future means $\gamma$ close to $1$, such as $0.99$, with the 917 sweeps that choice costs — not $\gamma = 1$.

> **Misunderstanding 5 — "The greedy policy from converged values is optimal, so the values must be exact."** No. The greedy policy can be optimal long before the values have converged: a policy only needs the right ranking of actions, not the right numbers. That is good news, but it cuts both ways — it also means a policy that looks right can come from values that are still far from the truth, so check the residual before you ship the policy, not after.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing values by hand before trusting code.

### Q1 · Beginner: one sweep by hand

**Question.** A state $s$ has two actions. Action $a$ goes to state $e$ with probability $0.5$ and reward $2$, and with probability $0.5$ and reward $0$. Action $b$ goes to $e$ with probability $1$ and reward $0.5$. State $e$ is terminal. With $\gamma = 0.9$ and all values starting at zero, what is $V(s)$ after one sweep? Here $\gamma$ is the discount factor and $V(s)$ is the value of $s$.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The value of $e$ is $0$, because $e$ has no actions. Action $a$ is worth $0.5 \times 2 + 0.5 \times 0 = 1$. Action $b$ is worth $1 \times 0.5 = 0.5$. The state value is the maximum: $\max(1, 0.5) = 1$. The discount factor does not appear in the arithmetic, because the next state's value is zero and $\gamma \times 0 = 0$.

**Answer.** $V(s) = 1$ after one sweep.

**What this teaches.** The first sweep is always the expected immediate reward. If you got $0.5$, you probably picked the safer action instead of the better one; the Bellman update takes the maximum over actions, not the average and not the safest.

</details>

### Q2 · Calculation: sweeps to a tolerance

**Question.** For the self-loop with reward $1$ every step, how many sweeps does it take for the error to drop below $0.01$ when $\gamma = 0.5$ and when $\gamma = 0.9$? Here $\gamma$ is the discount factor and the error is $|V_k - V^*|$, where $V_k$ is the value after $k$ sweeps and $V^*$ is the true value.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The error after $k$ sweeps is $V^* \times \gamma^k$, where $V^* = 1 / (1 - \gamma)$. For $\gamma = 0.5$, $V^* = 2$, so the condition is $2 \times 0.5^k < 0.01$, which gives $0.5^k < 0.005$ and $k \geq 8$: at $k = 7$ the error is $0.015625$, at $k = 8$ it is $0.0078125$.

For $\gamma = 0.9$, $V^* = 10$, so the condition is $10 \times 0.9^k < 0.01$, which gives $0.9^k < 0.001$ and $k \geq 66$: at $k = 65$ the error is about $0.0106$, at $k = 66$ it is about $0.00955$. Verify both against the code: after 8 sweeps with $\gamma = 0.5$ the code returns $1.9921875$, and after 66 sweeps with $\gamma = 0.9$ it returns $9.990449950492035$.

**Answer.** 8 sweeps at $\gamma = 0.5$; 66 sweeps at $\gamma = 0.9$.

**What this teaches.** The sweep count grows like $1 / (1 - \gamma)$. Raising $\gamma$ from $0.5$ to $0.9$ multiplies the work by eight, and raising it to $0.99$ multiplies it by more than a hundred. The discount factor is a compute budget decision as much as a modeling decision.

</details>

### Q3 · Coding: implement and test the guards

**Question.** Implement `value_iteration(mdp, gamma, steps)` and add tests for a bad discount, a bad probability sum, and the terminal-state value.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): validate the settings, validate every transition list, start from zero, and apply the synchronous Bellman update. The tests in [test_lab.py](test_lab.py) check convergence and the two-action case. Add three negative tests of your own. A discount of $\gamma = 1$ must raise `ValueError`, because the value would be infinite. Probabilities summing to $0.9$ must raise `ValueError`, because the model is not a distribution. And a terminal state must return exactly $0$, because it has no future.

```python
def test_bad_discount(self):
    with self.assertRaises(ValueError):
        value_iteration({"s": {"a": [(1, "s", 1)]}}, 1.0, 5)
def test_bad_probability_sum(self):
    with self.assertRaises(ValueError):
        value_iteration({"s": {"a": [(.5, "s", 1), (.4, "s", 1)]}}, 0.9, 1)
def test_terminal_is_zero(self):
    v = value_iteration({"s": {"a": [(1, "e", 1)]}, "e": {}}, 0.9, 5)
    self.assertEqual(v["e"], 0)
```

**What this teaches.** The guard clauses are part of the contract, not decoration. A test that only checks correct values cannot catch an implementation that silently accepts an impossible discount or a broken distribution. Negative tests — tests that something *must* fail — are how you prove the guards work.

</details>

### Q4 · Intermediate: synchronous versus in-place

**Question.** On the three-state chain from Section 3 ($s_0$ to $s_1$ with reward $0$, $s_1$ to $s_2$ with reward $1$, $s_2$ terminal, $\gamma = 0.9$), how many sweeps does a synchronous update need before $V(s_0)$ becomes nonzero? How many would a single in-place sweep need if states are visited in the order $s_2, s_1, s_0$? What if the order is $s_0, s_1, s_2$? Here $V$ is the value function and $\gamma$ is the discount factor.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Synchronous: after one sweep $V(s_1) = 1$ and $V(s_0) = 0$, because $s_0$ read the old $V(s_1) = 0$. After two sweeps $V(s_0) = 0.9$. So two sweeps. In-place in the order $s_2, s_1, s_0$: visiting $s_1$ writes $V(s_1) = 1$ immediately, and visiting $s_0$ afterwards reads the fresh $V(s_1) = 1$, giving $V(s_0) = 0.9$ in a single sweep.

In-place in the order $s_0, s_1, s_2$: visiting $s_0$ first reads the stale $V(s_1) = 0$, so $V(s_0) = 0$ after one sweep — the same as synchronous. The in-place result depends on visit order; the synchronous result does not.

**Answer.** Synchronous: 2 sweeps. In-place, order $s_2, s_1, s_0$: 1 sweep. In-place, order $s_0, s_1, s_2$: 2 sweeps.

**What this teaches.** In-place updates can be faster, but their speed is order-dependent, which makes them harder to test and harder to reason about. The teaching implementation chooses synchronous updates precisely because the result does not depend on dictionary order. Speed that depends on accident is not speed you can rely on.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that value iteration actually helps on a planning problem, rather than merely returning numbers?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Build a finite MDP with a known analytic optimum — the self-loop and the chain from Section 3 are the smallest examples; a small gridworld with a known shortest path is the next size up. Run value iteration with $\gamma = 0.5$, $0.9$, and $0.99$, and record the residual $\delta$, the bound $\delta / (1 - \gamma)$, and the true error against the analytic optimum after each sweep.

Extract the greedy policy at several sweep counts and report the first sweep at which the policy agrees with the optimal policy, separately from the first sweep at which the values are within $0.01$ of the truth. Then corrupt the model — change one transition probability by $0.1$ without telling the planner — and repeat, reporting how far the returned policy's true return falls below the optimum.

If the policy becomes optimal long before the values converge, say so; if a small model error causes a large policy error, say that too.

**Limits.** A gridworld with a known optimum establishes mechanism behavior, not production performance. It has a small state space, exact probabilities, and no model error except the corruption you inject. A real warehouse has a large state space, estimated probabilities, and model error everywhere. State these limits in the report, alongside the results, and do not present simulator numbers as evidence about a real robot. This is a reference experiment design, not a claim that it was run.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A state's value is its discounted future, and the best action is the one whose immediate reward plus discounted future value is biggest. Value iteration computes those values by applying the Bellman optimality operator again and again, starting from zero, one synchronous sweep at a time. Every sweep multiplies the error by $\gamma$, which proves convergence, gives the error bound $\gamma^k$ times the initial error, and gives the stopping rule through the residual bound $\delta / (1 - \gamma)$.

The discount factor sets both the value scale $1 / (1 - \gamma)$ and the sweep count, which grows to 8, 66, and 917 sweeps for an error below $0.01$ at $\gamma = 0.5$, $0.9$, and $0.99$. A terminal state is worth zero, a wrong model fails silently, and an unconverged policy should not be trusted.

And planning is not learning: it needs the model, and when the model is gone, Lesson 71 learns the same values from samples.

**Self-check.** Can you compute the self-loop value for $\gamma = 0.9$ after 3 sweeps without looking at the table? Can you derive the residual bound from the contraction inequality, including why the denominator is $1 - \gamma$? Can you explain why the chain needs two sweeps for the reward to reach the start state, and what changes with an in-place update?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 70-value-iteration --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into the contraction proof, residual-based stopping, and a sweep-count experiment across discount factors. Lesson 71 removes the model and learns action values from sampled transitions — the same Bellman idea, without the map.
