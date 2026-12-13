# Production: stop calling a service that is already down

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 06 and 13–15, especially the agent loop, harness engineering, and observability

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working circuit breaker and a concrete sense of when it opens. Second pass: Sections 5–9, then change one parameter at a time and watch which behavior flips. The mathematics in Sections 6 and 8 is the reason the code in Section 4 counts consecutive failures instead of total failures. Read them in that order and the threshold will feel earned rather than arbitrary.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. The day the downstream died](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the breaker](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why do retries make everything worse?](#chapter-section-6)
- [7. From code to a state machine](#chapter-section-7)
- [8. The mathematics of overload](#chapter-section-8)
- [9. The cost of a breaker](#chapter-section-9)
- [10. Breaker, retry, rate limit, and load shedding](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. The day the downstream died

Inventory times out twice. With a ten-second breaker cooldown, when can the next call actually reach inventory?

![Three-panel example: Second failure — t = 0: breaker opens — Record when it opened. / Still cooling down — t = 9: no upstream call — Fast-fail before making a request. / At the cooldown boundary — t = 10: a call is allowed — Success clears failures and closes it.](../../docs/diagrams/textbook/17-mobile-example.svg)
**Figure 17.1.** Success clears failures and closes it.

Imagine your agent is live, serving real users, and it depends on a payment service to confirm orders. One Tuesday afternoon, the payment service goes down. Not slowly, not partially — down. Every call to it fails.

Your agent does the natural thing: it retries. The model proposes the call again, the tool fails again, the model proposes it again. Each user request now generates not one failed call but three, five, ten. The queue of waiting requests grows. The users whose requests are stuck retry too, from their own browsers, doubling the load again. And when the payment service finally comes back up, it is greeted not by normal traffic but by a wall of backed-up retries, which knocks it down a second time.

This is the exact failure that production engineering exists to prevent, and it is not a failure of the model. The model did nothing wrong. It proposed reasonable actions against a dependency that was not there. The failure is in the runtime: nothing stood between a failing dependency and the next call to it. No one said "stop."

The mechanism that says "stop" is a circuit breaker, and it is smaller than the name suggests. It is a counter and a clock. Count consecutive failures; when the count reaches a threshold, stop calling the dependency for a while; when the while is over, send one probe to see if it recovered.

That is the whole idea. The rest of this chapter is the engineering that makes it safe: how the count works, how the probe works, what the breaker cannot see, and why retrying without a breaker can turn a small outage into a large one.

> **Key idea.** A breaker trades a few failed calls now for many saved calls later. It fails fast while the dependency is down, and it spends exactly one probe to learn that the dependency is back. If you remember one sentence from this chapter, remember that one.

This chapter builds the smallest possible version of that mechanism: a class called `Breaker` with a threshold, a cooldown, and a clock you can control. It knows nothing about networks, nothing about queues, nothing about real services. Everything else is denied — or rather, everything else is measured, and the measurements are what the rest of the chapter is about.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, there are five words. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the breaker will look like a magic number generator.

### failure

A failure is one call to the dependency that raised an exception instead of returning a result. In this chapter, every exception counts the same. Section 5 explains why production must distinguish kinds of failure, and why counting them all is a teaching simplification.

### threshold

The threshold is the number of consecutive failures that opens the breaker. Here the default is $2$: two failures in a row, and the breaker opens. Here $2$ is the count, "consecutive" means with no success in between, and "opens" means calls are refused without touching the dependency.

### cooldown

The cooldown is how long the breaker stays open after it trips, measured on the clock. Here the default is $10$: ten time units, after which the next call is allowed through as a probe. Here $10$ is a duration, not a count, and the units are whatever the clock measures — seconds in production, virtual ticks in the lab.

### probe

A probe is the single call allowed through after the cooldown, whose only job is to learn whether the dependency recovered. If it succeeds, the breaker closes and normal traffic resumes. If it fails, the breaker opens again for another full cooldown.

### goodput

Goodput is the rate of requests completed successfully within their objective, as opposed to requests merely accepted. A system can accept every request and complete none of them; its throughput looks fine and its goodput is zero. Section 6 returns to why goodput, not throughput, is the number that matters under overload.

Notice what is missing from these definitions. There is no mention of a particular service, a particular retry library, or a particular cloud. That is deliberate. The breaker is a runtime idea, not a vendor idea. You can understand all of it with a fake clock and a function that always raises, no network, no account, no deployment. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: a **breaker** limits calls after failures, a **retry** repeats a call after a failure, and a **rate limit** caps arrivals whether or not anything failed. They are three different tools that are often piled together, and Section 10 sorts out when each one is the right tool. A retry without a breaker is an amplifier. A breaker without a retry is a wall. Together, bounded, they are a policy.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a breaker handle a short outage, on a clock we control. The breaker uses threshold $2$ and cooldown $10$. The downstream fails at every call until it recovers. Here is the whole run:

| Time | Call | What happens | Failures | Breaker |
|---|---|---|---|---|
| 0 | First call | Downstream fails | 1 | Closed |
| 1 | Second call | Downstream fails, threshold reached | 2 | Opens at time 1 |
| 2 | Third call | Refused fast, downstream untouched | 2 | Open |
| 3 | Fourth call | Refused fast, downstream untouched | 2 | Open |
| 4 | Fifth call | Refused fast, downstream untouched | 2 | Open |
| 10 | Sixth call | Still refused: only 9 units since opening | 2 | Open |
| 11 | Seventh call | Probe allowed; downstream answers | 0 | Closes |

Three things in this table deserve attention.

First, **the breaker opens at time 1, not at time 10**. The cooldown starts when the threshold is reached, not when the first failure happens. At time 10, only $9$ units have passed since opening, so the call is still refused. The probe is allowed at time 11, when a full $10$ units have elapsed.

An off-by-one error here — measuring the cooldown from the first failure instead of the opening — would let a probe through a unit early, and a unit early is a unit of load on a service that may still be down.

Second, **the refused calls cost almost nothing**. At times 2, 3, 4, and 10, the breaker raises immediately, without touching the downstream. The downstream saw exactly $2$ calls in this run. Without the breaker, it would have seen $7$. The users behind those refused calls still failed — the breaker does not make their requests succeed — but they failed fast, with a clear error, instead of waiting for a timeout on a call that was never going to work. Failing fast is what keeps the queue short and the recovery quick.

Third, notice what does not happen. The breaker never asks the model whether the downstream is back. It never guesses from the error message. **Recovery is learned by one probe, not by opinion.** The probe is a real call, and its result is ground truth: a success closes the breaker, a failure reopens it for another full cooldown. That is the only way the breaker ever learns anything, and it is why the probe is the most important call in the whole design.

Now consider the longer version of the same run. A sustained outage, one request per second for sixty seconds, downstream always failing. With the breaker, the downstream sees exactly $7$ calls and $53$ requests are refused fast. Without the breaker, the downstream sees $60$ calls. The breaker cut the load on a dying service to about one in nine, and it did so with two numbers: a threshold of $2$ and a cooldown of $10$. Section 8 measures what those numbers buy at scale.

![Circuit breaker: switch at OFF, a short queue, one scout probing the sleeping server](../../docs/diagrams/textbook/17-circuit-breaker.svg)

**Figure 17.2.** With the switch at OFF, refused calls fail fast, the queue stays a short line, and a single scout probes the sleeping server.

<a name="chapter-section-4"></a>

## 4. Building the breaker

Here is the complete breaker. It is fourteen lines long, and you should read every one of them, because there is nothing else hiding behind it — no framework, no hidden state, no magic.

```python
import time

class Breaker:
    def __init__(self,threshold=2,cooldown=10,clock=None):
        if threshold<1 or cooldown<0: raise ValueError("invalid policy")
        self.threshold,self.cooldown,self.clock=threshold,cooldown,clock or time.monotonic
        self.failures,self.opened=0,None
    def call(self,fn):
        if self.opened is not None and self.clock()-self.opened < self.cooldown: raise RuntimeError("circuit open")
        try: result=fn()
        except Exception:
            self.failures+=1
            if self.failures>=self.threshold: self.opened=self.clock()
            raise
        self.failures,self.opened=0,None
        return result
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The constructor takes three arguments: `threshold=2`, `cooldown=10`, and `clock=None`. The first line of the body validates the policy: `if threshold<1 or cooldown<0: raise ValueError("invalid policy")`. A threshold below one would mean "open before any failure," which is nonsense, and a negative cooldown would mean "reopen before you opened," which is also nonsense. **Invalid policies are rejected at construction, not discovered mid-outage.** A breaker built with a nonsense policy should fail loudly on the day it is written, not silently on the day it is needed.

The next line stores the policy and the clock: `self.threshold,self.cooldown,self.clock=threshold,cooldown,clock or time.monotonic`. The `clock or time.monotonic` is the hinge of the whole design. In production, the clock is `time.monotonic`, a clock that never goes backwards. In the lab, the clock is a function you control — a list holding one number — so that time can be advanced by hand and every behavior can be tested without waiting. **Injecting the clock is what makes this code testable.** A breaker that read the system clock directly could only be tested by waiting ten real seconds.

The third line initializes the state: `self.failures,self.opened=0,None`. Two numbers, and nothing else. `failures` counts consecutive failures; `opened` records the time the breaker last opened, or nothing if it never has. That is the entire memory of the system. There is no queue, no history, no list of past calls. A breaker that needs to remember more than two numbers is a breaker doing something else's job.

The `call` method is where the decisions live. Its first line is the open check: `if self.opened is not None and self.clock()-self.opened < self.cooldown: raise RuntimeError("circuit open")`. Two conditions, both load-bearing. The breaker must have opened at some point, and less than a full cooldown must have elapsed since then.

If both hold, the call is refused immediately with a `RuntimeError`, and the downstream function is never invoked. Notice the strict inequality: at exactly one full cooldown, the probe is allowed. That is the boundary from Section 3, expressed as code — time 10 refused, time 11 allowed.

Then comes the attempt: `try: result=fn()`. The downstream runs inside a `try`, and the two outcomes split cleanly. On failure, the `except Exception` branch increments the counter, opens the breaker if the threshold is reached — recording the current time as the opening time — and re-raises the original exception. **The breaker never swallows an error.** The caller sees the same exception the downstream raised, so the failure is visible to whoever needs to handle it.

On success, the last two lines reset both pieces of state to zero and nothing, and return the result. One success erases the whole failure history. That is a deliberate choice, and Section 5 asks whether it is the right one.

### Trying it with a virtual clock

The acceptance tests in [test_lab.py](test_lab.py) exercise the contract with a clock made of a list. Trace each step by hand before running them:

```python
now = [0]
b = Breaker(clock=lambda: now[0])
calls = []
def fail():
    calls.append(1)
    raise ValueError("down")
for _ in range(2):
    with self.assertRaises(ValueError):
        b.call(fail)
with self.assertRaises(RuntimeError):
    b.call(fail)
assert len(calls) == 2
now[0] = 10
assert b.call(lambda: "ok") == "ok"
```

The two failures happen at time 0, so the breaker opens at time 0. The third call is refused with a `RuntimeError`, and the downstream was called exactly twice — the assertion on `len(calls)` is the proof that the refusal never touched the downstream. At time 10, exactly one full cooldown has elapsed since opening at time 0, so the probe is allowed, and it returns `"ok"`. Run them with `python scripts/check.py 17-production`.

### What this code is not

This is not a production breaker. Nothing here limits the probe: after the cooldown, every arriving call is allowed through until one succeeds, so a flood of arrivals becomes a flood of probes. Nothing here distinguishes a timeout from a refusal, a network error from a bad request, or one failing operation from another — every exception counts the same.

Nothing here is shared across processes, so ten workers have ten breakers that open at ten different times. Those gaps are deliberate teaching choices: the lab isolates the state machine, and Section 5 explains what production must add around it. But do not mistake the teaching choice for a production design.

A breaker that cannot tell a timeout from a bad request will open on user errors and stay closed on outages — exactly backwards.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A breaker that only works when the downstream is polite is a demo. The interesting part of the design is the tuning and the failure modes, because a breaker meets far more ambiguous situations in production than clean ones. There are five problems in this code, and one silent danger outside it.

**Threshold too low.** With a threshold of $1$, a single failure opens the breaker. One slow request, one transient network blip, one bad response — and the breaker is open for a full cooldown. The measured behavior is exact: a `Breaker` built with threshold $1$ records `opened = 0` after the very first failure.

A low threshold protects the downstream aggressively, and it punishes legitimate traffic for every hiccup. If the downstream fails one call in twenty on a normal day, a threshold of $1$ opens the breaker constantly, and users see refusals for a service that is mostly fine.

**Threshold too high.** With a threshold of $10$, the breaker tolerates nine failures before it acts. Nine failed calls are nine timeouts, nine wasted slots, nine users waiting for an answer that was never going to come. A high threshold is slow to protect, and the protection is the whole point.

The default of $2$ is a compromise: one failure could be a fluke, two in a row is a signal. Whether that compromise is right depends on the downstream's normal failure rate, and the only honest way to set it is to measure that rate first.

**Cooldown too short.** A short cooldown sends probes too often, and each probe is a call to a service that may still be down. If the cooldown is one unit and the outage lasts sixty, the breaker probes sixty times — barely better than no breaker at all. A short cooldown also reopens the gate before the downstream has had time to recover, so the first real traffic after the outage arrives while the service is still fragile.

**Cooldown too long.** A long cooldown is the opposite failure: the downstream recovers, and the breaker keeps refusing calls. The measured recovery in Section 3 makes this concrete. The downstream recovers at time $25$, but the breaker does not learn that until its next probe at time $31$ — six units of a healthy service standing idle while users are refused. The probe grid quantizes recovery: the breaker only learns at probe times, never in between. A long cooldown trades protection during the outage for delay after it.

**Success resets everything.** One success sets the failure count to zero, no matter how many failures came before. A downstream that fails nine times, succeeds once, and fails nine more times never opens a breaker with threshold $10$ — the counter never reaches the threshold, because the single success keeps resetting it.

The reset is simple and it is the right default for a teaching breaker, but a production breaker often counts failures in a window — say, five failures in ten seconds — so that a flapping service cannot hide behind occasional successes.

**The silent danger: counting the wrong failures.** Every exception counts the same in this code, and that is the most dangerous simplification in the chapter. A bad request — a malformed argument, a missing field — is the caller's fault, not the downstream's. Counting it toward the threshold opens the breaker on user errors, which punishes every other user for one user's mistake.

A timeout after a write is worse: the effect may or may not have happened, and the breaker has no way to know. Production breakers classify failures before counting them, and they count only the kinds that mean "the dependency is unhealthy." Section 6 returns to the classification, because it is the difference between a breaker that protects a service and a breaker that punishes its users.

> **Common mistake.** Treating the breaker as a fix for the outage. The breaker does not fix anything downstream. It protects the caller from waiting, it protects the downstream from load, and it buys time for the real fix — which is someone repairing the service. A breaker that opens and never closes is not a solution; it is a symptom with a clear error message.

<a name="chapter-section-6"></a>

## 6. The hard question: why do retries make everything worse?

So far the breaker has been about one dependency and one caller. The hard question is what happens when retries multiply across layers, because that is where a small outage becomes a large one — and where the breaker earns its keep.

Consider an agent with three layers: the agent retries a tool call, the tool client retries the request, and the load balancer retries the connection. Each layer retries twice after the first attempt, so each layer makes $3$ attempts. The attempts multiply:

$$A = r^{n}$$

Here $A$ is the total number of downstream attempts produced by one user request, $r$ is the number of attempts each layer makes, and $n$ is the number of layers. With $r = 3$ attempts per layer and $n = 3$ layers, one user request produces $3^{3} = 27$ downstream attempts. Twenty-seven calls, for one request, against a service that is already down. Every one of them fails, every one of them costs a timeout, and every one of them consumes a slot that a healthy request could have used.

The same multiplication hits the queue. Take a service that can handle $100$ requests per second, receiving $120$ per second. The backlog grows by the difference, every second:

$$B(t) = (\lambda - \mu) \times t$$

Here $B(t)$ is the backlog after $t$ seconds, $\lambda$ is the arrival rate, $\mu$ is the service capacity, and $t$ is the elapsed time. With $\lambda = 120$ requests per second, $\mu = 100$ requests per second, and $t = 30$ seconds, the backlog is $(120 - 100) \times 30 = 600$ requests. Six hundred requests waiting, and the wait grows by twenty every second, because the queue is unbounded and the arrivals never stop.

Now add one retry per request. The effective arrival rate doubles to $240$ requests per second, and the backlog after thirty seconds is $(240 - 100) \times 30 = 4200$ requests. One retry — the most reasonable-sounding resilience measure in the book — multiplied the backlog by seven. The retry did not help a single user: every retried request was retried into the same overloaded queue, and the queue is now seven times deeper.

This is the arithmetic of overload, and it is why Section 8 says to measure goodput rather than throughput.

![Three stacked layers, each tripling the attempts so one user request fans out into 27 downstream calls, next to a queue bar that grows from 600 waiting requests to 4200 when one retry per request is added](../../docs/diagrams/textbook/17-retry-storm.svg)
**Figure 17.3.** Three layers, each tripling: one request becomes 3 attempts at the agent, 9 at the tool client, 27 at the load balancer — and the queue after 30 seconds grows from 600 waiting to 4200 with one retry per request. Section 6.

> **Key idea.** A retry is a bet that the next attempt will meet a healthier world than the last one. During an outage, that bet is wrong, and every layer that makes it multiplies the load on the thing that is already broken. Retries need a breaker the way a car needs brakes: not because braking is the point, but because going faster into a wall is not a plan.

The breaker breaks the multiplication. When it opens, the retry layers above it fail fast instead of re-attempting, and the twenty-seven attempts become one refusal. The queue stops growing, because arrivals are rejected instead of admitted. And the downstream, when it recovers, meets a probe instead of a wall of backed-up retries — which is why services that come back up stay up, instead of being knocked down a second time by their own backlog.

<a name="chapter-section-7"></a>

## 7. From code to a state machine

Up to now we have talked about the breaker as code. It is useful to step back and describe it as a state machine, because the state machine makes the design's promises explicit — and explicit promises can be tested.

The breaker has two pieces of state, and its output is a decision about one call:

$$open = (opened \neq \text{None}) \land (clock() - opened < cooldown)$$

Here $open$ is True when the breaker refuses calls, $opened$ is the time the breaker last opened or nothing if it never has, $clock()$ is the current time, and $cooldown$ is how long the breaker stays open. When $open$ is True, the call is refused without touching the downstream. When $open$ is False, the call goes through, and its outcome updates the state.

Every event in the code maps to exactly one transition:

| Event | Transition | Invariant |
|---|---|---|
| Failure, count below threshold | CLOSED → CLOSED | Count consecutive failures; do not touch the downstream less |
| Failure, count reaches threshold | CLOSED → OPEN | Record the opening time; refuse further calls |
| Call while open, cooldown unexpired | OPEN → OPEN | Refuse fast; never call the downstream |
| Call after cooldown | OPEN → PROBE | Allow exactly one call to learn the truth |
| Probe succeeds | PROBE → CLOSED | Reset the failure count to zero |
| Probe fails | PROBE → OPEN | Record a new opening time; wait another full cooldown |

Read the invariant column as a list of promises. Each one is a property you can write a test for. "Refuse fast" is a test: open the breaker, call it, and check that the downstream function was never invoked. "Record the opening time" is a test: open the breaker at time 1, and check that a call at time 10 is still refused and a call at time 11 is allowed. "Reset the failure count to zero" is a test: fail once, succeed once, fail once, and check that the breaker is still closed. The state machine turns good intentions into checkable facts.

Notice the structure of the table. The teaching breaker has no explicit half-open state — the probe is not a state the breaker sits in, it is a single call that happens when the cooldown expires. A production breaker usually names that state explicitly, HALF-OPEN, and limits the number of probes allowed through at once, so that a flood of arrivals after the cooldown does not become a flood of probes. The shape stays the same, though: a small set of states, deterministic transitions, and an invariant per transition.

Production needs a few more transitions than this chapter's machine. A breaker can be forced open by an operator, or forced closed for a deploy. A probe can time out, which is neither a clean success nor a clean failure, and the correct response is usually to treat it as a failure and reopen.

And the breaker can be shared across processes, so that ten workers open together instead of one at a time. The shape stays the same: the state is small, the transitions are explicit, and the invariants are testable.

<a name="chapter-section-8"></a>

## 8. The mathematics of overload

Everything so far has been about one breaker and a handful of calls. Now step back and ask what the numbers buy at scale. The answer is a small piece of queueing arithmetic that explains why production cares so much about goodput, shedding, and deadlines.

Start with the queue. A service handles $\mu$ requests per second and receives $\lambda$ per second. When arrivals exceed capacity, the backlog grows by the difference every second, as Section 6 showed: $B(t) = (\lambda - \mu) \times t$. With $\lambda = 120$ and $\mu = 100$, thirty seconds of overload leaves $600$ requests waiting. But the backlog is not the whole story. The wait is what users feel, and the wait is governed by Little's law:

$$L = \lambda \times W$$

Here $L$ is the average number of requests in the system, $\lambda$ is the arrival rate, and $W$ is the average time a request spends in the system. With $\lambda = 100$ requests per second and $W = 0.5$ seconds, the system holds $L = 100 \times 0.5 = 50$ requests on average.

Double the wait to one second, and the system holds $100$ — the same arrival rate, twice the occupancy, twice the memory, twice the contention. Little's law is the reason latency and capacity are the same problem seen from two sides: a slow system is a full system.

Now measure what the breaker buys. A sustained outage, one request per second for sixty seconds, downstream always failing. Without a breaker, the downstream sees $60$ calls. With the breaker — threshold $2$, cooldown $10$ — the downstream sees exactly $7$ calls, and $53$ requests are refused fast. The fraction of load that reaches the dying service is:

$$\frac{7}{60} \approx 0.117$$

Here $7$ is the number of downstream calls with the breaker, $60$ is the number without it, and $0.117$ is the fraction: about one call in nine gets through, and eight in nine are refused at the gate. The seven that get through are two initial failures and five probes, one per cooldown window. Each probe is a real question — "are you back yet?" — and each refusal is load the downstream never had to carry.

![Two bars side by side: 60 failed calls without a breaker and 7 calls with one, two failures plus five probes, with eight of nine arrows bouncing off the gate](../../docs/diagrams/textbook/17-breaker-bars.svg)
**Figure 17.4.** Sixty failed calls without a breaker, seven with one — two failures plus five probes — and eight of nine arrows bounce off the gate, load the dying service never has to carry. Section 8.

The same arithmetic explains recovery. When the downstream comes back, the breaker learns only at probe times. In the measured run, the downstream recovers at time $25$, and the first successful call happens at time $31$ — six units later, because the probe grid is fixed at $11$, $21$, and $31$.

Six units of a healthy service standing idle is the price of the protection. Shorten the cooldown and the price falls, but the probes during the outage rise. There is no cooldown that is right in general — only a trade-off, measured in refused calls on one side and idle recovery on the other.

Finally, the drain. When the overload ends, the backlog does not vanish; it drains at the spare capacity. Six hundred waiting requests, a service handling $100$ per second with no new arrivals, takes $600 / 100 = 6$ seconds to drain. With arrivals continuing at the old rate, it never drains at all. That is why shedding load matters more than adding capacity in the middle of an incident: capacity takes time to arrive, and shedding takes effect on the next request.

Now the assumptions, because they matter as much as the formulas. Little's law assumes a stable system, averaged over time; it says nothing about the worst request, which is what users actually remember. The backlog formula assumes constant rates; real arrivals burst, and bursts are worse than averages. And the breaker measurement assumes one caller and one downstream; ten callers with ten independent breakers open at ten different times, and the downstream sees ten times the probes.

The formulas are teaching models, and their value is what they motivate: bound the queue, shed early, measure goodput, and let the breaker fail fast. The arithmetic is the reason the engineering exists. It tells you that a system which accepts everything and completes nothing is not a system under load — it is a queue with a sign on it.

<a name="chapter-section-9"></a>

## 9. The cost of a breaker

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the breaker costs, and what it costs to be wrong.

Look again at the code. The breaker holds two numbers: a failure count and an opening time. Every call performs one clock read, one comparison, and at most one counter update. The total work per call is constant, and the total memory is constant — it does not grow with the number of requests, the number of users, or the length of the outage.

In the usual notation, the breaker is $O(1)$ in time and $O(1)$ in space, where $O(1)$ means the cost stays bounded no matter how large the system grows. A breaker that logged every call or kept a history of failures would be a different story, and a slow breaker is a breaker engineers will be tempted to bypass.

The expensive mistake is the one this chapter exists to prevent: calling a service that is already down, over and over, because nothing said stop. Each failed call costs a timeout, a slot, and a place in the queue. Sixty failed calls in sixty seconds cost sixty timeouts. Seven calls and fifty-three fast refusals cost seven timeouts and fifty-three immediate errors.

The refusals are not free — every refused user still failed — but they failed in milliseconds instead of seconds, and their failure did not make the next user's wait longer.

The cost of being wrong cuts both ways, and the breaker can be wrong in both directions. Open too eagerly, and healthy traffic is refused: the service is fine, but the breaker says no, and users see errors for a problem that does not exist. Open too late, and the downstream drowns: the breaker says yes while the service is dying, and the retries finish the job the outage started. **A breaker is a bet about the future, priced in refusals on one side and timeouts on the other.** Measure both — the false refusals and the failed calls — and let the service owner decide the trade-off, because the right threshold for a payment service is not the right threshold for a search index.

<a name="chapter-section-10"></a>

## 10. Breaker, retry, rate limit, and load shedding

Four mechanisms get confused in production reliability, and choosing between them is the first architectural decision in any serving system. They are not substitutes. They are layers, and each one covers a failure the others cannot see.

A **retry** repeats a call after a failure. It is the right tool when failures are transient and independent: a network blip, a momentary overload, a single dropped packet. Its weakness is the one from Section 6: when the failure is not transient, the retry repeats it, and every layer that retries multiplies the load. A retry needs a bound — a maximum number of attempts, a deadline, a backoff — and it needs a breaker above it, or it becomes an amplifier.

A **circuit breaker** stops calling after repeated failures. It is the right tool when failures are correlated: the dependency is down, and the next call will fail for the same reason as the last one. Its weakness is that it is a blunt instrument. It refuses good calls along with bad ones while it is open, and it learns about recovery only at probe times. A breaker without a retry is a wall: the first failure opens it, and nothing ever tries again until the cooldown expires.

A **rate limit** caps arrivals, whether or not anything failed. It is the right tool when the problem is too much traffic rather than too many failures: a burst, a hot key, a misbehaving client. Its weakness is that it knows nothing about health. It caps a healthy service and a dying service exactly the same way, and it cannot tell a burst from an outage. A rate limit protects capacity; it does not protect a dependency.

**Load shedding** drops low-priority work to preserve high-priority work. It is the right tool when the system must choose what survives: critical requests complete, degradable requests fail fast with a clear error. Its weakness is that someone must decide what is critical, and that decision is a product decision, not an engineering default. A system that sheds blindly sheds the work its users care about most.

These four compose, in order. The rate limit caps arrivals at the door. The load shedder chooses which admitted work survives. The retry repeats transient failures with a bound. The breaker stops the retries when the dependency is down. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Bound the work first, then retry what is worth retrying, then stop retrying when the world says no. A system that retries without a bound is a system that turns one failure into twenty-seven.

The common failure is the reverse: adding retries to fix an outage, and watching the outage get worse. Each additional retry layer multiplies the load, and the load is what keeps the service down. If you find yourself increasing retry counts during an incident, stop and open the breaker instead.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "Retries make the system more reliable."** No. Retries make individual requests more likely to succeed when failures are transient, and they make the whole system less reliable when failures are correlated. During an outage, every retry is load on a service that is already down. Reliability comes from bounded retries plus a breaker, not from retries alone.

> **Misunderstanding 2 — "The breaker fixes the outage."** No. The breaker does not fix anything downstream. It protects the caller from waiting, it protects the downstream from load, and it buys time for the real fix. A breaker that opens and never closes is not a solution; it is a symptom with a clear error message.

> **Misunderstanding 3 — "A higher threshold is safer."** No. A higher threshold is slower to protect, and the protection is the whole point. Nine failed calls before the breaker acts are nine timeouts, nine wasted slots, nine users waiting for an answer that was never going to come. The threshold is a trade-off, not a safety margin.

> **Misunderstanding 4 — "The probe means we are back."** No. One successful probe means one call succeeded. The downstream may still be fragile, still shedding, still warming up. A production breaker limits how much traffic resumes after a probe, ramping up instead of reopening the floodgates all at once.

> **Misunderstanding 5 — "Throughput is the number that matters."** No. Throughput counts accepted requests, and a system can accept every request and complete none of them. Goodput counts requests completed successfully within their objective. Under overload, the two diverge, and only goodput tells you whether users are actually being served.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a breaker by hand before trusting it.

### Q1 · Beginner: trace the opening and the probe

**Question.** A breaker uses threshold $2$ and cooldown $10$, with failures at time $0$ and time $1$. A call arrives at time $10$, and another at time $11$. What happens to each, and how many times was the downstream called?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The first failure at time $0$ sets the count to $1$. The second failure at time $1$ sets the count to $2$, which reaches the threshold, so the breaker opens and records the opening time as $1$. The call at time $10$ checks the open condition: the breaker opened, and $10 - 1 = 9$ is less than the cooldown of $10$, so the call is refused with a `RuntimeError` and the downstream is never touched.

The call at time $11$ checks again: $11 - 1 = 10$ is not less than $10$, so the probe is allowed through. The downstream was called exactly twice — the two failures — plus the probe, if the probe runs.

**Answer.** The time $10$ call is refused fast; the time $11$ call is allowed as a probe. The downstream was called twice before the probe.

**What this teaches.** The cooldown is measured from the opening, not from the first failure, and the boundary is a strict inequality: exactly one full cooldown allows the probe, one unit less refuses it. Off-by-one errors here are load on a service that may still be down.

</details>

### Q2 · Calculation: backlog, amplification, and breaker load

**Question.** A service handles $100$ requests per second and receives $120$ per second for $30$ seconds. What is the backlog? If each request is retried once, what is the backlog? And in a sixty-second sustained outage at one request per second, how many downstream calls does a breaker with threshold $2$ and cooldown $10$ allow, compared with no breaker?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The backlog grows by the difference between arrivals and capacity: $(120 - 100) \times 30 = 600$ requests. With one retry per request, the effective arrival rate doubles to $240$ per second, and the backlog becomes $(240 - 100) \times 30 = 4200$ requests — seven times deeper, from a single retry.

For the outage, run the breaker on a virtual clock for sixty seconds. It opens after the first two failures, then allows one probe per ten-second cooldown window: the downstream sees exactly $7$ calls, and $53$ requests are refused fast. Without the breaker, the downstream sees all $60$ calls. The fraction of load reaching the dying service is $7/60 \approx 0.117$, about one call in nine.

**Answer.** Backlog $600$ requests without retries, $4200$ with one retry each. The breaker allows $7$ downstream calls out of $60$, a fraction of about $0.117$.

**What this teaches.** Retries multiply load exactly when the system can least afford it, and the breaker is what breaks the multiplication. Measure the refused calls and the downstream calls separately — a breaker that refuses nothing is not protecting anything.

</details>

### Q3 · Coding: implement and test the breaker contract

**Question.** Add tests for an invalid policy, a success resetting the failure count, a failed probe reopening the breaker, and a threshold of $1$ opening on the first failure.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing a breaker is the virtual clock: a list holding one number, advanced by hand, so that every timing behavior is deterministic. Each test changes one thing from the happy path, and the clock makes the timing exact rather than flaky.

```python
now = [0.0]
# Invalid policy: rejected at construction, not mid-outage.
try:
    Breaker(threshold=0, cooldown=10)
    raise AssertionError("expected ValueError")
except ValueError:
    pass
# Success resets the count: fail, succeed, fail leaves the breaker closed.
b = Breaker(threshold=2, cooldown=10, clock=lambda: now[0])
def fail():
    raise ValueError("down")
try:
    b.call(fail)
except ValueError:
    pass
assert b.call(lambda: "ok") == "ok"
assert b.failures == 0
try:
    b.call(fail)
except ValueError:
    pass
assert b.failures == 1 and b.opened is None
# Failed probe reopens: two failures, probe at 10 fails, breaker open again.
b = Breaker(threshold=2, cooldown=10, clock=lambda: now[0])
for _ in range(2):
    try:
        b.call(fail)
    except ValueError:
        pass
now[0] = 10
try:
    b.call(fail)
except ValueError:
    pass
assert b.opened == 10
# Threshold 1 opens on the first failure.
b = Breaker(threshold=1, cooldown=5, clock=lambda: now[0])
try:
    b.call(fail)
except ValueError:
    pass
assert b.opened is not None
```

Trace the failed probe: the breaker opens at time $0$ after two failures, the probe at time $10$ fails, and the opening time is recorded as $10$ — a full new cooldown, not a leftover. Trace the threshold- $1$ case: one failure is enough, so the breaker opens immediately, and the next call would be refused. Each assertion names the contract it checks, and the clock makes each one reproducible.

**What this teaches.** A virtual clock turns timing into data: every behavior is a number you can assert, not a duration you have to wait for. Negative tests are as important as positive ones, and the probe-failure test is the one most implementations get wrong, because it is the transition that reopens the breaker instead of closing it.

</details>

### Q4 · Intermediate: from one breaker to a production design

**Question.** The teaching breaker counts every exception, resets on any success, and allows unlimited probes after the cooldown. Design the production version, and say what changes and what stays the same.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Keep the state machine exactly as it is: count, open, refuse, probe, close or reopen. What changes is what goes into the count and what comes out of the probe. First, classify failures before counting them: timeouts and connection errors count toward the threshold; bad requests and authorization errors do not, because they are the caller's fault.

Second, count failures in a window rather than consecutively — five failures in ten seconds, say — so that a flapping service cannot hide behind occasional successes. Third, limit the probes: after the cooldown, allow a fixed number of trial calls, and only reopen the gate fully when they succeed; this is the explicit half-open state the teaching code lacks.

Fourth, share the breaker state across workers through a fast store, so that ten workers open together instead of one at a time. Fifth, propagate deadlines: a call that arrives with two seconds left should not start a ten-second downstream attempt.

The teaching code's two numbers — failure count and opening time — become a small record with a windowed count, a classified failure tally, a probe budget, and a shared timestamp. The decision rule does not change: refuse while open, probe after the cooldown, close on success. The inputs get smarter; the shape stays the same.

**Limits.** A breaker does not fix a bad threshold: a threshold tuned on yesterday's traffic is wrong for today's. It does not fix a shared-state failure: if the store holding breaker state goes down, every worker falls back to a local breaker, and the protection fragments. And it does not fix the outage: it buys time for the repair, and if nobody repairs the service, the breaker simply refuses calls forever with a clear error message. The breaker makes failure visible and bounded; it does not make the dependency healthy.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that adding a breaker improves on retry-only behavior?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Build a fake downstream with a virtual clock and three regimes: healthy, flapping, and down for sixty seconds. Compare three variants on identical traffic: no protection, retry-only with two retries per request, and retry plus breaker with threshold $2$ and cooldown $10$. Replay normal traffic, a burst, and a sustained overload. For each variant, report accepted requests, requests completed within the objective, rejected requests, the 95th-percentile latency, the peak queue depth, the number of downstream calls, and the time from downstream recovery to the first successful call.

Retry-only typically keeps completion high in the healthy regime and collapses under overload: the queue grows, the 95th percentile explodes, and the downstream sees a multiple of the offered load. The breaker variant completes fewer requests during the outage — it refuses them instead — but its queue stays short, its latency stays bounded, and the downstream sees about one call in nine. After recovery, the breaker variant resumes within one probe interval; the retry-only variant meets a wall of backed-up retries and may knock the service down again.

For stochastic arrivals, use paired replays with recorded seeds, so that the comparison measures the mechanism rather than the luck of a particular burst. Roll back on a predefined error-budget burn threshold, not an ad hoc mean.

**Limits.** Fake downstreams establish mechanism behavior, not live-service quality. A breaker that is perfect on a virtual clock can still fail on a real service with variable latency, partial failures, and ambiguous errors. Production requires concurrency, shared state, and online evaluation against service-level objectives — none of which a frozen suite can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A breaker is a counter and a clock: count consecutive failures, open at a threshold, refuse fast for a cooldown, and spend exactly one probe to learn whether the dependency recovered. The cooldown is measured from the opening, the boundary is a strict inequality, and one success resets the count — three details that are easy to get wrong and expensive when wrong.

Retries multiply: three layers retrying three times produce twenty-seven downstream attempts, and one retry per request turns a backlog of six hundred into a backlog of four thousand two hundred. Little's law ties latency to occupancy, which is why a slow system is a full system, and why shedding load beats adding capacity in the middle of an incident.

A breaker costs constant time and constant memory, and it is wrong in both directions — too eager refuses healthy traffic, too late drowns the downstream — so measure the false refusals and the failed calls and let the service owner choose. And the breaker does not fix the outage; it makes failure fast, visible, and bounded, which buys time for the repair that actually fixes it.

**Self-check.** Can you explain the inputs, the state, the outputs, and the transitions without naming a framework? Can you trace a failed probe through the code and say exactly which line reopens the breaker? Can you write a new assertion, add it to the tests, and show it failing on a breaker without a cooldown?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 17-production --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into load shedding, retry amplification, and a layered research experiment. Lesson 18 turns from the breaker to sampling — the point where the runtime must decide which observations are worth keeping.
