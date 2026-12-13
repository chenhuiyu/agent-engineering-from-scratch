# Rate limits are a budget, not a suggestion

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** L4 · **Suggested time:** 60–120 min with the exercises · **Prerequisites:** Lessons 06 (agent loop), 20 (retry), 32 (budget)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working token bucket and a concrete sense of what it admits and what it refuses. Second pass: Sections 5–9, then work the boundary-burst comparison in Section 6 by hand before you believe it. The mathematics in Section 8 is the reason the engineering in Sections 4 and 5 exists. Read them in that order and the bound will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a gate](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the bucket](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: fixed window or bucket?](#chapter-section-6)
- [7. From code to a state machine](#chapter-section-7)
- [8. The mathematics of the admitted-cost bound](#chapter-section-8)
- [9. The cost of a gate](#chapter-section-9)
- [10. Bucket, fixed window, sliding window, leaky bucket](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a gate

A token bucket holds four tokens and refills one per second. After 20 seconds idle from empty, can a request costing five tokens pass?

![Three-panel example: Refill while idle — 0 → min(4, 20) = 4 — The capacity caps the refill / Large request — Cost 5 → rejected — Its cost exceeds bucket capacity / Smaller request follows — Cost 4 → admitted — Rejection did not spend any tokens](../../docs/diagrams/textbook/31-mobile-example.svg)
**Figure 31.1.** Rejection did not spend any tokens.

Imagine your agent has just finished a long research task. It called a model API two hundred times in four minutes, and every call succeeded. Then the provider replies with a bill, a warning, and a threat: the account is throttled for the next hour. The agent did nothing wrong by its own lights. It asked for what it needed, when it needed it. But the provider has a rule — no more than a certain number of requests per minute — and the agent never knew the rule existed.

Now imagine the same agent with a gate in front of every outbound call. Before each call, it asks the gate: may I go? The gate sometimes says yes, sometimes says no. When it says no, the agent waits, or sheds the work, or tells the user. The bill stays small. The account stays healthy. Nothing about the agent's reasoning changed. The only change is that somebody is counting.

That gate is the subject of this chapter. It is called a token bucket, and it is smaller than the hype around rate limiting suggests. A bucket holds tokens. Tokens refill over time. Each piece of work spends tokens. Empty bucket, no admission. That is the whole idea. The rest of this chapter is the engineering that makes it exact: how the refill is computed, what counts as a token, what happens at the boundary, and what the bucket can and cannot promise.

> **Key idea.** A rate limit is a budget on the rate of spending, not a ban on bursts. A token bucket lets a short burst through and still caps the long-run rate. If you remember one sentence from this chapter, remember that one.

That is the whole idea. The rest of this chapter is the engineering that makes it safe: how the bucket is built, how it fails, and how you tell a fair refusal from a broken gate.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, any code, or any comparison, there are five words. Learn them properly and the rest of the chapter is variations on a theme. Rush past them and every later section will feel mysterious.

### token

A token is one unit of permission to spend. A token can stand for one request, one thousand model tokens, one dollar, or one unit of any scarce resource. The bucket does not care what a token means; the caller decides the exchange rate.

### capacity

Capacity, written $C$, is the maximum number of tokens the bucket can hold. It is the size of the largest burst the bucket will ever admit at once. A bucket that starts full can admit $C$ units of work instantly, and not one unit more.

### refill rate

The refill rate, written $r$, is how many tokens arrive per second. It is the long-run speed limit. Over a long interval, the bucket admits about $r$ units of work per second, no matter how large the capacity is.

### burst

A burst is a group of requests that arrive together, faster than the refill rate. The bucket absorbs a burst up to its capacity, then refuses the rest until tokens refill. Bursts are the reason the bucket exists: a fixed-rate gate would refuse them all.

### admission

Admission is the decision to let a piece of work proceed. It is a yes or a no, made before the work starts. A refusal is not an error in the work; it is the gate doing its job. What happens after a refusal — wait, retry, shed, escalate — is a separate policy.

Notice what is missing from these definitions. There is no mention of a particular provider, a particular API, or a particular queue. That is deliberate. The bucket is a counting idea, not a vendor idea. You can understand all of it with a virtual clock and a few numbers, no network, no API key, no account. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: a **rate limit** caps how fast work starts. A **concurrency limit** caps how much work is in flight at once. They are different numbers, and a system can violate either one independently. This chapter is about the first. Lesson 38 is about the second.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a single bucket handle a short rush of requests. The bucket has capacity $C = 3$ and refill rate $r = 2$ tokens per second. It starts full, with 3 tokens. Here is the whole run, measured from the reference implementation in [solution.py](solution.py):

![Token bucket and admission control](../../docs/diagrams/textbook/31-bucket-flow.svg)
**Figure 31.2.** A request is admitted only while tokens remain; when the bucket is empty, the excess is denied instead of queuing forever.

Walk through it slowly, because every later section refers back to this trace.

At time $t = 0$, a request costing 3 tokens arrives. The bucket holds 3, so the request is admitted, and the bucket drops to 0. A second request costing 1 arrives at the same instant. The bucket holds 0, so it is refused — and the refusal costs nothing, because a refused request spends no tokens.

Half a second later, at $t = 0.5$, the bucket has refilled $2 \times 0.5 = 1$ token. A request costing 1 is admitted, and the bucket is empty again. Another request at the same instant is refused.

| Time $t$ (s) | Request cost | Tokens before | Decision | Tokens after |
|---:|---:|---:|---|---:|
| 0 | 3 | 3 | admit | 0 |
| 0 | 1 | 0 | refuse | 0 |
| 0.5 | 1 | 1 | admit | 0 |
| 0.5 | 1 | 0 | refuse | 0 |
| 100 | 3 | 3 | admit | 0 |

Three things in this table deserve attention.

First, **a refusal spends nothing**. The refused requests at $t = 0$ and $t = 0.5$ leave the token count unchanged. This is load-bearing: if a refusal consumed tokens, a flood of refused requests could drain the bucket and starve legitimate work. The code spends tokens only after the check passes.

Second, **the refill is computed from elapsed time, not from a timer**. There is no background thread adding tokens. Each call computes how much time passed since the last call and adds $r$ times that gap. A bucket that sits idle for 100 seconds refills to full — 3 tokens, not 200 — because the token count is capped at the capacity. The last row shows exactly that: after 100 idle seconds, the bucket admits a cost-3 request and holds 0.

Third, notice what does not happen. The bucket never queues a request. It never says "wait your turn." It answers yes or no, immediately, and the caller decides what to do with a no. Queuing is a different mechanism, and Lesson 38 covers it. A bucket that queued would be a different device with different failure modes.

Now consider the unhappy version of the same run. Suppose a request costs 6 tokens and the capacity is 5. No amount of waiting will ever admit it, because the bucket can never hold 6 tokens. Suppose the clock goes backwards, so a request arrives stamped earlier than the previous one. Suppose a cost is negative, or not a number at all. The bucket still has to answer, and it has to answer honestly. Section 5 is entirely about these cases.

<a name="chapter-section-4"></a>

## 4. Building the bucket

Here is the complete bucket. It is eleven lines long, and you should read every one of them, because there is nothing else hiding behind it — no background thread, no hidden state, no magic.

```python
import math
class Bucket:
    def __init__(self,capacity,rate,now=0):
        if not all(map(math.isfinite,[capacity,rate,now])) or capacity<=0 or rate<=0: raise ValueError('policy')
        self.capacity=capacity; self.rate=rate; self.time=now; self.tokens=capacity
    def take(self,cost,now):
        if not all(map(math.isfinite,[cost,now])) or cost<=0 or now<self.time: raise ValueError('request')
        self.tokens=min(self.capacity,self.tokens+(now-self.time)*self.rate); self.time=now
        if self.tokens<cost: return False
        self.tokens-=cost; return True
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`def __init__(self,capacity,rate,now=0)` creates a bucket with a capacity, a refill rate, and a starting time. The starting time defaults to 0, which makes the bucket testable with a virtual clock: the tests pass explicit times instead of reading a real clock.

The first line of the constructor is validation, and it is strict. `math.isfinite` rejects infinity and not-a-number for all three inputs. `capacity<=0 or rate<=0` rejects a bucket that can never hold a token or never refills. A policy that cannot admit anything is not a policy; it is a broken gate, and the constructor refuses to build it. The error is `ValueError('policy')`, which names the broken thing: the policy itself, not any single request.

`self.tokens=capacity` starts the bucket full. That is a design choice worth noticing. A bucket could start empty, and some systems do that. Starting full means a new bucket admits an initial burst of size $C$ immediately. That is the standard choice, and it is the reason capacity is also the maximum burst size.

`def take(self,cost,now)` is the only operation that matters. It takes a cost and a timestamp, and returns `True` or `False`. The timestamp is passed in, not read from a clock, which is what makes the whole thing testable without sleeping.

Its validation comes first, before any token is touched. `math.isfinite` rejects non-finite costs and times. `cost<=0` rejects zero and negative costs: a zero-cost request would be free work that bypasses the limit, and a negative cost would add tokens. `now<self.time` rejects a backwards clock: time that runs backwards would compute a negative refill, and the bucket would silently lose tokens it had already earned. The error is `ValueError('request')`, which names the broken thing: this request, not the policy.

Then comes the refill, in a single line: `self.tokens=min(self.capacity,self.tokens+(now-self.time)*self.rate); self.time=now`. Two things happen here. First, the bucket adds $r$ tokens per second of elapsed time, $(now - self.time) \times rate$. Second, the result is capped at the capacity with `min`. The cap is what makes a long idle period refill to full and no further.

The clock is then updated to `now`, so the next call measures only the time since this one. Notice the order: the refill happens before the admission check, so a request always sees the tokens it has earned by waiting.

Only after the refill does the admission check run: `if self.tokens<cost: return False`. The refusal returns without spending anything, which is the property Section 3 called load-bearing. The success path spends exactly the cost: `self.tokens-=cost; return True`. There is no rounding, no partial spend, no overdraft. The bucket never goes negative.

### Trying it with a burst

A bucket does not need a network to be understood. A few calls with a virtual clock show the whole behavior. Here is the measured trace from Section 3, written as checks:

```python
b = Bucket(3, 2)
assert b.take(3, 0) and not b.take(1, 0)
assert b.take(1, .5) and not b.take(1, .5)
assert b.take(3, 100)
try:
    b.take(1, 99)
except ValueError as exc:
    assert "request" in str(exc)
```

Trace it by hand before you run it. The first line admits a cost-3 request at $t = 0$ and refuses the next one at the same instant. The second line admits one token's worth at $t = 0.5$ — the refill over half a second at rate 2 — and refuses the next.

The third line jumps to $t = 100$: the bucket refilled to its cap of 3 long ago, so a cost-3 request is admitted. The last block passes a timestamp of 99 after the clock already reached 100, and the bucket raises `ValueError` instead of silently computing a negative refill.

The assertions are not decoration. They are the contract, written as checks: admit exactly what the tokens allow, refuse the rest for free, cap the refill, reject a backwards clock. When you write your own implementation in [exercise.py](exercise.py), these are the kinds of checks that will tell you whether it works. Run them with `python scripts/check.py 31-rate-limit --exercise`.

### What this code is not

This is not a distributed rate limiter. There is no shared state, no atomic update, no coordination between two processes that each hold a bucket. Two buckets in two processes would each admit a full burst, doubling the rate. Distributed limiting needs a shared counter or a partitioned quota, and that is a different design.

This is not a queue, a scheduler, or a retry policy. It does not wait, does not order work, and does not decide what a refused request should do next. It answers one question — may this work start now? — and leaves the rest to the caller. And it is not a billing system: it counts the tokens the caller declares, not the tokens the provider actually charges.

That spareness is the point. When you later use a real rate limiter, it will do many things at once: coordinate across machines, track multiple limits, emit metrics, shed load. Each of those features will be easier to understand because you have already seen the eleven lines underneath. Coordination adds correctness. It does not change the bucket.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A bucket that only works when everything goes right is a demo. The interesting part of the design is the refusal paths, because a runtime meets far more refused requests and broken inputs in production than clean runs. There are five failure cases in the code, and one silent danger outside it.

**Oversized cost.** A request costing more than the capacity can never be admitted. The bucket refills to full and still falls short. Measured: with $C = 5$ and $r = 2$, a cost-6 request is refused at $t = 0$ and refused again after 100 idle seconds, when the bucket is full at 5 tokens.

The correct response is a policy decision, not a bucket change: split the work, raise the capacity deliberately, or reject the request permanently with a clear message. Waiting longer will never help, and a caller that retries forever is burning its own time.

**Backwards clock.** A timestamp earlier than the previous one raises `ValueError('request')`. This matters because real clocks jump: NTP corrections, daylight-saving changes, a container whose clock is wrong. A bucket that silently accepted a backwards timestamp would compute a negative refill and lose tokens. The strict rejection turns a clock problem into a visible error instead of a silent miscount. In production, use a monotonic clock, which never goes backwards, for the timestamps you feed the bucket.

**Non-finite or nonpositive inputs.** Infinity, not-a-number, zero, and negative values are all rejected at construction or at request time. A zero-cost request deserves a second look: it would be admitted for free, forever, which defeats the purpose of the gate. If some work genuinely costs nothing, it should bypass the bucket explicitly, in code the reader can see — not slip through as a zero.

**A refusal that spends.** This cannot happen in this code, and that impossibility is a feature rather than an accident. The check `if self.tokens<cost: return False` comes before the subtraction. If you ever modify this bucket, preserve that order. A gate that charges for refusals lets an attacker drain the bucket by sending requests that will be refused.

**The silent danger: the declared cost is a lie.** The bucket counts what the caller declares. If a request declares a cost of 1 but actually consumes 1,000 model tokens, the bucket is guarding the wrong number. Token cost should be an estimate of the real resource — measured, or bounded by a worst case — and the estimate should be checked against actual usage afterwards. Lesson 32 is entirely about that reconciliation step, because a budget that trusts declarations without checking them is a budget in name only.

> **Common mistake.** Treating the bucket as a guarantee about the provider. The bucket limits what your code starts. It does not limit what the provider charges, what a retry re-sends, or what a second process starts. A local bucket and a provider-side limit are two different gates, and both must hold for the system to stay within bounds.

One more detail deserves a second look: the bucket starts full. That means a freshly created bucket admits a burst of $C$ immediately, before any time has passed. If your system creates a new bucket per request, or per task, every burst is free and the rate limit is fiction. One bucket must live as long as the limit it enforces. Scope the bucket to the account, the key, or the tenant — never to the single call.

<a name="chapter-section-6"></a>

## 6. The hard question: fixed window or bucket?

So far the bucket has looked obviously right. But there is a simpler gate, and it is worth asking why we do not use it. A fixed window divides time into intervals — say, one second each — and allows at most $C$ requests per interval. It is easy to explain and easy to implement. Why carry a bucket instead?

Consider the boundary. A fixed window with $C = 5$ per second allows 5 requests at $t = 0.999$, at the end of one window, and 5 more at $t = 1.001$, at the start of the next. That is 10 requests in 0.002 seconds — twice the nominal rate, delivered as a single burst. The window boundary is a seam, and a burst can straddle it.

The bucket has no seam. Its admission over any interval is bounded by the same formula everywhere, which Section 8 derives. Measured on the reference implementation with $C = 5$ and $r = 2$: five requests at $t = 0.999$ and five more at $t = 1.001$ admit only 5 in total, because the refill over 0.002 seconds is $2 \times 0.002 = 0.004$ tokens — not enough for even one more unit request. The fixed window admits 10; the bucket admits 5.

![Worked trace: capacity 3, rate 2 per second](../../docs/diagrams/textbook/31-worked-trace.svg)
**Figure 31.3.** Capacity 3, rate 2/s: consume 3 at $t = 0$, reject at $t = 0$, consume 1 at $t = 0.5$. The bucket refills continuously, so there is no boundary to straddle.

![Two windows, ten requests: the fixed-window seam](../../docs/diagrams/textbook/31-fixed-window-burst.svg)
**Figure 31.4.** Five requests at t = 0.999s and five more at t = 1.001s: ten in 0.002 seconds through the fixed window's seam, but the bucket admits only 5.

### Three gates, one experiment

The comparison above is a single measurement, not a proof. But it is enough to rank the three common gates on the property that matters here — the worst burst over a short interval:

| Gate | Worst burst in 0.002 s, $C = 5$ | Long-run rate | Needs |
|---|---:|---|---|
| Fixed window | 10 | 5/s | one counter per window |
| Token bucket | 5 | 2/s | one counter, one timestamp |
| Sliding window | 5 | 5/s | a log of recent timestamps |

The fixed window is the cheapest and the leakiest. The sliding window closes the seam too, but it must remember every recent request, so its memory grows with the rate. The bucket closes the seam with two numbers — a token count and a timestamp — and constant memory. That is the engineering trade: the bucket is the cheapest gate that has no boundary seam.

![Three gates: fixed window, token bucket, sliding window](../../docs/diagrams/textbook/31-three-gates.svg)
**Figure 31.5.** The fixed window has a gap, the token bucket catches drops one by one, and the sliding window remembers every timestamp. The bucket seals the seam with two numbers: a token count and a timestamp.

The bucket is not always the answer. If the provider's rule is literally "at most $C$ requests per calendar second," then a fixed window matches the rule exactly, and the bucket's smoother behavior is over-engineering. If the rule is about fairness across tenants, a per-tenant bucket with a shared pool is a different design again. Match the gate to the rule that is actually enforced. The bucket is the right default when the rule is a rate and the burst matters.

A production gate needs more than any of these. It needs:

- **A cost model**, so a token means something measurable.
- **Multiple limits at once**, such as requests per second and tokens per minute.
- **A refusal policy**, so a no becomes a wait, a shed, or an escalation — never a silent drop.
- **Metrics**, so the refusal rate is visible before users complain.
- **Coordination**, so two processes do not each admit a full burst.

The bucket in this chapter is the beginning of that design, not the end of it. Exercise Q4 asks you to build the next step.

<a name="chapter-section-7"></a>

## 7. From code to a state machine

Up to now we have talked about the bucket as code. It is useful to step back and describe it as a state machine, because the state machine makes the design's promises explicit — and explicit promises can be tested.

Represent the state as $s = (b, t_{last})$, where $b$ is the current token count and $t_{last}$ is the timestamp of the last update. Two parts, and nothing else: the bucket's entire memory is one number and one clock reading. A request is an event carrying a cost $c$ and a timestamp $t_{now}$, where $t_{now}$ is the time the request arrives and $c$ is the tokens it wants to spend.

A state machine describes categories of state and the transitions allowed between them. The bucket has a small set of transitions, and every line in the code maps to exactly one of them:

| Event | Transition | Invariant |
|---|---|---|
| Valid request, $b' \geq c$ | ADMIT | Spend exactly $c$; never go negative |
| Valid request, $b' < c$ | REFUSE | Spend nothing; state unchanged except the clock |
| Invalid cost or time | REJECT | Spend nothing; raise, do not admit |
| Idle time passes | REFILL | Tokens capped at $C$; never exceed capacity |

Here $b'$ is the token count after refilling to $t_{now}$, that is, $b' = \min(C, b + r(t_{now} - t_{last}))$. Read the invariant column as a list of promises. Each one is a property you can write a test for. "Never go negative" is a test: admit requests until the bucket is empty, then check the count is 0 and not below. "Spend nothing" is a test: refuse a request, then check the count is unchanged. "Never exceed capacity" is a test: idle for 100 seconds, then check the count is exactly $C$. The state machine turns good intentions into checkable facts.

![The bucket, the tap and the lid C](../../docs/diagrams/textbook/31-bucket-cap.svg)
**Figure 31.6.** Tokens drip in from above, a hand takes them out, and the lid C stops the bucket from overflowing: never more than C, never less than zero.

A bucket is a small automaton with a continuous clock. The refill rule is a function of elapsed time, so the state at any moment is determined by the last update and the current time — there is no hidden timer, no background process, no thread. That is why the bucket is cheap: its state is two numbers, its update is one multiplication, and its memory never grows.

Production needs a few more states than this chapter's bucket. A limit can be **shared** across processes, which needs an atomic update instead of a local subtraction. A limit can be **partitioned** per tenant, which needs one bucket per tenant plus a rule for the shared pool. And a refusal can be **queued** rather than dropped, which turns the gate into a scheduler — Lesson 38's territory. The state exists so that the code has somewhere to put its uncertainty instead of hiding it.

> **Common mistake.** Treating a token as a request. A token is whatever the caller declares it to be. If one request can cost 1 token and another can cost 10,000, then counting requests is not counting cost. Price the work in the resource that is actually scarce, and check the price against reality afterwards.

<a name="chapter-section-8"></a>

## 8. The mathematics of the admitted-cost bound

Everything so far has been about one bucket, one burst, a handful of requests. Now step back and ask what the bucket guarantees over any interval, no matter how the requests arrive. The answer is a piece of arithmetic that explains why the bucket has no boundary seam.

Start with the refill rule. Between two updates at times $t_0$ and $t$, where $t$ is the later time and $t_0$ is the earlier one, the bucket gains $r(t - t_0)$ tokens, capped at $C$. Write the token count after refilling as $b(t) = \min(C, b(t_0) + r(t - t_0))$.

Here $b(t)$ is the tokens available at time $t$, $b(t_0)$ is the tokens available at time $t_0$, $r$ is the refill rate in tokens per second, and $t - t_0$ is the elapsed time in seconds. The $\min$ is the cap: the bucket never holds more than $C$.

Now consider any interval of length $\Delta t$, where $\Delta t$ is the duration in seconds. How much work can the bucket admit inside it? At the start of the interval, the bucket holds at most $C$ tokens — it can never hold more. During the interval, it gains at most $r\Delta t$ tokens, because the refill adds $r$ per second and the interval lasts $\Delta t$ seconds. Admitted work spends tokens, and tokens are never created except by the refill, so the total admitted cost $A(\Delta t)$ satisfies:

$$A(\Delta t) \leq C + r\Delta t$$

Here $A(\Delta t)$ is the total cost admitted during the interval, $C$ is the capacity, $r$ is the refill rate, and $\Delta t$ is the interval length. That is the derivation. It takes one paragraph, but it deserves a slow reading, because it is the whole guarantee: **the bucket admits at most capacity plus rate times time, over any interval, starting anywhere**. There is no window to straddle, because the bound does not mention windows at all.

Work it out for numbers you can feel. Take $C = 5$ and $r = 2$ tokens per second. Over $\Delta t = 10$ seconds, the bound is $5 + 2 \times 10 = 25$. Measured on the reference implementation, with one unit request every 0.1 seconds from $t = 0$ to $t = 10$, exactly 25 requests were admitted — the bound is tight, not loose.

Over $\Delta t = 0.002$ seconds, the bound is $5 + 2 \times 0.002 = 5.004$, so at most 5 unit requests can be admitted — which is the Section 6 measurement. Over a long interval, the $C$ term stops mattering and the rate dominates: over 1,000 seconds, the bound is $5 + 2{,}000 = 2{,}005$, which is essentially 2 per second.

![Admitted cost against interval length](../../docs/diagrams/textbook/31-bound-line.svg)
**Figure 31.7.** The bound $C + r\Delta t$ for $C = 5$, $r = 2$: a burst of 5 is possible at once, then admission grows at 2 per second. The fixed window's double burst at a boundary breaks this bound.

Now the assumptions, because they matter as much as the formula. The derivation assumed the clock never goes backwards, the costs are honest, and a single bucket sees every request. Real systems violate all three. Clocks jump, and the code rejects backwards time rather than trusting it. Costs are declared by the caller, and a wrong declaration breaks the bound silently — Lesson 32 exists to check declarations.

And two buckets in two processes each enforce their own bound, so the total can be twice the intended limit. The bound is a guarantee about one bucket, not about a fleet.

So $A(\Delta t) \leq C + r\Delta t$ is not a prediction of a real provider's bill. Treat anyone who quotes it as one with suspicion. It is a teaching model, and its value is what it motivates: price work honestly, share one bucket per limit, and measure refusals. The bound is the reason the engineering exists.

It tells you that a burst is bounded and a rate is bounded, whatever the arrival pattern, and that the fix for a broken bound is structural — one shared counter, honest costs — not a better prompt.

The waiting time follows from the same arithmetic. If the bucket holds $b$ tokens and a request costs $c > b$, the shortfall is $c - b$ tokens, and the refill supplies $r$ per second, so the wait is $w = (c - b)/r$ seconds, where $w$ is the waiting time, $c$ is the cost, $b$ is the tokens on hand, and $r$ is the refill rate.

With $C = 5$, $r = 2$, and $b = 0.5$ tokens, a cost-1 request waits $(1 - 0.5)/2 = 0.25$ seconds — which is exactly the Section 3 trace, where the request at $t = 0.25$ was refused with 0.5 tokens and the request at $t = 0.5$ was admitted with 1.

And if $c > C$, the wait is infinite: no amount of waiting helps, which is the oversized-cost case from Section 5.

<a name="chapter-section-9"></a>

## 9. The cost of a gate

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the gate itself costs, because a gate that is slower than the work it guards is worse than no gate.

Look again at the code. Each `take` does one subtraction to compute elapsed time, one multiplication for the refill, one `min` for the cap, and one comparison for the admission check. That is a constant amount of work per request — $O(1)$ time, where $O(1)$ means the work does not grow with the number of past requests.

The state is two numbers — a token count and a timestamp — so the memory is also $O(1)$. A bucket that has served a million requests costs exactly as much per request as a bucket that has served ten.

Compare that with the sliding window from Section 6. A sliding window must remember every request inside its window, so its memory grows with the arrival rate: at 1,000 requests per second with a 60-second window, it stores 60,000 timestamps. The bucket stores two numbers. That is the trade the bucket makes: it forgets the history and keeps only the count, and in exchange it gets constant memory and constant time.

The same forgetting is also the bucket's limit. Because it keeps no history, it cannot answer questions about the past: which tenant spent the most, when the last burst happened, whether refusals are rising. Those questions need metrics recorded outside the bucket — a counter incremented on each refusal, a histogram of wait times. The bucket is a gate, not an observatory. Record the decisions elsewhere, and keep the gate itself small.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-request cost, repeated across a flood, becomes a structural problem — or, in the bucket's case, a structural solution. The response is also the same in both cases: do not just try harder. Change the structure — one shared counter, honest costs, constant memory. That is what agent engineering is.

<a name="chapter-section-10"></a>

## 10. Bucket, fixed window, sliding window, leaky bucket

Four words from Section 6 deserve a fuller treatment now that you have seen the bucket working, because choosing between them is the first throttling decision in any agent project, and it is easy to get wrong.

A **fixed window** divides time into intervals and allows at most $C$ requests per interval. It is the simplest gate, the cheapest to implement, and the leakiest: a burst can straddle a boundary and deliver twice the nominal rate. Use it when the provider's rule is literally stated per window, and the boundary burst is acceptable.

A **token bucket** refills continuously and admits at most $C + r\Delta t$ over any interval. It absorbs bursts up to $C$ and caps the long-run rate at $r$, with constant memory. Use it when the rule is a rate and the burst matters — which is the usual case for an agent calling a metered API.

A **sliding window** counts the requests inside a moving window of recent time. It closes the boundary seam like the bucket, but it must store every recent request, so its memory grows with the rate. Use it when you need an exact count of recent requests rather than a token balance — for example, when the rule is "at most 100 requests in any rolling 60 seconds" and the provider enforces exactly that.

A **leaky bucket** is the mirror image of the token bucket: requests enter a queue and leak out at a fixed rate. It smooths bursts into a steady stream instead of refusing them, which is useful when the work must eventually happen and waiting is acceptable. Its cost is the queue: under overload, the queue grows without bound unless it is capped, and a capped queue is a refusal by another name — Lesson 38's territory.

These four compose. A token bucket can guard the front door while a leaky bucket smooths the work behind it. A fixed window can enforce a provider's calendar rule while a bucket enforces your own smoother rate. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Match the gate to the rule that is actually enforced, and price the work in the resource that is actually scarce. A gate that counts the wrong thing, or enforces the wrong rule, is worse than no gate: it gives false confidence while the real limit breaks.

The common failure is the reverse: reaching for a distributed, multi-limit, metrics-rich limiter to solve a problem that one local bucket handles cleanly. Each additional mechanism adds cost, latency, and failure surfaces. A single agent calling one API does not need a fleet-wide quota service. If you find yourself designing one for a task you could describe in a paragraph, stop and write the bucket first.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "The bucket guarantees the provider will not throttle me."** No. The bucket limits what your code starts. The provider has its own limits, its own counting, and its own clock. If your declared costs are wrong, or a second process has its own bucket, the provider will throttle you anyway. A local gate and a provider limit are two different gates.

> **Misunderstanding 2 — "A bigger capacity means a faster agent."** No. Capacity controls the burst, not the rate. Over a long run, the bucket admits about $r$ per second no matter how large $C$ is. A bigger bucket lets a longer burst through and then refills at the same speed — and a burst that is too large can trip the provider's own burst protection.

> **Misunderstanding 3 — "A refused request is a failed request."** No. A refusal is the gate doing its job. The request did not fail; it was not admitted. What happens next — wait, shed, escalate — is a policy decision, and a system that treats every refusal as an error will retry itself into a worse overload.

> **Misunderstanding 4 — "Rate limiting and concurrency limiting are the same thing."** No. A rate limit caps how fast work starts; a concurrency limit caps how much work is in flight. An agent can respect a rate limit and still drown a downstream service with slow, overlapping calls. You need both, and they are different numbers.

> **Misunderstanding 5 — "The bucket is the whole throttling design."** No. The bucket is the admission decision. A throttling design is the bucket plus a cost model, a refusal policy, metrics, and coordination across processes. A bucket without those is a demo. A bucket with them is a system.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a bucket by hand before trusting it.

### Q1 · Beginner: trace the bucket

**Question.** A bucket has capacity $C = 3$ and refill rate $r = 2$ tokens per second, starting full. Requests arrive: cost 3 at $t = 0$, cost 1 at $t = 0$, cost 1 at $t = 0.5$, cost 1 at $t = 0.5$, cost 3 at $t = 100$. Which are admitted, and how many tokens remain after each?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** At $t = 0$ the bucket holds 3. The cost-3 request is admitted, leaving 0. The cost-1 request at the same instant sees 0 tokens and is refused, leaving 0. At $t = 0.5$, the refill adds $2 \times 0.5 = 1$ token. The cost-1 request is admitted, leaving 0.

The next cost-1 request at the same instant is refused. At $t = 100$, the refill would add $2 \times 100 = 200$ tokens, but the cap holds it at 3. The cost-3 request is admitted, leaving 0.

**Answer.** Admit, refuse, admit, refuse, admit. Tokens after each step: 0, 0, 0, 0, 0.

**What this teaches.** Refusals spend nothing, the refill is capped at capacity, and a long idle period refills to full and no further. This is the measured trace from Section 3, and it is also the lab's contract test.

</details>

### Q2 · Calculation: the admitted-cost bound

**Question.** A bucket has $C = 5$ and $r = 2$ tokens per second. What is the maximum total cost it can admit over 10 seconds? Over 0.002 seconds? A simulation with one unit request every 0.1 seconds admitted 25 requests over 10 seconds — does that violate the bound?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The bound is $A(\Delta t) \leq C + r\Delta t$. Over 10 seconds: $5 + 2 \times 10 = 25$. Over 0.002 seconds: $5 + 2 \times 0.002 = 5.004$, so at most 5 unit requests. The simulation admitted 25, which equals the bound exactly — it does not violate it, it meets it. The bound is tight: a bucket that starts full and receives a steady stream of unit requests admits exactly $C + r\Delta t$ over a long interval.

**Answer.** At most 25 over 10 seconds; at most 5 unit requests over 0.002 seconds. The simulation's 25 meets the bound exactly.

**What this teaches.** The bound is a guarantee about one bucket, not a prediction of a provider's bill. It assumes honest costs, a non-backwards clock, and a single bucket seeing every request. When any of those fails, the bound fails silently — which is why Lesson 32 checks declarations and why one limit needs one shared bucket.

</details>

### Q3 · Coding: implement and test the refusal paths

**Question.** Add tests for an oversized cost, a backwards clock, and a refusal that spends nothing.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing "this must not happen" is to check the token count after the event, not just the return value. A refusal that secretly spent tokens would return `False` correctly and still corrupt the bucket — only the count exposes it.

```python
b = Bucket(5, 2)
assert b.take(6, 0) is False      # oversized: can never fit
assert b.take(6, 100) is False    # still never fits, even full
assert b.tokens == 5              # the refusals spent nothing
b.take(5, 100)                    # drain it to 0
try:
    b.take(1, 99)                 # clock goes backwards
except ValueError as exc:
    assert "request" in str(exc)
assert b.tokens == 0              # the rejected request spent nothing
```

Trace the first block: a cost-6 request against capacity 5 is refused at $t = 0$ and again at $t = 100$, when the bucket is full at 5 tokens. The token count stays 5 after both refusals, which proves refusals are free. The second block drains the bucket, then passes a timestamp of 99 after the clock reached 100. The bucket raises `ValueError`, and the count stays 0.

**What this teaches.** Test the state, not just the return value. A gate's promises are about what it does to its own state — never negative, never over capacity, refusals free — and those promises are only visible in the count.

</details>

### Q4 · Intermediate: waiting instead of refusing

**Question.** Extend the bucket so a caller can wait for tokens instead of being refused, and state when waiting is the wrong choice.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Add a `wait_time(cost, now)` method that returns how long until the request would be admitted, using the Section 8 formula $w = \max(0, (c - b')/r)$, where $b'$ is the refilled token count, $c$ is the cost, and $r$ is the refill rate. If $c > C$, return infinity — or raise — because no wait will ever help. The caller sleeps for $w$, then calls `take` again; the second call recomputes the refill from the new time, so the admission is exact rather than predicted.

Waiting is the wrong choice when the wait is unbounded or the work is stale: a request that would wait 10 minutes for a token is usually better shed, and a request whose answer is no longer needed should be dropped, not queued. Waiting is also wrong when many callers wait at once — they wake together and stampede the bucket.

Add jitter to the sleep, or admit one waiter at a time through a queue. A production design adds a deadline: wait at most $D$ seconds, then shed with a clear refusal.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that the bucket actually protects a provider account?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a workload that covers steady arrivals, bursts straddling a window boundary, oversized requests, and a second process with its own bucket. For each case, record the provider's rule — requests per second, tokens per minute, burst cap — and the bucket's parameters. Run the workload against a fake provider that counts admissions exactly and reports throttling events. Report the admitted cost over several intervals against the $C + r\Delta t$ bound, the refusal rate, the worst burst over 0.002-second windows, and the number of provider throttling events.

For a stochastic workload, use paired arrivals and record the seeds, so that the comparison measures the gate rather than the luck of a particular sample. Prefer a single shared bucket per limit. Enable a waiting policy with a deadline when refusals are expensive, and shed with a clear message when they are cheap.

**Limits.** A fake provider establishes mechanism behavior, not live-provider behavior. A bucket that is perfect against a simulated counter can still fail against a real provider with a different clock, a different counting rule, or a hidden burst cap. Production requires metrics on real refusal rates, coordination across processes, and online evaluation against the provider's actual throttling events — none of which a frozen suite can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A token bucket holds at most $C$ tokens, refills at $r$ per second, and admits work only while tokens cover its cost — a burst up to $C$, a long-run rate of $r$. Refusals spend nothing, the refill is capped at capacity, and the clock must never go backwards. Over any interval $\Delta t$, the admitted cost is bounded by $C + r\Delta t$, which is why the bucket has no window boundary to straddle.

The gate costs $O(1)$ time and $O(1)$ memory per request, because its entire state is one count and one timestamp. And the bucket is the admission decision, not the whole design — the cost model, the refusal policy, the metrics, and the coordination are what make it a system.

**Self-check.** Can you explain the inputs, the state, the outputs, and the refusal paths without naming a provider? Can you derive the $C + r\Delta t$ bound, and say which of its three assumptions fails first in a real deployment? Can you write a new assertion, add it to the tests, and show it failing on an incorrect implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 31-rate-limit --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into distributed buckets and the fixed-window comparison. Lesson 32 turns the gate into a ledger: reserving worst-case cost before a call and settling the actual cost afterwards.
