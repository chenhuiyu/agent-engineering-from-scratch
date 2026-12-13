# Retries: trying again without making things worse

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 03 and 06, especially async resilience and the agent loop

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have computed a retry delay by hand and in code, and you will know exactly when the answer is "do not wait at all". Second pass: Sections 5–9, then run the extension in [DEEP_DIVE.md](DEEP_DIVE.md) and change one variable at a time.

The mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the cap will feel earned rather than arbitrary.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. The service that fails on Tuesdays](#chapter-section-1)
- [2. Six words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the delay](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: should the wait shrink to fit?](#chapter-section-6)
- [7. From code to a timeline](#chapter-section-7)
- [8. The mathematics of backoff and jitter](#chapter-section-8)
- [9. The cost of trying again](#chapter-section-9)
- [10. Fixed, exponential, jittered, and none](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. The service that fails on Tuesdays

A 503 produces a 0.5 s retry delay, and only 0.5 s remains before the deadline. Should the retry be scheduled?

![Three-panel example: Calculate the backoff cap — Attempt 1: cap is 1 s — Zero-based attempt; the base is 0.5 s. / Draw a jittered delay — u = 0.5 → wait 0.5 s — Sample between zero and the cap. / Compare with time remaining — 0.5 s remains → no retry — No time is left after the sleep.](../../docs/diagrams/textbook/20-mobile-example.svg)
**Figure 20.1.** No time is left after the sleep.

Imagine you run a small online shop. A customer places an order, and your program calls the payment service. The call fails. The network dropped, or the service was restarting, or a load balancer sent the request to a machine that was halfway through a deploy. Nothing about the order is wrong. The failure is transient: it will probably succeed if you try again in a moment.

So the program tries again. And again. And again, immediately, as fast as it can. Meanwhile a thousand other programs are doing the same thing, because the same service just failed for them too. The service comes back up, and the first thing it meets is a wall of retries, all arriving at the same instant. It falls over again.

That stampede is the whole problem of this chapter. Retrying is obviously right for a transient failure, and obviously dangerous when every client retries at once. The fix has three parts, and each part is small: wait longer between attempts, randomize the wait so clients spread out, and stop entirely when the shared deadline runs out. The hard part is knowing which failures deserve a retry at all, and what to do when the answer is "you cannot know whether it worked".

- **A timeout bounds waiting, not side effects.** A call that times out may still have happened on the other side. The timeout says you stopped waiting. It says nothing about what the service did.
- **A retry is a new attempt, not a continuation.** It costs time, it costs load, and if the first attempt had a side effect, the retry can repeat it.
- **A deadline bounds the whole operation.** Every attempt, every wait, and every retry draws from the same budget. When the budget is gone, the operation is over.

That distinction is the whole chapter, stated in advance. The rest of the chapter is about the delay function that enforces it, the classification that decides when to use it, and the failure modes that appear when any part of the contract is skipped.

> **Key idea.** Space the attempts, randomize the waits, and let one deadline end the sequence. If you remember one sentence from this chapter, remember that one.

<a name="chapter-section-2"></a>

## 2. Six words that do all the work

Before any formula, there are six ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every retry bug will look like a network problem.

### attempt

An attempt is one try at the operation, numbered from zero. Here attempt $0$ is the first try, attempt $1$ is the first retry, and attempt $i$ is the retry after $i$ failures. The lab numbers attempts from zero, and the delay grows with the attempt number. Counting from one instead of zero shifts every delay by a factor of two, so the numbering is part of the contract.

### transient failure

A transient failure is a failure that will probably go away on its own: a dropped connection, a brief overload, a service restart. A permanent failure is one that will not go away by waiting: a bad request, an authorization failure, a missing resource. An ambiguous failure is one where the effect is unknown, typically a timeout after a write. Only transient failures deserve a retry. Permanent failures fail fast. Ambiguous failures need reconciliation first.

### backoff

Backoff is the rule that the wait grows with the attempt number. In this lab the wait before attempt $i$ is capped by $d_i = \min(\text{cap}, \text{base} \cdot 2^i)$. Here $d_i$ is the maximum wait before attempt $i$, $\text{cap}$ is the ceiling in seconds, $\text{base}$ is the starting wait in seconds, and $i$ is the attempt number. The wait doubles each time until it hits the cap, and then it stays there.

### jitter

Jitter is randomization of the wait. Full jitter draws the actual wait uniformly from $0$ to $d_i$, so the wait is equally likely to be any value in that interval. Here $d_i$ is the cap for attempt $i$ from the backoff rule. Jitter is what stops a thousand clients from retrying at the same instant: each one draws a different wait, so the retries spread out over time.

![A crowd of clients retrying at once crashes into one small server, while the same clients with dice-drawn waits spread out over time](../../docs/diagrams/textbook/20-stampede-jitter.svg)

**Figure 20.2.** A crowd of clients retrying at once crashes into one small server, while the same clients with dice-drawn waits spread out over time.

### deadline

A deadline is a single end-to-end time budget for the whole operation, measured on a monotonic clock. Here "monotonic" means the clock never goes backwards, even if the system clock is adjusted. Every attempt and every wait consumes the same deadline. The lab expresses the deadline as `remaining`, the seconds left, and returns `None` when the planned wait would consume more than what remains.

### idempotency key

An idempotency key is a stable identifier for one logical operation, sent with every attempt of that operation. Here "logical operation" means the thing the caller wants done once, such as charging one order, and "stable" means the key is the same on every retry. The service uses the key to recognize a repeat and return the original result instead of doing the work twice. The key identifies the operation, not the attempt.

Notice what is missing from these definitions. There is no mention of a particular service, a particular network library, or a particular retry framework. That is deliberate. Retrying is an operation on time and classification, not on any one system. You can understand all of it with a calculator and a stopwatch, no server, no API key, no account.

One more distinction, because it prevents a common confusion later: **this lab plans delays; it does not perform retries**. The function returns a number of seconds to wait, or `None` when no wait fits. It never sleeps, never calls a service, and never cancels a remote request. Planning and performing are separate concerns, and the lab isolates the planning so that it can be tested exactly, with no clock and no network.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us compute retry delays by hand for three cases. Work each one slowly, because every later section refers back to these numbers.

**Case 1 — the delay table.** The defaults are a base of $0.5$ seconds and a cap of $8$ seconds. Here the base is the starting wait, and the cap is the ceiling. The maximum wait before attempt $i$ is $d_i = \min(8, 0.5 \cdot 2^i)$. For attempt $0$, that is $\min(8, 0.5) = 0.5$ seconds.

For attempt $1$, it is $\min(8, 1) = 1$ second. For attempt $2$, it is $\min(8, 2) = 2$ seconds. For attempt $3$, it is $\min(8, 4) = 4$ seconds. For attempt $4$, it is $\min(8, 8) = 8$ seconds. For attempt $5$ and beyond, it stays at $8$ seconds, because the cap has been reached.

Full jitter draws the actual wait uniformly from $0$ to $d_i$. The lab takes the draw as an input, `random01`, a number between $0$ and $1$, and multiplies: the wait is $d_i \cdot \text{random01}$. With `random01` equal to $0.5$, the waits are exactly half the maxima: $0.25$, $0.5$, $1$, $2$, and $4$ seconds for attempts $0$ through $4$.

The test checks one of these directly: `delay(2, 5, 0.5)` returns $1$, because the maximum for attempt $2$ is $2$ seconds, half of that is $1$ second, and $1$ second fits inside the $5$ seconds remaining.

| Attempt $i$ | Maximum $d_i$ in seconds | Wait at `random01` $= 0.5$ | Expected wait in seconds |
|---|---|---|---|
| 0 | $0.5$ | $0.25$ | $0.25$ |
| 1 | $1$ | $0.5$ | $0.5$ |
| 2 | $2$ | $1$ | $1$ |
| 3 | $4$ | $2$ | $2$ |
| 4 | $8$ | $4$ | $4$ |
| 5 | $8$ | $4$ | $4$ |

Three things in this table deserve attention.

First, **the maxima double until the cap, and then they stop**. Attempts $0$ through $3$ double each time. Attempt $4$ reaches the cap of $8$ seconds, and attempt $5$ stays there. The cap is the point where the exponential stops being exponential. Section 8 derives exactly where that point is.

Second, **the expected wait is half the maximum**. A uniform draw from $0$ to $d_i$ has an expected value of $d_i / 2$, so the expected waits are $0.25$, $0.5$, $1$, $2$, and $4$ seconds. The expected total wait across attempts $0$ through $3$ is $0.25 + 0.5 + 1 + 2 = 3.75$ seconds, and the worst case — every draw at its maximum — is $0.5 + 1 + 2 + 4 = 7.5$ seconds.

Both numbers matter: the expected case is what you plan for, and the worst case is what the deadline must survive.

Third, **the wait is a plan, not a promise**. The function returns a number. Whether anything sleeps for that long is someone else's decision, and whether the next attempt succeeds is the service's decision. The table is arithmetic about time. It is not a prediction about the service.

**Case 2 — the wait that does not fit.** The remaining deadline is $0.2$ seconds, and the planned wait is $0.5$ seconds. The function is called as `delay(0, 0.2, 1)`: attempt $0$, remaining $0.2$, draw $1$. The maximum for attempt $0$ is $0.5$ seconds, and the draw of $1$ takes the whole maximum, so the planned wait is $0.5$ seconds.

That is longer than the $0.2$ seconds remaining, so the function returns `None`. The test checks exactly this. The point is not the arithmetic. The point is the decision: when the wait does not fit, the function does not shrink it, does not round it down, and does not schedule a shorter wait.

It says no wait fits, and the caller must give up or reconcile. Section 6 argues about whether that is the right decision, and why the lab made it.

**Case 3 — the far-future attempt.** The call is `delay(10000, 20, 0.5)`: attempt $10000$, remaining $20$ seconds, draw $0.5$. The maximum for attempt $10000$ is capped at $8$ seconds, because the cap was reached long ago, at attempt $4$. Half of $8$ is $4$, and $4$ seconds fits inside the $20$ seconds remaining, so the function returns $4$.

The test checks exactly this. The case matters because it proves the cap works for absurd inputs: no attempt number, however large, can produce a wait above the cap, because the code takes the capped branch instead of computing $2^{10000}$.

> **Key idea.** The delay is the minimum of a doubling sequence and a cap, times a uniform draw, and it is returned only when it fits in the time that remains. If you remember one formula from this chapter, remember that one.

<a name="chapter-section-4"></a>

## 4. Building the delay

Here is the complete teaching implementation. It is five lines long, and you should read every one of them, because there is nothing else hiding behind it — no clock, no network, no hidden state.

```python
import math
def delay(attempt, remaining, random01, base=.5, cap=8):
    if type(attempt) is not int or attempt<0 or not all(map(math.isfinite,[remaining,random01,base,cap])) or not 0<=random01<=1 or base<=0 or cap<=0: raise ValueError('policy')
    upper=cap if attempt>=max(0, math.log2(cap)-math.log2(base)) else min(cap,math.ldexp(base,attempt))
    wait=upper*random01
    return wait if remaining>wait else None
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause checks the inputs before any arithmetic happens. `type(attempt) is not int` rejects anything that is not an integer, and it does so with an exact type check rather than `isinstance`. That matters because in Python the boolean value `True` is an instance of `int`, but `type(True) is not int` is true, so `True` is rejected.

The hand check confirms that `delay(True, 5, 0.5)` raises `ValueError`, and that a float attempt such as `2.0` is rejected too. `attempt<0` rejects negative attempt numbers: there is no attempt before the first one. `not all(map(math.isfinite,[remaining,random01,base,cap]))` rejects any non-finite value among the remaining time, the draw, the base, and the cap, because a single non-finite number would silently poison the comparison at the end. `not 0<=random01<=1` rejects a draw outside the unit interval: a draw is a uniform sample, and it must lie between zero and one. `base<=0 or cap<=0` rejects a non-positive base or cap: a base of zero would make every wait zero, and a cap of zero would make every wait impossible.

Anything failing these checks raises `ValueError('policy')` before a number is ever returned. The test checks one of these: `delay(-1, 2, 0.2)` raises `ValueError`.

`upper=cap if attempt>=max(0, math.log2(cap)-math.log2(base)) else min(cap,math.ldexp(base,attempt))` computes the maximum wait for this attempt. Read it as two cases. The threshold is $\log_2(\text{cap}) - \log_2(\text{base})$, which is the attempt number at which the doubling sequence reaches the cap. For the defaults, that is $\log_2(8) - \log_2(0.5) = 3 - (-1) = 4$, so attempts $4$ and above take the capped branch and return the cap directly.

The `max(0, ...)` guards the case where the base is already at or above the cap: then the threshold would be zero or negative, and every attempt is capped. Below the threshold, the maximum is $\min(\text{cap}, \text{base} \cdot 2^{\text{attempt}})$, computed with `math.ldexp(base, attempt)`, which multiplies the base by two raised to the attempt number exactly, without ever forming the enormous power on its own.

For attempt $2$, that is $0.5 \cdot 4 = 2$. For attempt $10000$, the capped branch is taken, so $2^{10000}$ is never computed at all.

`wait=upper*random01` applies full jitter. The draw `random01` is a number between zero and one, supplied by the caller, and the wait is the maximum scaled by the draw. A draw of $0$ gives a wait of $0$. A draw of $1$ gives the full maximum. A draw of $0.5$ gives half the maximum, which is also the expected wait.

Taking the draw as an input, rather than calling a random number generator inside the function, is what makes the function testable: the same inputs always give the same output, and the test can assert exact values such as `delay(2, 5, 0.5) == 1`.

`return wait if remaining>wait else None` is the deadline check, and it is a strict comparison. The wait is returned only when the remaining time is strictly greater than the wait. If the remaining time is exactly equal to the wait, the function returns `None`, because after waiting that long there would be no time left for the next attempt itself.

The hand check confirms the boundary: `delay(0, 0.5, 1)` returns `None`, because the wait is $0.5$ and the remaining time is $0.5$, while `delay(0, 0.5001, 1)` returns $0.5$, because the remaining time is barely larger. A wait of zero is returned whenever the remaining time is positive: `delay(0, 5, 0)` returns $0.0$, because waiting zero seconds always fits. And when the remaining time is zero, nothing fits: `delay(0, 0, 1)` returns `None`.

### Trying it with the worked cases

Run the cases from Section 3 through the function and check that the answers match your hand computation:

```python
assert delay(2, 5, 0.5) == 1
assert delay(0, 0.2, 1) is None
assert delay(10000, 20, 0.5) == 4
```

Trace the first assertion: attempt $2$, remaining $5$, draw $0.5$. The threshold is $4$, attempt $2$ is below it, so the maximum is $\min(8, 0.5 \cdot 4) = 2$. The wait is $2 \cdot 0.5 = 1$. The remaining time $5$ is greater than $1$, so the function returns $1$. These assertions are the contract, written as checks. Run them with `python scripts/check.py 20-retry --exercise`.

### What this code is not

This is not a retry loop. It never sleeps, never calls a service, and never decides whether a failure is transient. It is a pure function from four numbers to a wait or `None`, and keeping that boundary clear is what makes the later chapters easier: planning decides how long to wait, and something else decides whether to wait at all.

The lab does not cancel remote requests, and it does not reconcile ambiguous writes. Those are separate concerns, and the extension in [DEEP_DIVE.md](DEEP_DIVE.md) asks you to build them with a fake clock and a fake client.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A delay function that only works when the inputs are clean is a demo. The interesting part of the design is the failure modes, because a retry loop meets far more confusing inputs in production than clean ones. There are five failure modes in this chapter, and one silent danger outside the code.

**Invalid attempt numbers.** A negative attempt is rejected, a float attempt is rejected, and a boolean attempt is rejected. The test checks the negative case. The boolean case is the subtle one: `True` behaves like the integer `1` in most Python arithmetic, but it is not an attempt number, and the exact type check catches it. An attempt number that is not an integer is a caller error, and the right response is to fail loudly here rather than to compute a delay for a meaningless attempt.

**Draws outside the unit interval.** A draw below zero or above one is rejected. The hand check confirms that `delay(0, 5, 1.5)` and `delay(0, 5, -0.1)` both raise `ValueError`. A draw is a uniform sample, and a sample outside its range means the caller's random number generator is broken or the caller misunderstood the contract. Clamping the draw silently would hide that bug and produce waits the caller did not ask for.

**Non-positive base or cap.** A base of zero or less is rejected, and a cap of zero or less is rejected. The hand check confirms that `delay(0, 5, 0.5, 0)` and `delay(0, 5, 0.5, 0.5, 0)` both raise `ValueError`. A zero base would make every maximum zero and every wait zero, which is not backoff at all. A zero cap would make every wait impossible, which is not a policy but a refusal to retry disguised as one.

**Non-finite values.** An infinite or not-a-number value in any of the four numeric inputs is rejected. A non-finite remaining time would make the deadline comparison meaningless, and a non-finite base or cap would make the maximum meaningless. A non-finite input means an earlier computation already failed, and the right response is to fail loudly here rather than to return a delay that looks normal and is not.

**The wait that does not fit.** A planned wait longer than the remaining time returns `None`, and a planned wait exactly equal to the remaining time also returns `None`. This is not an error. It is the function's way of saying the retry cannot be scheduled. The test checks the first case, and the hand check pins the boundary: `delay(0, 0.5, 1)` returns `None`, while `delay(0, 0.5001, 1)` returns $0.5$.

The boundary is exact, and it is worth testing exactly, because an off-by-one here is a deadline that either wastes its last seconds or spends time it does not have.

> **Common mistake.** Treating `None` as zero. A wait of zero means "retry immediately", and the function returns $0.0$ when the draw is zero and time remains. `None` means "do not schedule a retry at all". Code that treats `None` as zero retries immediately with no wait, which is exactly the stampede the backoff exists to prevent. If your loop retries instantly after the function said `None`, the bug is in the caller, not in the delay.

**The silent danger: retrying an ambiguous write.** Nothing in this code knows whether the failed operation had a side effect, and that is a deliberate boundary. But the caller must know, because a timeout after a write is the worst kind of failure: the write may or may not have happened, and a blind retry can charge a customer twice, book a flight twice, or send a message twice.

The correct response is reconciliation — ask the service what actually happened, using the idempotency key or a stable receipt — and never a blind retry. The state machine in Section 7 has a state for exactly this situation, and it is called UNKNOWN_EFFECT, because honesty about not knowing is better than a confident second attempt.

<a name="chapter-section-6"></a>

## 6. The hard question: should the wait shrink to fit?

So far the deadline check has looked like a formality: if the wait fits, return it, and if it does not, return `None`. Now ask the uncomfortable question. The remaining time is $0.4$ seconds, and the planned wait is $0.5$ seconds. The wait does not fit — but a wait of $0.4$ seconds would fit, with nothing left over, and a wait of $0.3$ seconds would fit with $0.1$ seconds to spare. Why does the function return `None` instead of shrinking the wait to fit?

The honest answer is that the function cannot know whether a shorter wait is useful. A wait exists so the service has time to recover, and a wait cut short may not give it that time. Worse, a shortened wait followed by an attempt that also needs time would exceed the deadline anyway: the attempt itself takes time, and the deadline has to cover the attempt as well as the wait.

The function's strict comparison — the wait is returned only when the remaining time is strictly greater than the wait — encodes a conservative choice: a retry is scheduled only when there is time left over for the attempt after the wait. The editorial answer in the core lesson says the same thing in plainer words: a $0.4$-second sleep cannot fit in $0.15$ seconds of remaining time, and the wait should be capped by the residual only if a meaningful next attempt can still fit.

There is a second, practical version of the same question. The server says "retry after 5 seconds", but only $2$ seconds remain. Should the client wait $5$ seconds anyway, breaking its own deadline, or wait $2$ seconds, disobeying the server? The answer is that the deadline wins. A server hint is a suggestion about the service's recovery, and the deadline is a promise about the caller's budget.

Breaking the deadline means the operation can run longer than its owner agreed to. Treat the hint as information — the service wants more time than you have — and give up, or reconcile, rather than overrun.

The same reasoning applies to the cap. The cap of $8$ seconds is a ceiling on the wait, not a target. A wait that hits the cap says the service has had long enough between attempts. It is not a promise that $8$ seconds is the right wait for this particular failure. The cap exists so that the waits stop growing, not so that they grow to the cap.

> **Key idea.** A deadline is a promise, not a suggestion. When the wait does not fit, the answer is to stop, not to squeeze. If you remember one warning from this chapter, remember that one.

<a name="chapter-section-7"></a>

## 7. From code to a timeline

Up to now we have talked about the delay as code. It is useful to step back and describe it as a timeline, because the timeline makes the design's promises explicit — and explicit promises can be tested.

The operation has a deadline, a sequence of attempts, and waits between them. Each attempt consumes time, each wait consumes time, and all of them draw from the same budget. The state machine has five states, and every event in the operation maps to exactly one transition:

| Event | Transition | Invariant |
|---|---|---|
| Attempt succeeds | RUNNING → SUCCESS | Return the result; no further attempt |
| Transient failure, wait fits | RUNNING → WAITING | Wait is $d_i \cdot \text{random01}$; deadline still has time left |
| Transient failure, wait does not fit | RUNNING → GIVE_UP | Return `None`; do not schedule a wait that overruns |
| Permanent failure | RUNNING → FAIL_FAST | No retry, whatever the deadline says |
| Timeout after a write | RUNNING → UNKNOWN_EFFECT | Reconcile; never blind-retry |
| Deadline exhausted | RUNNING → GIVE_UP | Stop, even if the next attempt might succeed |

Read the invariant column as a list of promises. Each one is a property you can write a test for. "Wait is $d_i \cdot \text{random01}$" is a test the lab already contains. "Do not schedule a wait that overruns" is a test the lab already contains too. "No retry, whatever the deadline says" is a test for the performing layer: feed it a permanent failure with a generous deadline and check that it attempts exactly once. "Reconcile; never blind-retry" is a test for the extension: feed it a timeout after a write and check that it queries the receipt instead of repeating the write. The timeline turns good intentions into checkable facts.

![Retry timeline ending in a DEADLINE hourglass, with a fourth attempt crossed out](../../docs/diagrams/textbook/20-deadline-timeline.svg)

**Figure 20.3.** Three attempts fit before the DEADLINE hourglass, spaced further apart with different jitter draws (×0.3, ×0.8); the fourth attempt falls past the hourglass and is crossed out.

Now the arithmetic of the timeline, because it is the second piece in the chapter and it is what the deadline must survive. Under full jitter, the wait before attempt $i$ is uniform on the interval from $0$ to $d_i$. Its expected value is $d_i / 2$, and its variance is $d_i^2 / 12$.

Here $d_i$ is the maximum wait for attempt $i$, the expected value is the average over many draws, and the variance measures how spread out the draws are. For the defaults, the maxima are $0.5$, $1$, $2$, $4$, and $8$ seconds, so the expected waits are $0.25$, $0.5$, $1$, $2$, and $4$ seconds, and the variances are about $0.0208$, $0.0833$, $0.3333$, $1.3333$, and $5.3333$ square seconds.

The standard deviations — the square roots of those variances — are about $0.1443$, $0.2887$, $0.5774$, $1.1547$, and $2.3094$ seconds. The spread grows with the maximum, which is exactly what jitter is for: later attempts spread out more, because later attempts are the ones that would otherwise stampede together.

The expected total wait across attempts $0$ through $3$ is $0.25 + 0.5 + 1 + 2 = 3.75$ seconds, and the worst case is $0.5 + 1 + 2 + 4 = 7.5$ seconds. A deadline shorter than $3.75$ seconds will usually run out before attempt $4$. That is the sense in which the deadline and the backoff must be chosen together: a backoff without a deadline is unbounded, and a deadline without a backoff is a stampede.

One more property of the timeline deserves a second look: the jitter is what makes the timeline safe for many clients at once. Without jitter, every client that failed at the same instant would retry at the same instant, and the service would meet the same wall again. With full jitter, each client draws independently, so the retries spread uniformly over the interval. A client that uses exponential backoff without jitter has solved the spacing problem for one client and left the stampede problem untouched.

<a name="chapter-section-8"></a>

## 8. The mathematics of backoff and jitter

Everything so far has been about the defaults. Now step back and derive the mechanism from the beginning, because the derivation shows where each piece comes from — and where the guarantees stop.

Start with the doubling sequence. The maximum wait before attempt $i$ is $d_i = \min(\text{cap}, \text{base} \cdot 2^i)$. Here $d_i$ is the maximum wait, $\text{cap}$ is the ceiling, $\text{base}$ is the starting wait, and $i$ is the attempt number. The doubling is the backoff: each failure doubles the patience, so a service that is briefly overloaded gets a short pause, and a service that is seriously down gets a long one.

The minimum with the cap is the ceiling: the waits stop growing, so that a long outage does not produce waits of minutes or hours between attempts.

Now the cap threshold: the attempt at which the doubling first reaches the cap. Set the uncapped value equal to the cap, $\text{base} \cdot 2^i = \text{cap}$, and solve for $i$. Dividing both sides by the base gives $2^i = \text{cap} / \text{base}$. Taking the base-two logarithm of both sides gives $i = \log_2(\text{cap}) - \log_2(\text{base})$.

Here $\log_2$ is the logarithm to base two, $\text{cap}$ is the ceiling, and $\text{base}$ is the starting wait. For the defaults, that is $\log_2(8) - \log_2(0.5) = 3 - (-1) = 4$, which is why attempts $0$ through $3$ double and attempt $4$ is capped. The code computes exactly this threshold and takes the capped branch when the attempt reaches it, which is also why attempt $10000$ never computes $2^{10000}$.

Work the threshold through on the two worked examples from the core lesson and the deep dive. For a base of $0.1$ seconds and a cap of $0.5$ seconds, the threshold is $\log_2(0.5) - \log_2(0.1) = -1 - (-3.3219) = 2.3219$. The first four maxima are $0.1$, $0.2$, $0.4$, and $0.5$ seconds, matching the editorial answer exactly.

For a base of $0.2$ seconds and a cap of $1$ second, the threshold is $\log_2(1) - \log_2(0.2) = 0 - (-2.3219) = 2.3219$. The maxima are $0.2$, $0.4$, $0.8$, and then $1$ from attempt $3$ onwards. The expected waits at a draw of $0.5$ are half of those: $0.1$, $0.2$, $0.4$, and $0.5$ seconds, matching the deep dive exactly.

Now full jitter. The wait is $W_i = d_i \cdot U$, where $U$ is a uniform draw from $0$ to $1$. Here $W_i$ is the actual wait before attempt $i$, $d_i$ is the maximum wait, and $U$ is the uniform draw. The expected value is $E[W_i] = d_i / 2$, because the average of a uniform draw on the interval from $0$ to $1$ is $1/2$.

The variance is $\text{Var}(W_i) = d_i^2 / 12$, because the variance of a uniform draw on the interval from $0$ to $1$ is $1/12$, and scaling by $d_i$ multiplies the variance by $d_i^2$. For $d_i = 2$, the expected wait is $1$ second and the variance is $4 / 12 = 1/3 \approx 0.3333$ square seconds.

For $d_i = 8$, the expected wait is $4$ seconds and the variance is $64 / 12 \approx 5.3333$ square seconds.

Finally, the deadline check. The wait is returned when the remaining time is strictly greater than the wait, and `None` otherwise. Written as a rule, the wait $W_i$ is scheduled when $\text{remaining} > W_i$, where $\text{remaining}$ is the seconds left and $W_i$ is the planned wait. The strictness matters: when the remaining time equals the wait, there is no time left for the attempt itself, so the function returns `None`.

The hand check pins this down: a remaining time of $0.5$ seconds with a wait of $0.5$ seconds returns `None`, and a remaining time of $0.5001$ seconds returns $0.5$. The rule is conservative by design, and Section 6 argued about whether that conservatism is right.

The honest summary of the mathematics is one paragraph: the maxima double until the cap, the cap arrives at attempt $\log_2(\text{cap}) - \log_2(\text{base})$, full jitter scales the maximum by a uniform draw with mean one half and variance one twelfth of the squared maximum, and the wait is scheduled only when the remaining time strictly exceeds it. Everything else — server hints, idempotency keys, reconciliation — is engineering built on these four facts.

<a name="chapter-section-9"></a>

## 9. The cost of trying again

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what retries cost when many clients retry at once.

Look again at the table in Section 3. One client that fails four times waits an expected $3.75$ seconds in total and at most $7.5$ seconds. That is the cost for one client, and it is small. Now multiply it. A thousand clients that all fail at the same instant, each retrying with the same schedule, produce a thousand first retries, a thousand second retries, and so on.

That multiplication is called retry amplification, and it is the reason a service that is merely slow can become a service that is down: the retries add load faster than the service can shed it.

Jitter is the defence against amplification, and the defence is statistical, not absolute. With full jitter, the thousand first retries spread uniformly over the interval from $0$ to $0.5$ seconds, so the peak arrival rate is roughly the total number of retries divided by the interval length. Without jitter, they all arrive at $0.5$ seconds, and the peak is the whole thousand at once.

But jitter does not reduce the total number of retries. It only spreads them out. A thousand clients retrying four times each still produce up to four thousand extra requests. The real fixes are the deadline, which bounds the total attempts, and the classification, which stops permanent failures from retrying at all.

There is a second cost, and it is the one people forget. A retry is not free for the caller either. Each attempt consumes time from the shared deadline, and a deadline spent on retries is a deadline not spent on anything else. An agent loop that retries a slow tool four times has spent its budget on waiting, and the task it was doing is still undone. A retry policy without a deadline is a policy that can spend forever.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-attempt cost, repeated across clients and attempts, becomes a structural problem. The response is also the same in both cases: do not just try harder. Change the structure — classify before retrying, jitter the waits, bound everything with one deadline, and reconcile ambiguous writes instead of repeating them. That is what retry engineering is.

<a name="chapter-section-10"></a>

## 10. Fixed, exponential, jittered, and none

Four retry policies sit on the same spectrum, and choosing between them is easier once you have seen the delay function working. They differ in one thing: how they trade recovery probability against load and time.

**No retry** attempts the operation once and reports the result. It uses no extra time and no extra load. Its weakness is fragility: a single dropped packet, a single restart, and the operation fails. Use it for operations that are not safe to repeat, and for permanent failures, where a retry cannot help.

**Fixed delay** waits the same amount before every retry. It is simple and predictable, and it gives a recovering service a fixed pause. Its weakness is synchronization: every client that failed together waits the same time and retries together, so the stampede returns in full.

**Exponential backoff without jitter** doubles the wait each time, up to a cap. It spaces the attempts for one client, and it gives a struggling service more time with each failure. Its weakness is the same as the fixed delay's, only later: clients that failed together still retry together, because the doubling is deterministic and identical for all of them.

**Exponential backoff with full jitter** doubles the maximum each time, up to a cap, and draws the actual wait uniformly from zero to the maximum. It spaces the attempts for one client and spreads the retries across clients. Its weakness is variance: a draw near zero retries almost immediately, and a draw near the maximum waits the full cap. The expected wait is half the maximum, so on average it waits less than the unjittered version, and that is a trade-off, not a free lunch.

![Four retry policies on one timeline ending at a shared DEADLINE hourglass: no retry, fixed delay, exponential backoff, full jitter](../../docs/diagrams/textbook/20-four-policies.svg)

**Figure 20.4.** Four retry policies on one timeline: no retry stops after one dot, fixed delay spaces evenly, exponential backoff widens the gaps, and full jitter widens them with dice-drawn draws; all four end at the shared DEADLINE hourglass.

These four compose in practice: classify first, then choose a policy for the transient cases. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with exponential backoff and full jitter, and one shared deadline. If the service is still overwhelmed, look at the classification before touching the delays — the problem is usually permanent failures being retried, or ambiguous writes being repeated, not the backoff parameters. Change the delays only when the classification is already right.

The common failure is the reverse: tuning the base and the cap up and down while the system retries authorization failures, and concluding that "retries do not work" when the policy was never the problem. Classification is the first place to look, not the last. Section 12, Q5, gives the experiment that replaces tuning with measuring.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real operations.

> **Misunderstanding 1 — "A timeout means the operation did not happen."** No. A timeout means you stopped waiting. The operation may have happened, may be happening, or may never have started, and the timeout cannot distinguish those. The correct response to a timeout after a write is reconciliation, not a blind retry and not an assumption of failure.

> **Misunderstanding 2 — "Retrying is free if the service is down anyway."** No. Retries cost time from the shared deadline, and they cost load on the recovering service. A thousand clients retrying at once can keep a service down that would otherwise have recovered. Retry amplification is a real cost, and jitter and deadlines are the mechanisms that bound it.

> **Misunderstanding 3 — "A shorter wait is always better."** No. A wait exists so the service has time to recover, and a wait cut short may not give it that time. The lab returns `None` instead of shrinking the wait, because a retry scheduled without time left for the attempt is not a retry at all. Section 6 is the full version of this warning.

> **Misunderstanding 4 — "Exponential backoff alone prevents stampedes."** No. Backoff without jitter spaces one client's attempts, but clients that failed together still retry together, because the doubling is deterministic. Jitter is what spreads the retries across clients. A policy with backoff and no jitter has solved half the problem.

> **Misunderstanding 5 — "The delay function performs the retry."** No. The function plans a delay: it returns a number of seconds or `None`. It never sleeps, never calls a service, and never cancels a remote request. Planning and performing are separate concerns, and confusing them is how a tested delay function ends up inside an untested retry loop.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing a delay by hand before trusting code.

### Q1 · Beginner: compute one delay

**Question.** Compute `delay(2, 5, 0.5)` by hand, with the defaults: base $0.5$ seconds and cap $8$ seconds. Here attempt $2$ is the retry after two failures, remaining $5$ is the seconds left, and $0.5$ is the uniform draw.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The maximum for attempt $2$ is $d_2 = \min(8, 0.5 \cdot 2^2) = \min(8, 2) = 2$ seconds. The wait is the maximum times the draw: $2 \cdot 0.5 = 1$ second. The remaining time is $5$ seconds, which is strictly greater than $1$, so the function returns the wait.

**Answer.** $1$ second.

**What this teaches.** The delay has three steps — maximum, jitter, deadline check — and each step is a separate arithmetic operation. If your hand computation gives a different answer, check which step went wrong: the doubling, the multiplication by the draw, or the comparison with the remaining time.

</details>

### Q2 · Calculation: the cap threshold

**Question.** With a base of $0.1$ seconds and a cap of $0.5$ seconds, what are the first four maxima? At which attempt does the cap first bind? Here the base is the starting wait and the cap is the ceiling.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The maxima are $d_i = \min(0.5, 0.1 \cdot 2^i)$. For attempt $0$, that is $\min(0.5, 0.1) = 0.1$ seconds. For attempt $1$, it is $\min(0.5, 0.2) = 0.2$ seconds. For attempt $2$, it is $\min(0.5, 0.4) = 0.4$ seconds. For attempt $3$, it is $\min(0.5, 0.8) = 0.5$ seconds.

The threshold is $\log_2(0.5) - \log_2(0.1) = -1 - (-3.3219) = 2.3219$, so the cap first binds at attempt $3$, the first attempt past the threshold. Verify with code: `delay(3, 20, 1)` returns $0.5$, the capped value, while `delay(2, 20, 1)` returns $0.4$.

**Answer.** The first four maxima are $0.1$, $0.2$, $0.4$, and $0.5$ seconds. The cap first binds at attempt $3$.

**What this teaches.** The cap is not a round number of attempts. It arrives where the doubling crosses it, and the threshold formula tells you exactly where that is. If you guessed that the cap binds at attempt $4$ because that is where it binds for the defaults, you were reasoning from one example instead of from the formula.

</details>

### Q3 · Coding: implement and test the delay

**Question.** Implement `delay(attempt, remaining, random01, base=0.5, cap=8)` and add tests for the happy path, one boundary case, and one failure case.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): validate the inputs, compute the maximum from the cap threshold, multiply by the draw, and return the wait only when the remaining time strictly exceeds it. The tests in [test_lab.py](test_lab.py) check the happy path `delay(2, 5, 0.5) == 1`, the no-fit case `delay(0, 0.2, 1) is None`, the far-future case `delay(10000, 20, 0.5) == 4`, and the failure case `delay(-1, 2, 0.2)` raising `ValueError`.

Add a boundary test of your own: a wait exactly equal to the remaining time must return `None`, because there would be no time left for the attempt itself.

```python
def test_exact_fit_returns_none(self):
    assert delay(0, 0.5, 1) is None
```

Trace it: attempt $0$, remaining $0.5$, draw $1$. The maximum is $0.5$, the wait is $0.5 \cdot 1 = 0.5$, and the remaining time $0.5$ is not strictly greater than $0.5$, so the function returns `None`. A wait that exactly consumes the deadline leaves nothing for the attempt, and the function refuses to schedule it.

**What this teaches.** The deadline check is a strict comparison, and the boundary is where the strictness lives. A test that only checks the happy path cannot catch an implementation that uses a non-strict comparison. Boundary tests — tests at the exact edge — are how you prove the comparison is right.

</details>

### Q4 · Intermediate: the ambiguous write

**Question.** A write times out. The service may have processed it, or it may not have. Should you retry it, and if not, what should you do instead? Here the write is a mutation with a side effect, such as charging an order.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Do not retry it blindly. A retry of a write that already happened repeats the side effect: the customer is charged twice, the flight is booked twice, the message is sent twice. The correct response is reconciliation: ask the service what actually happened, using a stable receipt or a query keyed by the idempotency key for the logical operation.

If the service says the write happened, return its result. If the service says it did not happen, then — and only then — retry with the same idempotency key, so that a late duplicate is recognized and deduplicated. If the service cannot answer, record the operation as UNKNOWN_EFFECT and escalate, rather than guessing in either direction.

**Answer.** Do not blind-retry. Reconcile first, using the idempotency key, and retry only when the service confirms the write did not happen.

**What this teaches.** Classification decides the response, and ambiguous is its own class, separate from transient and permanent. A retry policy that only knows two classes — retry and fail — will eventually double-charge someone. The third class exists so that the code has somewhere to put its uncertainty instead of hiding it.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that a retry policy actually helps, rather than merely adding delay?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Build a retry engine on a virtual clock with seeded fake clients, so that no real time passes and every run is reproducible. Compare three policies that differ only in the delay rule: fixed delay, exponential backoff without jitter, and exponential backoff with full jitter. Use the same failure pattern, the same deadline, the same seed, and the same number of clients.

Track the number of attempts, the total wait, the success rate, and the peak retry arrivals per unit time — the stampede metric. Then inject an ambiguous write and a permanent failure, and check that the ambiguous case reconciles instead of retrying blindly and the permanent case fails fast. Honour server retry hints only within the shared deadline, cap the attempts, and verify that every retry of a write carries the same idempotency key.

**Limits.** A virtual clock establishes mechanism behavior, not live-service quality. It has no real network variance, no real service recovery curve, and no real load from other tenants. A policy that looks good on a fake clock can still fail on a real service whose recovery time is longer than the deadline. State these limits in the report, and do not present virtual-clock numbers as evidence about a production service.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Retry only classified transient failures: permanent failures fail fast, and ambiguous writes reconcile first, because a timeout says you stopped waiting, not that nothing happened. Space the attempts with exponential backoff, randomize the waits with full jitter so clients spread out, and bound everything with one shared deadline measured on a monotonic clock.

The delay is the minimum of a doubling sequence and a cap, times a uniform draw, returned only when the remaining time strictly exceeds it — and for the defaults the cap first binds at attempt $4$, because $\log_2(8) - \log_2(0.5) = 4$. The expected wait is half the maximum, the variance is a twelfth of the squared maximum, and the expected total wait across attempts $0$ through $3$ is $3.75$ seconds against a worst case of $7.5$ seconds.

The implementation is five lines: validate, compute the maximum from the cap threshold, multiply by the draw, and check the deadline. And the delay function only plans: it never sleeps, never calls a service, and never cancels a remote request, so the retry loop around it must be built and tested separately.

**Self-check.** Can you compute `delay(2, 5, 0.5)` by hand, and say why `delay(0, 0.5, 1)` returns `None` while `delay(0, 0.5001, 1)` returns $0.5$? Can you explain why a timeout after a write must be reconciled rather than retried, and what the idempotency key is for? Can you write a new assertion, add it to the tests, and show it failing on an incorrect implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 20-retry --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into a virtual-clock retry engine, idempotency, and a layered research experiment. Lesson 21 turns to what happens when the work itself is too large for one attempt — the point where a single call must be split into pieces that can each be retried on their own.

[//]: # (Primary reading: AWS Builders Library, "Timeouts, retries, and backoff with jitter", https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/ — recorded 2026-12-13; the lab implements the full-jitter delay rule from that article.)
