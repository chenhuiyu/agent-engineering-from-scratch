# One deadline for the whole call tree

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 06 and 20, especially the agent loop (Lesson 06) and retries (Lesson 20)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working deadline calculation and a concrete sense of what "remaining" means. Second pass: Sections 5–9, then read the [deep dive](DEEP_DIVE.md) and change one variable at a time. The mathematics in Sections 7 and 8 is the reason the code in Section 4 takes a minimum. Read them in that order and the minimum will feel earned rather than arbitrary.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a deadline](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the remaining-time calculation](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why one deadline, and not a timeout per call?](#chapter-section-6)
- [7. From code to a timeline](#chapter-section-7)
- [8. The mathematics of the shared budget](#chapter-section-8)
- [9. The cost of bounding every call](#chapter-section-9)
- [10. Deadline, per-call timeout, no timeout, circuit breaker](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a deadline

A task has 100 ms end to end and the caller used 80. Can the next service still use its own 50 ms timeout?

![Three-panel example: Keep the original deadline — 100 ms global budget — Don't restart the clock at each hop. / Compute the next cap — min(50, 100−80) = 20 ms — The local limit can only tighten it. / The deadline has passed — 0 ms remaining — Do not start the next call.](../../docs/diagrams/textbook/97-mobile-example.svg)
**Figure 97.1.** Do not start the next call.

Imagine you run a travel assistant, and a user asks it to plan a trip. The assistant calls a flight service, then a hotel service, then a car service, one after another. Each service is given a timeout of five seconds: if it does not answer in five seconds, the call fails and the assistant moves on. That sounds careful. Each call is bounded, so the whole task must be bounded too.

It is not. Three calls at five seconds each is fifteen seconds of waiting, and the user gave up after ten. The assistant is still working — politely, correctly, within every timeout — on a task nobody wants any more. Worse, the assistant may retry: the flight service is slow, so it tries again with a fresh five seconds, and then a third time, and the fifteen seconds becomes twenty-five. Every individual call respected its limit. The total ignored every limit, because no limit was ever placed on the total.

This is the exact point where a deadline is needed. A deadline is one absolute bound on the whole task, shared by every call inside it. Each call gets the smaller of its own local limit and the time remaining until the deadline. When the deadline passes, nothing new starts.

The idea is smaller than the hype suggests. You keep the calls. You keep the code that owns state, permission, and stopping. The one thing you change is where the timeout comes from: instead of each call carrying its own fresh limit, every call reads the same shared clock.

> **Key idea.** A timeout bounds one call. A deadline bounds the whole task. If you remember one sentence from this chapter, remember that one.

The rest of this chapter is the engineering that makes that sentence true: how the remaining time is computed, how retries share the same budget instead of resetting it, what happens when the deadline is already past, and — just as important — what a deadline cannot do, because a cancelled call is not proof that its effect stopped.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every timeout will look like a deadline.

### deadline

A deadline is an absolute point in time by which the whole task must finish. In symbols, the deadline is $D$, where $D$ is a timestamp on one shared clock. A deadline is not a duration: a duration says "this call may take five seconds", while a deadline says "everything must be done by 10:00:00". The task may start at any time, but it must end by $D$.

### monotonic clock

A monotonic clock is a clock that only moves forward, and never jumps. In symbols, the clock reading at a later moment is always greater than or equal to the reading at an earlier moment. A wall clock is not monotonic: it can jump forward or backward when the system time is adjusted, and a deadline read from a wall clock can move for reasons that have nothing to do with the task. A monotonic clock is the only clock a deadline may be read from.

### remaining time

The remaining time is how much of the budget is left: the deadline minus now. In symbols, the remaining time is $R = D - t$, where $D$ is the deadline, $t$ is the current clock reading, and $R$ is the time left. When $t$ reaches $D$, the remaining time is $0$, and when $t$ passes $D$, it is negative — which the code clamps to $0$, because a negative timeout is meaningless.

### local limit

The local limit is the most time one single call may take on its own. In symbols, the local limit is $L$, where $L$ is a duration in seconds. A call with a local limit of $5$ seconds may run for at most $5$ seconds, even if the deadline is an hour away. The local limit protects the task from one slow call; the deadline protects the user from many slow calls.

### reserve

A reserve is time set aside for work that must happen after the calls finish: cleanup, logging, writing the answer. In symbols, the reserve is $c$, where $c$ is a duration in seconds. A child call's timeout is the remaining time minus the reserve, so that the parent always keeps enough time to finish cleanly. A task that spends its whole budget on calls and leaves nothing for cleanup is a task that cannot report its own result.

Notice what is missing from these definitions. There is no mention of a particular service, a particular protocol, or a particular retry policy. That is deliberate. This chapter isolates one component — the computation of a child's timeout from a shared deadline — and studies it until it is boring. Retries, cancellation, and cross-service clocks are separate concerns, and Sections 5 and 10 say exactly how they interact with the deadline.

One more distinction, because it prevents a common confusion later: a **deadline** is shared across the whole call tree, while a **timeout** belongs to one call. A call tree with a deadline has one $D$ and many timeouts, each computed from that $D$. A call tree with only timeouts has many limits and no total, and its total wait is the sum of its parts. Section 6 makes this precise.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a single task go through the deadline calculation. The deadline is $D = 10$, where $D$ is the absolute deadline in seconds on the shared clock. The task makes calls at different times, and each call has its own local limit. Here is the whole run, with six calls — three that may proceed and three that must not start, each for a different reason.

![Race against the deadline](../../docs/diagrams/textbook/97-timeline-flag.svg)

**Figure 97.2.** One deadline, six calls. Each call gets the smaller of its local limit and the time left.

Walk through the table slowly, because every later section refers back to these rows. Every number below is the actual output of [solution.py](solution.py), not a prediction.

| Deadline $D$ | Now $t$ | Local limit $L$ | Remaining $R$ |
|---|---|---|---|
| 10 | 8 | 5 | 2 |
| 10 | 2 | 3 | 3 |
| 10 | 11 | 5 | 0 |
| 10 | 10 | 5 | 0 |
| 10 | 9.5 | 5 | 0.5 |
| 2 | 1.4 | 1 | 0.6 |

Three things in this table deserve attention.

First, **the first row is the whole chapter**. At now $t = 8$ with deadline $D = 10$, the remaining time is $10 - 8 = 2$ seconds, and the local limit is $5$ seconds. The call gets $2$ seconds, not $5$, because the deadline is nearer than the local limit. The minimum is doing the work: it takes the tighter of the two constraints, and the tighter one here is the deadline.

Second, **the second row shows the local limit binding instead**. At now $t = 2$ with deadline $D = 10$, the remaining time is $8$ seconds, and the local limit is $3$ seconds. The call gets $3$ seconds, because the local limit is tighter. The minimum takes the smaller of the two in both directions, and which one binds depends on where the call sits in the task. Early calls are usually bound by their local limit. Late calls are usually bound by the deadline.

Third, **the third and fourth rows show the stop**. At now $t = 11$, the deadline has already passed, and the remaining time is $10 - 11 = -1$, which the code clamps to $0$. At now $t = 10$, the deadline is exactly now, and the remaining time is $0$.

In both cases the answer is $0$, and $0$ means: do not start the call. A timeout of zero is not a very short call. It is an instruction not to call at all. The caller must check for $0$ and skip the work, not issue a call that is already out of time.

The last row is the [deep dive](DEEP_DIVE.md)'s worked example, and it shows the reserve in action. The root budget is $D = 2$ seconds, the first retrieval took $1.4$ seconds, and the local cap is $1$ second. The remaining time is $2 - 1.4 = 0.6$ seconds, so the child gets $0.6$ seconds.

If the parent must also reserve $0.1$ seconds for cleanup, the child's timeout becomes $0.6 - 0.1 = 0.5$ seconds. The reserve is subtracted after the minimum, not before it: first cap the call by the deadline, then hold back the cleanup time. The arithmetic is decimal arithmetic here; the floating-point computation returns $0.6000000000000001$ for the remaining time and $0.5000000000000001$ after the reserve, and Section 5 explains why that dust does not matter and when it does.

The lab tests in [test_lab.py](test_lab.py) check three of these rows directly: $(10, 8, 5)$ gives $2$, $(10, 2, 3)$ gives $3$, and $(10, 11, 5)$ gives $0$. Run the full table yourself against [solution.py](solution.py) and confirm that each row comes out as shown.

<a name="chapter-section-4"></a>

## 4. Building the remaining-time calculation

Here is the complete calculation. It is four lines long, and you should read every one of them, because there is nothing else hiding behind it — no network call, no thread, no hidden state.

```python
def remaining(deadline, now, local_limit):
    import math
    if not all(math.isfinite(x) for x in (deadline, now, local_limit)) or local_limit < 0:
        raise ValueError("invalid time")
    return max(0., min(local_limit, deadline - now))
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`import math` brings in the standard library mathematics module, used for exactly one purpose here: the finiteness check. The import sits inside the function, which is the style of this codebase's reference implementations — the function carries its own dependency rather than relying on module-level state.

The guard clause checks the inputs before any arithmetic happens. It has two conditions, joined by `or`, and either one is enough to raise:

- `not all(math.isfinite(x) for x in (deadline, now, local_limit))` rejects any input that is infinite or not a number. Here `math.isfinite(x)` is true only when $x$ is an ordinary finite number, and `all(...)` requires it for all three inputs. An infinite deadline would mean "never stop", and a not-a-number now would mean the subtraction has no answer. Both are rejected before they can poison the computation. The battery run verified this: an infinite deadline, a not-a-number now, and two infinities all raise `ValueError`.
- `local_limit < 0` rejects a negative local limit. A negative limit would mean "this call may take less than no time", which is meaningless, and the guard refuses it. Note what the guard does not reject: a deadline in the past, or a now later than the deadline. Those are not errors. They are the normal case of an expired budget, and the function answers them with $0$ instead of raising.

The last line is the whole calculation: `return max(0., min(local_limit, deadline - now))`. Read it from the inside out. `deadline - now` is the remaining time $R = D - t$, where $D$ is the deadline and $t$ is now. `min(local_limit, ...)` takes the smaller of the local limit and the remaining time: the call gets whichever constraint is tighter. `max(0., ...)` clamps the result at zero from below: if the remaining time is negative, the answer is $0$, not a negative number.

The result is a number in seconds, and it is the timeout the child call should use.

Notice the types. When all three inputs are integers, the result is an integer: `remaining(10, 8, 5)` returns the integer $2$. When the remaining time is negative, the result is the float $0.0$, because the clamp uses the float literal `0.`. When the inputs are floats, the result is a float, with floating-point dust: `remaining(2, 1.4, 1)` returns $0.6000000000000001$, not the decimal $0.6$. The function does not round, and Section 5 explains why that is a deliberate choice.

### Trying it with the table

Run the six rows from Section 3 through the function and check that the answers match your hand reading:

```python
assert remaining(10, 8, 5) == 2
assert remaining(10, 2, 3) == 3
assert remaining(10, 11, 5) == 0
assert remaining(10, 10, 5) == 0
assert remaining(10, 9.5, 5) == 0.5
assert remaining(2, 1.4, 1) == 0.6000000000000001
```

These assertions are the contract, written as checks. The last one deserves a pause: it asserts the floating-point value $0.6000000000000001$, not the decimal $0.6$, because that is what the code actually returns. If your implementation in [exercise.py](exercise.py) passes them, it agrees with the hand reading. Run them with `python scripts/check.py 97-deadline-propagation --exercise`.

### What this code is not

This is not a scheduler. Nothing here runs a call, waits for it, or cancels it. This is not a clock: the function takes `now` as an argument and never reads the time itself, so the caller decides which clock to use — and the caller must use a monotonic one. And this is not a retry policy: the function computes one timeout for one call, and it says nothing about what happens when that call fails.

That spareness is the point. When you later use a real deadline library, it will do many things at once: read the clock, propagate the deadline across services, cancel on expiry. Each of those features will be easier to understand because you have already seen the four lines underneath. The library adds plumbing. It does not change the formula.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A calculation that only works when the inputs are clean is a demo. The interesting part of the design is the failure modes, because a runtime meets far more confusing inputs in production than clean ones. There are five failure modes in this chapter, and two silent dangers outside the code.

**The negative local limit.** A local limit of $-1$ raises `ValueError` before any arithmetic. The test in [test_lab.py](test_lab.py) checks exactly this: `remaining(1, 0, -1)` must raise. A negative limit is not a short call. It is a meaningless input, and the guard fails loudly rather than returning a negative timeout that a caller might misread as "no limit".

**The non-finite input.** An infinite deadline, an infinite now, or a not-a-number anywhere raises `ValueError`. An infinite deadline would mean the task never ends, which defeats the purpose of having a deadline at all. A not-a-number now would make the subtraction meaningless. The guard exists so that a broken caller fails loudly at the calculation, instead of quietly computing a timeout from garbage.

**The expired deadline.** A deadline in the past is not an error. The function returns $0$, and the caller must not start the call. The failure mode here is not in the function but in the caller: a caller that ignores a $0$ result and issues the call anyway has defeated the deadline by not reading it. Every call site must check for $0$ and skip the work. The function can compute the answer. It cannot enforce it.

**The floating-point dust.** The function returns $0.6000000000000001$ where decimal arithmetic says $0.6$, because $1.4$ cannot be represented exactly in binary floating point. For a timeout, the dust is harmless: a call limited to $0.6000000000000001$ seconds behaves the same as one limited to $0.6$ seconds. The dust matters only when the code compares the result for exact equality — which is why the assertion in Section 4 writes the dusty value out in full — or when the code subtracts two nearly equal times and the dust becomes a large fraction of the answer.

Do not round the result to hide the dust. Rounding would trade a visible, harmless error for an invisible one. State the value as computed, and compare timeouts with a tolerance when equality matters.

**The wrong clock.** The function takes `now` as an argument, so it cannot check which clock produced it. A caller that passes a wall-clock reading has built a deadline that can move: if the system time jumps backward, the remaining time grows, and a task that should have ended keeps running. If the system time jumps forward, the remaining time collapses, and a healthy task is killed. The function is correct for any `now` it is given. The system is correct only when `now` comes from a monotonic clock.

> **Common mistake.** Resetting the timeout on retry. A call that fails and is retried with a fresh local limit of $5$ seconds has consumed its first $5$ seconds plus a new $5$ seconds, and a third attempt adds a third $5$ seconds. Three attempts at $5$ seconds each is $15$ seconds of waiting against a $10$-second deadline. The retry must recompute the remaining time from the same deadline — `remaining(D, now, 5)` with the new `now` — so that each attempt gets a smaller timeout, and the attempts stop when the remaining time reaches $0$. A retry that resets its timeout is not a retry. It is a new task that forgot the old one's budget.

**The silent danger: cancellation is not undo.** A call that is cancelled when its timeout expires may still have taken effect on the remote side. The cancellation stops the waiting, not the work: the server may have received the request, executed it, and be unable to report back because the client stopped listening.

A cancelled write is an unknown effect, and the correct response is reconciliation — query the service with a stable operation ID and ask what happened — not a blind retry. Section 7 returns to this, because it is the same unknown-effect state that Lesson 96's saga must handle.

**The silent danger: clocks across services.** A deadline is an absolute point on one clock. Two services have two clocks, and their readings differ. A deadline of $D = 10$ on the caller's clock means nothing on the callee's clock unless the two clocks agree, and they never agree exactly.

The honest way to cross a service boundary is to send the *remaining* time — a duration, not an absolute timestamp — or to use a protocol-defined deadline field that the transport understands, and to account for the transport time in both directions. A service that receives "you have $2$ seconds left" can act on it. A service that receives "stop at 10:00:00" must first ask whose 10:00:00 that is.

<a name="chapter-section-6"></a>

## 6. The hard question: why one deadline, and not a timeout per call?

So far the rule has been "every call reads the same shared deadline". Now let us ask why the rule has to be that strict, because the strictness is the whole design, and it is worth proving rather than asserting.

Start with the two candidate designs. Let the task make $m$ calls, where $m$ is the number of calls, and let each call have the same local timeout $t$, where $t$ is a duration in seconds. The two designs are:

- **Per-call timeouts:** each call gets a fresh timeout $t$, and the task's total wait is the sum of the calls.
- **Shared deadline:** the task has one deadline $D$, and each call gets $\min(t, D - \text{now})$.

Now compute the worst total wait under each design. This is the arithmetic that decides the question, and it takes one line per design.

Under per-call timeouts, the worst total is the sum of the individual timeouts. With $m$ calls each timing out at $t$ seconds, the total is:

$$W_{\text{per-call}} = m \times t$$

Here $W_{\text{per-call}}$ is the worst total wait with per-call timeouts, $m$ is the number of calls, and $t$ is the per-call timeout. With the chapter's numbers — $m = 5$ calls and $t = 5$ seconds — the worst total is $5 \times 5 = 25$ seconds. The user who waited $10$ seconds has been waiting two and a half times as long as they agreed to, and every call respected its limit.

The total grows linearly with the number of calls, and the number of calls is decided at run time by the agent, so the total is unbounded in exactly the way that matters.

Under a shared deadline, the worst total is the deadline itself. Every call ends by $D$ — because each call's timeout is capped by the remaining time — so the task ends by $D$ as well, no matter how many calls it makes:

$$W_{\text{shared}} = D$$

Here $W_{\text{shared}}$ is the worst total wait with a shared deadline and $D$ is the deadline. With $D = 10$ seconds, the worst total is $10$ seconds, whether the task makes one call or fifty. The total does not grow with the number of calls, because the calls share one budget instead of each carrying their own.

> **Key idea.** Per-call timeouts bound the parts and leave the total unbounded. A shared deadline bounds the total and lets the parts divide it. The difference between a sum and a cap is the difference between a hope and a guarantee. No per-call tuning fixes this, because the problem is not the size of the timeout — it is that each fresh timeout is a new budget, and the budgets add.

![Two budgets](../../docs/diagrams/textbook/97-two-budgets.svg)

**Figure 97.3.** Five fresh timeouts stack past the user's patience. One shared deadline fits under it.

There is a second argument, and it is about retries. Under per-call timeouts, a retry is a new budget: a call that times out at $5$ seconds and is retried with a fresh $5$ seconds has spent $10$ seconds on one logical operation, and a second retry makes it $15$.

Under a shared deadline, a retry recomputes the remaining time, so the second attempt gets less than the first, the third gets less than the second, and the attempts stop when the remaining time reaches $0$. The deadline turns retries from a multiplier into a divider: the same budget, split across attempts, instead of a new budget per attempt.

With $D = 2$ seconds and a local cap of $1$ second, three attempts cannot spend $3$ seconds — they share $2$ seconds, and the third attempt gets nothing at all.

One objection deserves an answer: does the shared deadline make the task too eager to give up? A call that starts with $0.1$ seconds left will almost certainly fail, and starting it at all wastes $0.1$ seconds of work on a call that cannot finish. That is a real cost, and the honest answer is a threshold: do not start a call whose remaining time is below the smallest useful duration for that call.

But note what that threshold is: a rule about when to stop starting calls, applied on top of the deadline, not instead of it. The deadline still bounds the total. The threshold only decides whether the last sliver of budget is worth spending.

<a name="chapter-section-7"></a>

## 7. From code to a timeline

Up to now we have talked about the deadline as code. It is useful to step back and describe it as a timeline, because the timeline makes the design's promises explicit — and explicit promises can be tested.

Represent the task as a sequence of calls on one clock. Let $D$ be the deadline, let $t_0$ be the time the task starts, and let $t_i$ be the time the $i$-th call starts, where $i$ counts from $1$. Each call's timeout is $R_i = \max(0, \min(L_i, D - t_i))$, where $L_i$ is the $i$-th call's local limit and $R_i$ is the timeout it actually gets. The timeline's promises are:

| Event | Condition | Invariant |
|---|---|---|
| Call starts | $R_i > 0$ | No call starts after the deadline |
| Call runs | timeout $R_i$ | Call ends by $t_i + R_i \leq D$ |
| Call fails, retry | recompute $R$ | Retry shares the same deadline |
| Reserve held back | $R_i - c$ | Cleanup keeps its time |
| Deadline reached | $R = 0$ | Nothing new starts; report honestly |

Read the invariant column as a list of promises. Each one is a property you can write a test for. "No call starts after the deadline" is a test: compute the remaining time at $t = 11$ with $D = 10$ and check that it is $0$. "Call ends by $D$" is a test: start a call at $t = 8$ with $D = 10$ and check that its timeout is at most $2$. "Retry shares the same deadline" is a test: run two attempts against one deadline and check that their total is at most $D$. The timeline turns good intentions into checkable facts.

The timeline also makes one thing visible that the code hides: the calls are sequential here, but the same formula governs parallel calls. If two calls run at the same time, each gets the same remaining time, and each ends by $D$. Parallelism does not change the bound — it only spends the same budget on two things at once. The deadline caps the end time, not the amount of work, and parallel calls are a way to fit more work under the same cap, not a way around it.

The reserve deserves a second look, because it is where the timeline meets the real world. A task that spends its whole budget on calls has no time left to write its answer, log its result, or release its resources. The reserve $c$ is subtracted from the child's timeout, so the child gets $R_i - c$ and the parent keeps $c$ for itself.

In the [deep dive](DEEP_DIVE.md)'s example, $D = 2$, the first retrieval took $1.4$ seconds, and the reserve is $c = 0.1$ seconds, so the child gets $0.6 - 0.1 = 0.5$ seconds. The parent's cleanup is not a favour the child does. It is a debt the child pays before it starts.

Production needs one more element than this chapter's timeline. A call can be cancelled when its timeout expires, and the timeline needs a CANCELLED state for the caller and an UNKNOWN_EFFECT state for the work itself: the caller stopped waiting, but the server may still be working. The correct response to UNKNOWN_EFFECT is reconciliation — query the service with a stable operation ID, find out what happened, and only then decide whether to retry.

Retrying blindly can do the work twice. The state exists so that the code has somewhere to put its uncertainty instead of hiding it. The [deep dive](DEEP_DIVE.md) extends the timeline with exactly this case.

<a name="chapter-section-8"></a>

## 8. The mathematics of the shared budget

Everything so far has been about one task. Now step back and prove the bound, because the proof is where the minimum earns its keep, and it is short enough to check by hand.

Start with one call. The call starts at time $t$, where $t$ is the current clock reading, and its timeout is $R = \max(0, \min(L, D - t))$, where $L$ is the local limit and $D$ is the deadline. The call ends by $t + R$, and we claim that $t + R \leq D$ — that the call always ends by the deadline. Prove it by cases.

**Case 1: the local limit binds.** Suppose $\min(L, D - t) = L$, which happens when $L \leq D - t$. Then $R = L$, and the call ends by $t + L$. Since $L \leq D - t$, adding $t$ to both sides gives $t + L \leq D$. The call ends by the deadline.

**Case 2: the deadline binds.** Suppose $\min(L, D - t) = D - t$, which happens when $D - t < L$. Then $R = D - t$, and the call ends by $t + (D - t) = D$. The call ends exactly at the deadline.

**Case 3: the deadline has passed.** Suppose $D - t \leq 0$. Then $\min(L, D - t) \leq 0$, and $\max(0, \ldots)$ gives $R = 0$. The call does not start, and "ends by the deadline" is true because nothing happens after it.

In all three cases, one call ends by $D$. That is the base of the induction. Now the induction step: suppose the first $i$ calls all ended by $D$, and consider call $i + 1$. It starts at some time $t_{i+1}$, and its timeout is computed from the same $D$ and the new $t_{i+1}$.

The same three cases apply, with the new start time, and the call ends by $D$. By induction, every call in the task ends by $D$, no matter how many calls there are. The total wait is at most $D - t_0$, where $t_0$ is the time the task started. That is the guarantee, proved, not asserted.

Now the retry arithmetic. Suppose a call with local limit $L$ fails and is retried $k$ times, where $k$ is the number of attempts. Under per-call timeouts, the total wait is $k \times L$: each attempt gets a fresh $L$. With $L = 1$ second and $k = 3$ attempts, the total is $3 \times 1 = 3$ seconds.

Under a shared deadline $D = 2$ seconds, the total is at most $D = 2$ seconds, because the attempts share the budget: the first attempt gets at most $1$ second, the second gets what remains, and the third gets nothing if the budget is gone. The overshoot under per-call timeouts is $k \times L - D = 3 - 2 = 1$ second — one second of waiting the user never agreed to, from a single retried call.

The same arithmetic scales. Five calls with a local limit of $5$ seconds each, under per-call timeouts, wait at most $5 \times 5 = 25$ seconds against a $10$-second deadline — an overshoot of $25 - 10 = 15$ seconds. Under the shared deadline, the same five calls wait at most $10$ seconds. The ratio is the point: the per-call total grows with the number of calls, and the shared total does not. The minimum in the code is the mechanism that turns the sum into the cap.

One more count, because it shows the reserve in numbers. With $D = 2$, a first retrieval of $1.4$ seconds, a reserve of $c = 0.1$ seconds, and a local cap of $L = 1$ second, the child's timeout is:

$$R = \max(0, \min(1, 2 - 1.4)) - 0.1 = 0.6 - 0.1 = 0.5$$

Here $R$ is the child's timeout in seconds, $1$ is the local cap, $2$ is the deadline, $1.4$ is the time already spent, $0.6$ is the remaining time, and $0.1$ is the reserve. The child gets half a second, and the parent keeps a tenth of a second to finish cleanly.

The numbers are decimal arithmetic; the floating-point computation returns $0.5000000000000001$, and Section 5 already said the dust does not matter for a timeout. What matters is the structure: the minimum caps the call, and the reserve is subtracted after it.

![Number line staircase](../../docs/diagrams/textbook/97-number-line.svg)
**Figure 97.4.** Five steps climb the number line from 0 to 10 and stop exactly at the flag: each step is only as tall as the time its call has left.

<a name="chapter-section-9"></a>

## 9. The cost of bounding every call

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what a deadline costs, and what it costs not to have one.

Look again at the code. Every call to `remaining` does one subtraction, one minimum, and one maximum: three arithmetic operations on three numbers. The work is $O(1)$, where $O(1)$ means constant time regardless of how many calls the task makes or how long the task runs. The function keeps no state between calls: no counter, no log, no clock of its own. Its memory cost is $O(1)$ as well. A million calls cost a million subtractions and no retained memory. The deadline is the cheapest guarantee in this course.

Now compare that with the cost of not having one. A task with per-call timeouts and retries can wait $25$ seconds against a $10$-second expectation, and the user who gave up after $10$ seconds has been paying for $15$ seconds of work nobody wants. The cost is not measured in arithmetic operations.

It is measured in a user who stops trusting the assistant to finish on time, and in a bill for compute that produced nothing anyone read. The deadline's cost is constant and tiny; the cost of its absence grows with the number of calls and is paid all at once, in waiting.

The honest comparison is not deadline versus no deadline. It is this calculation versus the heavier machinery that production needs around it: a clock that is actually monotonic, a transport that carries the deadline across services, a cancellation mechanism that stops work when the deadline passes, and a reconciliation path for the effects that may have happened anyway.

That machinery costs more — a deadline field in every request, a cancellation token in every handler, an operator who reads the timeouts — and it is necessary, because the four lines in this chapter compute a number and cannot enforce it. But the machinery's cost does not make the calculation redundant.

The calculation is the cheap check that runs first and tells each call how long it may run.

<a name="chapter-section-10"></a>

## 10. Deadline, per-call timeout, no timeout, circuit breaker

Four mechanisms sit on the same spectrum, and choosing between them is easier once you have seen the shared deadline working. They differ in one thing: what they bound, and what they cost when they are wrong.

A **shared deadline** bounds the total wait: every call ends by $D$, no matter how many calls there are. It guarantees the total, and it costs the discipline of propagating one value through the whole call tree, including across services. Use it whenever the task has a user waiting, which is almost always.

A **per-call timeout** bounds one call: each call gets at most $t$ seconds, and the total is the sum of the calls. It guarantees nothing about the total, and it costs nothing to implement, because every call site already has its own timeout. Use it as a component inside a deadline — the local limit $L$ in the formula — never as the whole design. A task with only per-call timeouts is a task with no total bound.

**No timeout** bounds nothing: a call waits until the service answers, however long that takes. It guarantees nothing, and it costs the least to write and the most to run, because one hung service can hold the whole task forever. Do not use it for any call that touches a network. A timeout of zero is a refusal to call. An absent timeout is a refusal to stop.

A **circuit breaker** bounds the future: after a run of failures, it stops calling a service for a while, so that a failing service is not hammered with retries. It guarantees nothing about any single task's total wait, and it costs a state machine — closed, open, half-open — and a policy for when to try again. Use it beside the deadline, not instead of it: the deadline bounds this task, and the breaker protects the next task from a service that is already down.

These four compose in layers, not in competition: a shared deadline for the total, a per-call timeout as the local limit inside it, and a circuit breaker for the service's health across tasks. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Bound the total first, the parts second, and the future third. A task with a deadline and no per-call timeout can be held hostage by one slow call. A task with per-call timeouts and no deadline can be held hostage by many slow calls. A task with neither is not a task. It is a wait.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real waiting.

> **Misunderstanding 1 — "A five-second timeout on each call means the task takes at most five seconds."** No. It means each call takes at most five seconds. Five calls take at most twenty-five. The total is the sum, and the sum is the number the user feels.

> **Misunderstanding 2 — "A retry gets a fresh timeout."** No. A retry shares the same deadline, so it gets a smaller timeout than the first attempt — whatever remains. A retry with a fresh timeout is a new budget, and new budgets add. Section 5 showed the arithmetic: three attempts at one second each is three seconds against a two-second deadline.

> **Misunderstanding 3 — "A remaining time of zero means a very short call."** No. Zero means do not start the call. A call that starts with no time left cannot finish, and starting it wastes the cleanup reserve on work that was already out of time. Check for zero and skip the work.

> **Misunderstanding 4 — "Cancelling a call undoes its effect."** No. Cancelling stops the waiting, not the work. The server may have executed the request and be unable to report back. A cancelled write is an unknown effect, and it needs reconciliation by querying the service, not a blind retry.

> **Misunderstanding 5 — "A deadline on my clock works on every service."** No. A deadline is an absolute point on one clock, and two services have two clocks. Across a boundary, send the remaining time — a duration — or use a protocol-defined deadline field, and account for the transport time. A service that receives an absolute timestamp from another clock must first ask whose clock it is.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing the remaining time by hand before trusting code.

### Q1 · Beginner: read the remaining time

**Question.** The deadline is $D = 10$. A call starts at now $t = 8$ with local limit $L = 5$. What timeout does it get? A second call starts at now $t = 2$ with local limit $L = 3$. What timeout does it get? Here $D$ is the deadline, $t$ is now, and $L$ is the local limit.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The first call's remaining time is $D - t = 10 - 8 = 2$ seconds, and the local limit is $5$ seconds. The timeout is $\min(5, 2) = 2$ seconds, and the clamp at zero does not bind. The second call's remaining time is $D - t = 10 - 2 = 8$ seconds, and the local limit is $3$ seconds. The timeout is $\min(3, 8) = 3$ seconds. In the first call the deadline binds; in the second the local limit binds.

**Answer.** $2$ seconds and $3$ seconds.

**What this teaches.** The minimum takes the tighter constraint in both directions. If you answered $5$ for the first call, you forgot the deadline. If you answered $8$ for the second, you forgot the local limit.

</details>

### Q2 · Calculation: the retry overshoot

**Question.** A task has deadline $D = 2$ seconds. One call has local limit $L = 1$ second and is attempted $k = 3$ times. What is the total wait under per-call timeouts? What is it under a shared deadline? What is the overshoot? Here $D$ is the deadline, $L$ is the local limit, and $k$ is the number of attempts.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Under per-call timeouts, each attempt gets a fresh $1$ second, so the total is $k \times L = 3 \times 1 = 3$ seconds. Under a shared deadline, every attempt is capped by the remaining time, so the total is at most $D = 2$ seconds: the first attempt gets at most $1$ second, the second gets what remains, and the third gets nothing if the budget is gone.

The overshoot is $k \times L - D = 3 - 2 = 1$ second — one second of waiting the user never agreed to, from a single retried call.

**Answer.** $3$ seconds under per-call timeouts, at most $2$ seconds under a shared deadline, overshoot $1$ second.

**What this teaches.** A retry is a multiplier under per-call timeouts and a divider under a shared deadline. If you answered $2$ seconds for the per-call case, you were already sharing the budget without noticing.

</details>

### Q3 · Coding: implement and test the calculation

**Question.** Implement `remaining(deadline, now, local_limit)` and add tests for the two rows in Q1 plus one invalid input.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): reject non-finite inputs and a negative local limit with `ValueError`, then return `max(0., min(local_limit, deadline - now))`. The tests in [test_lab.py](test_lab.py) check `remaining(10, 8, 5) == 2`, `remaining(10, 2, 3) == 3`, `remaining(10, 11, 5) == 0`, and the invalid input `remaining(1, 0, -1)` raising `ValueError`. Add a test of your own for the expired deadline:

```python
def test_exactly_at_deadline(self):
    self.assertEqual(remaining(10, 10, 5), 0)
```

**What this teaches.** The boundary is part of the contract, not an afterthought. A test that only checks the middle of the range cannot catch an implementation that returns a negative timeout at the deadline, or that raises where it should return $0$. Boundary tests — exactly at the deadline, just past it, zero local limit — are how you prove the clamp works.

</details>

### Q4 · Intermediate: reserve the cleanup time

**Question.** The root budget is $D = 2$ seconds, the first retrieval took $1.4$ seconds, the cleanup reserve is $c = 0.1$ seconds, and the child call's local cap is $L = 1$ second. What timeout does the child get? Show the arithmetic, and say where the reserve is subtracted. Here $D$ is the deadline, $c$ is the reserve, and $L$ is the local limit.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The remaining time is $D - t = 2 - 1.4 = 0.6$ seconds, where $t = 1.4$ is the time already spent. The minimum with the local cap gives $\min(1, 0.6) = 0.6$ seconds. The reserve is subtracted after the minimum: $0.6 - 0.1 = 0.5$ seconds. The child gets $0.5$ seconds, and the parent keeps $0.1$ seconds to finish cleanly. The floating-point computation returns $0.5000000000000001$; the decimal arithmetic says $0.5$, and the difference is the dust from Section 5, harmless for a timeout.

**Answer.** $0.5$ seconds, with the reserve subtracted after the minimum.

**What this teaches.** The order matters: cap first, then reserve. If you subtracted the reserve before the minimum, a call with a small local limit would lose cleanup time it never needed to spend, and a call with a large local limit would keep the same answer either way. Cap first, reserve second, and the parent always keeps its time.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that the shared deadline actually helps, rather than merely changing the numbers?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Build a fake clock and nested sequential and parallel calls, with a fixed root deadline and known service latencies. Freeze a workload that covers fast success, slow success, a permanently slow service, a retry that would overshoot, and a cancellation mid-call. Run two coordinators against the same workload and the same seed: per-call timeouts, where each call gets its local limit, and the shared deadline from [solution.py](solution.py), where each call gets the remaining time.

For each run, record the total elapsed time, whether it exceeded the root deadline, the number of calls started after the deadline, and the number of premature timeouts — calls that were cut off while the service would have answered shortly after. The shared deadline should show zero total overruns and zero late starts, while the per-call design should show overruns that grow with the number of calls and retries.

Then inject the cancellation case: a write that is cancelled after sending, and show that neither design can prove the effect stopped — only a reconciliation query can. That second result is the honest limit of the chapter: it proves the deadline bounds the waiting, not the effects.

**Limits.** A fake clock establishes mechanism behavior, not production latency. It has no real network, no real clock skew, no real services with variable latencies, and no measurement of the transport that must carry the deadline across services. A real deployment needs deadline propagation in its protocol, cancellation in its handlers, and online evaluation against its own latency objectives — none of which a frozen workload can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A timeout bounds one call, and a deadline bounds the whole task: each call gets the smaller of its local limit and the time remaining until the deadline, and no call starts when the remaining time is zero. The remaining time is $R = \max(0, \min(L, D - t))$, where $D$ is the deadline, $t$ is now, $L$ is the local limit, and $R$ is the timeout the call actually gets.

Per-call timeouts bound the parts and leave the total unbounded — five calls at five seconds is twenty-five seconds — while a shared deadline bounds the total at $D$ no matter how many calls there are, which the induction in Section 8 proves. A retry shares the same deadline, so each attempt gets less than the last, and the attempts stop when the remaining time reaches zero.

The deadline is read from a monotonic clock, the cleanup reserve is subtracted after the minimum, and the calculation costs constant time and no memory. And a deadline bounds the waiting, not the effects: a cancelled call may still have happened, and only reconciliation can say what it did.

**Self-check.** Can you explain the inputs, the state, the outputs, and the stop condition without naming a framework? Can you prove that every call ends by the deadline, and what you would change? Can you write a new assertion, add it to the tests, and show it failing on an incorrect implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 97-deadline-propagation --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into end-to-end latency budgets and cancellation trees. Lesson 98 turns from bounding the time to bounding the wait between events — stream latency, where the deadline meets the clock tick by tick.
