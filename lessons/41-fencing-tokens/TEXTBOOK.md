# Fencing tokens: a lease is permission, a token is proof

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 40, especially deterministic replay and event ordering

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working lease and a sink that rejects stale writes, and a concrete sense of what a token actually proves. Second pass: Sections 5–9, then try the advanced assignment in the [deep dive](DEEP_DIVE.md) and change one variable at a time.

The mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the `highest` check will feel earned rather than arbitrary.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a fence](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the lease and the sink](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: what can fencing not see?](#chapter-section-6)
- [7. From code to a state machine](#chapter-section-7)
- [8. The mathematics of the token order](#chapter-section-8)
- [9. The cost of fencing](#chapter-section-9)
- [10. Three ways to stop a stale worker](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a fence

Worker A has token 7 and B has token 8, but the sink has only seen 7. When does it start rejecting late writes from A?

![Three-panel example: Sink has only seen 7 — Token 7 may still be accepted — The sink can't see the lease update / New worker writes — Token 8 raises the high-water mark — The next comparison starts at 8 / Old worker arrives late — Token 7 → rejected — 7 is lower than the recorded 8](../../docs/diagrams/textbook/41-mobile-example.svg)
**Figure 41.1.** 7 is lower than the recorded 8.

Imagine two workers, A and B, sharing one downstream resource — a database row, a file, a payment queue. Only one of them should be writing at a time, so a coordinator hands out leases: a lease is permission to work for a bounded time. Worker A acquires a lease at time 0 with a time-to-live of 5. A is the owner until time 5.

Now A pauses. A garbage-collection stall, a network partition, a slow disk — the cause does not matter. A is frozen from time 2 to time 8, and it does not know it has been frozen. At time 5 the lease expires. The coordinator, which has heard nothing from A, hands the lease to B. B starts working and writes its result.

At time 8, A wakes up. As far as A knows, it still holds the lease: nobody told it otherwise, and its own clock says nothing useful because it was frozen. A finishes its work and writes its result — overwriting B's newer result with A's stale one. The lock did not stop A, because A never checked the lock. A checked it once, at time 0, and has believed the answer ever since.

That is the problem a fencing token solves, and the solution is smaller than the word suggests. Every time the coordinator hands out a lease, it also hands out a monotonically increasing token: 1, then 2, then 3. The worker must present its token with every write, and the resource accepts a write only if the token is at least as large as the highest token it has already accepted.

A presents token 1 after B has already written with token 2, and the resource rejects it. The stale write never lands.

> **Key idea.** A lease tells a worker it may write. A fencing token lets the resource tell a worker it may not. The check happens at the resource, not in the worker, because the worker is exactly the part that cannot be trusted to know it is stale. If you remember one sentence from this chapter, remember that one.

The mechanism that does this is two small classes — a lease coordinator that counts upward, and a sink that remembers the highest token it has seen — plus one rule: the token check and the write must be atomic. But that rule hides a distinction that confuses almost everyone the first time they meet it: fencing stops stale writes *after* a newer token has reached the resource. It does not stop them before. That is the whole chapter, stated in advance.

![A asleep under a big Zzz while B writes with token 2 and the sink stops A's late write with token 1](../../docs/diagrams/textbook/41-sleeping-writer.svg)

**Figure 41.2.** A sleeps through its lease while B writes with token 2; the sink stops A's late write with token 1. The check happens at the resource, not in the worker.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later section will feel mysterious.

### lease

A lease is time-bounded permission to do a job, granted by a coordinator. It has an owner, an expiry time, and a token. Here a lease is granted by `acquire(now, ttl)`, where `now` is the current monotonic time, `ttl` is the time-to-live, and the lease expires at `now + ttl`. A lease does not revoke itself in the worker: a paused worker keeps believing it holds the lease until something tells it otherwise.

### fencing token

A fencing token is a monotonically increasing number that identifies one generation of ownership. Each new lease receives a token one higher than the previous one: 1, then 2, then 3. Here the token is an integer, and "monotonically increasing" means every token the coordinator issues is strictly larger than every token it issued before. The token is the proof of recency: a larger token means a later generation.

### monotonic clock

A monotonic clock is a clock that never goes backwards. Here `now` is read from such a clock, and the coordinator enforces it: any call with a `now` smaller than the largest `now` it has seen raises `ValueError`. Wall time is not monotonic — it can jump backwards when the system clock is corrected — so a lease built on wall time can expire early, late, or never.

### sink

A sink is the protected downstream resource: the place writes land. Here the sink is a single object with a `write(token, value)` method. The sink remembers the highest token it has accepted, and it is the sink — not the worker, not the coordinator — that decides whether a write is stale. The sink's memory is the fence.

### stale write

A stale write is a write issued by a worker whose ownership has already passed to a newer generation. Here it is any write whose token is smaller than the highest token the sink has accepted. A stale write is not a malformed write: it is well-formed, correctly signed, and wrong. That is what makes it dangerous.

Notice what is missing from these definitions. There is no mention of consensus, of a distributed lock service, or of a quorum. That is deliberate. This chapter isolates one component — a single-threaded coordinator and a single sink, both in memory — and studies it until it is boring. Real lock services add persistence, replication, and failure detection around it, and Section 9 says exactly what this chapter does not cover.

One more distinction, because it prevents a common confusion later: **fencing is not idempotency**. Fencing rejects a write whose token is older than the highest accepted. Idempotency makes a repeated write with the same key harmless. A retry of the same token passes the fence — the token is not older — and applies its effect a second time. The sink in this chapter accepts a repeated token. That is a deliberate teaching gap, and Section 5 shows it measured.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch two workers go through a lease handover. Worker A acquires a lease at time 0 with a TTL of 5; worker B takes over at time 5. Here is the whole run, exactly as the code in Section 4 produces it:

| Step | Call | Result | Sink state after |
|---|---|---|---|
| 1 | `lease.acquire(0, 5)` | `1` (A's token, expires at 5) | `highest = 0, value = None` |
| 2 | `lease.acquire(4, 5)` | `None` (lease still active) | unchanged |
| 3 | `lease.acquire(5, 5)` | `2` (B's token, expires at 10) | unchanged |
| 4 | `sink.write(2, "new")` | `True` | `highest = 2, value = "new"` |
| 5 | `sink.write(1, "old")` | `False` (stale) | `highest = 2, value = "new"` |
| 6 | `sink.write(2, "retry")` | `True` (same token) | `highest = 2, value = "retry"` |

Walk through it slowly, because every later section refers back to this table.

The first call grants token 1 and sets the expiry to $0 + 5 = 5$. Here 0 is the acquisition time, 5 is the TTL, and the lease is valid for times $t$ with $0 \leq t < 5$. The second call, at time 4, is inside the lease: $4 < 5$, so the coordinator returns `None` instead of a new token. **A lease that is still active cannot be re-acquired.** The third call, at time 5, is exactly at the expiry: $5 < 5$ is false, so the lease is free, the token increments to 2, and the new expiry is $5 + 5 = 10$.

The fourth call is B's write with token 2. The sink's highest accepted token is 0, and $2 \geq 0$, so the write is accepted and the highest becomes 2. The fifth call is A's late write with token 1. The sink's highest is now 2, and $1 < 2$, so the write is rejected and the value stays `"new"`. **The stale write never lands.** The sixth call is B retrying with the same token 2.

The token is not older than the highest — it is equal — so the write is accepted and the value becomes `"retry"`. Fencing stopped the stale write. It did not stop the duplicate.

Three things in this table deserve attention.

First, **the boundary is exact**. A call at time 5, exactly when the lease expires, gets a new token. A call at time 4.999 does not. There is no grace period, no fuzz, no "close enough". The comparison is `now < until`, a strict inequality, and the exact-equality case belongs to the new lease. If the code used `<=` instead, a lease would live one instant longer than its TTL promised, and a worker could write after its successor had already been granted the lease.

Second, **the sink's decision depends only on the highest token it has seen**. It does not know about leases, expiries, or workers. It knows one number — the highest accepted token — and one rule: accept a write if and only if its token is at least that number. That simplicity is the design. The sink cannot be confused by a worker's story about why its token should be accepted, because the sink never hears the story.

Third, notice what does not happen. The sink never asks the coordinator whether token 1 is still valid. It never checks a clock. **The token is the whole protocol.** The coordinator's job ends when it issues the token; from then on, the sink enforces recency alone. That separation is what lets fencing work even when the coordinator is unreachable — the sink does not need it anymore.

Now consider the unhappy version of the same run, the one the tests in [test_lab.py](test_lab.py) actually check. A lease acquired at time 10 is followed by an acquisition at time 9 — a clock going backwards — which raises `ValueError`. An acquisition with a TTL of 0 raises `ValueError`. And a sink write with token 0 is rejected with `False`. Each failure protects a different part of the contract. Section 5 is entirely about these endings.

![Number line 0 to 10 with lease bars for token 1 and token 2, a None flag at time 4, and the sink's memory highest = 2](../../docs/diagrams/textbook/41-lease-timeline.svg)

**Figure 41.3.** Token 1 covers 0 to 5, token 2 covers 5 to 10, and a second acquire at time 4 is refused. The sink remembers only one number: the highest token it has accepted.

<a name="chapter-section-4"></a>

## 4. Building the lease and the sink

Here is the complete teaching implementation. It is twenty-six lines long, and you should read every one of them, because there is nothing else hiding behind it — no lock service, no consensus, no hidden state.

```python
class Lease:
    def __init__(self):
        self.token, self.until, self.last = 0, float("-inf"), float("-inf")

    def acquire(self, now, ttl):
        import math
        if not math.isfinite(now) or not math.isfinite(ttl) or ttl <= 0 or now < self.last:
            raise ValueError("invalid monotonic time or ttl")
        if not math.isfinite(now + ttl):
            raise ValueError("invalid expiry")
        self.last = now
        if now < self.until:
            return None
        self.token += 1
        self.until = now + ttl
        return self.token

class Sink:
    def __init__(self):
        self.highest, self.value = 0, None

    def write(self, token, value):
        if type(token) is not int or token <= 0 or token < self.highest:
            return False
        self.highest, self.value = token, value
        return True
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The coordinator's state is three numbers: `self.token`, the last token issued, starting at 0; `self.until`, the expiry of the current lease, starting at negative infinity so that the first acquisition always succeeds; and `self.last`, the largest `now` ever seen, starting at negative infinity so that the first acquisition always passes the monotonicity check.

Three numbers are the whole coordinator. There is no list of workers, no table of leases, no background thread expiring old ones. Expiry is lazy: a lease is "expired" only when someone asks for a new one after its `until`.

The guard clause runs before any state changes: `if not math.isfinite(now) or not math.isfinite(ttl) or ttl <= 0 or now < self.last`. Four conditions, all load-bearing. `math.isfinite` rejects infinities and `NaN` for both inputs, because a single non-finite number would silently poison every later comparison. `ttl <= 0` rejects a zero or negative time-to-live: a lease that expires immediately, or before it starts, is not a lease. `now < self.last` rejects a clock going backwards: if the coordinator has seen time 10, a call stamped 9 means the caller's clock is wrong, and accepting it would let a lease be granted in the past. Anything failing these checks raises `ValueError("invalid monotonic time or ttl")` before the coordinator's state is touched.

The second guard is subtler: `if not math.isfinite(now + ttl)`. The expiry is computed as `now + ttl`, and for very large inputs that sum overflows to infinity. An infinite expiry would be a lease that never ends, granted silently. The code checks the sum and raises `ValueError("invalid expiry")` instead. The measured case: `acquire(1e308, 1e308)` raises, because $10^{308} + 10^{308}$ overflows to infinity in floating point. Here $10^{308}$ is the largest finite double, approximately $1.8 \times 10^{308}$, and doubling it exceeds the range.

Then the coordinator records the observation and decides: `self.last = now`, and `if now < self.until: return None`. The `last` update happens before the decision, so even a refused acquisition advances the monotonic clock — a caller cannot rewind the coordinator by asking and being refused. The decision itself is one comparison: if the current time is before the expiry, the lease is still active and the call returns `None`.

If not, the token increments, the expiry is set to `now + ttl`, and the new token is returned. The token increments by exactly 1 per granted lease, so the tokens are 1, 2, 3, and so on — a strictly increasing sequence, with no gaps and no reuse.

The sink's state is two values: `self.highest`, the highest token accepted so far, starting at 0; and `self.value`, the last accepted value, starting at `None`. The write rule is one line: `if type(token) is not int or token <= 0 or token < self.highest: return False`. Three rejections. `type(token) is not int` rejects floats, strings, and — subtly — booleans: `True` is an instance of `int` in Python, but `type(True) is not int` is `True`, so `True` is rejected as a token.

That strictness is deliberate: a boolean is never a legitimate generation number. `token <= 0` rejects zero and negative tokens, because the coordinator only ever issues tokens starting at 1. `token < self.highest` is the fence itself: any token older than the highest accepted is stale, and the write is rejected.

If none of the rejections fire, the write is accepted atomically with the update: `self.highest, self.value = token, value`. The two assignments happen together, in one statement, which is what "the check and the effect must be atomic" means in a single-threaded simulation. In a real sink backed by a database, the same property needs a conditional update — compare the stored token and write in one statement — because two concurrent writes could otherwise both pass the check and both land.

### Trying it with the worked example

Run the six calls from Section 3 and check that the answers match your hand computation:

```python
from solution import Lease, Sink

lease, sink = Lease(), Sink()
a = lease.acquire(0, 5)
assert a == 1
assert lease.acquire(4, 5) is None
b = lease.acquire(5, 5)
assert b == 2
assert sink.write(b, "new") is True
assert sink.write(a, "old") is False
assert sink.value == "new"
assert sink.write(b, "retry") is True
assert sink.value == "retry"
```

These assertions are the contract, written as checks. If your implementation in [exercise.py](exercise.py) passes them, it agrees with the hand computation. Run them with `python scripts/check.py 41-fencing-tokens --exercise`.

Two more measured facts are worth recording before moving on. Five sequential leases at times 0, 5, 10, 15, and 20 with a TTL of 5 produce tokens 1, 2, 3, 4, 5 — the token counts the generations, and each expiry is exactly one TTL after its acquisition. And the sink rejects every malformed token the same way: `Sink().write(0, "bad")`, `Sink().write(-1, "bad")`, `Sink().write(True, "bad")`, and `Sink().write(1.0, "bad")` all return `False`, each without changing the sink's state.

The sink never raises for a bad token; it refuses, and refusal is the correct response, because a sink that raised on a stale write would force every caller to handle an exception for a routine event.

### What this code is not

This is not a distributed lock service. There is no persistence — if the coordinator restarts, its token counter restarts at 0, and a token 1 issued after the restart collides with the token 1 issued before it. It is not a consensus protocol either: one coordinator, one memory, no quorum, no failover.

And it is not an idempotency system: the sink accepts a repeated token, as the sixth call in Section 3 showed, so a retried write applies twice. That gap is the subject of Lesson 28, the outbox pattern, and of the fencing-plus-idempotency comparison in Section 10.

That spareness is the point. When you later use a production lock service, it will do many things at once: persist its counter, replicate it, detect failures, renew leases in the background. Each of those features will be easier to understand because you have already seen the twenty-six lines underneath. Production services add durability. They do not change the token.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A fence that only works when everything goes right is a demo. The interesting part of the design is the failure exits, because a lease meets far more pauses, clock jumps, and stale writes in production than clean handovers. There are four failure modes in this chapter, and one silent danger outside the code.

**A clock going backwards.** An acquisition at time 9 after an acquisition at time 10 raises `ValueError("invalid monotonic time or ttl")`. The test in [test_lab.py](test_lab.py) checks exactly this: `lease.acquire(10, 1)` followed by `lease.acquire(9, 1)`. The monotonicity check exists so that a caller with a broken clock cannot obtain a lease stamped in the past — a lease in the past would expire immediately or, worse, confuse the expiry arithmetic for every later call.

**A nonpositive or non-finite TTL.** An acquisition with a TTL of 0 raises `ValueError`, and the test checks `lease.acquire(12, 0)`. The measured cases go further: a TTL of $-1$, a `NaN` time, an infinite time, and an infinite TTL all raise the same error. A zero TTL would grant a lease that is already expired, which is worse than no lease at all: the worker would believe it holds permission that the coordinator considers already gone.

**An overflowing expiry.** An acquisition of `acquire(1e308, 1e308)` raises `ValueError("invalid expiry")`, because the sum overflows to infinity. Without the second guard, the coordinator would record an infinite `until` and never grant another lease — a single bad call would permanently wedge the coordinator. The guard exists so that a broken caller fails loudly at acquisition, instead of silently bricking the lock service.

**A malformed token at the sink.** A write with token 0, a negative token, a boolean, or a float all return `False`. The test checks `Sink().write(0, "bad")`; the other three were verified separately. Notice what the sink does **not** do: it does not raise. A stale write is a routine event in a system with fencing — it is the expected outcome when a paused worker wakes up — and routine events deserve a return value, not an exception.

> **Common mistake.** Checking the lease in the worker instead of the token at the resource. A worker that asks "is my lease still valid?" gets an answer that is already stale by the time it acts on it — the worker may pause between the check and the write. The check must happen where the write happens, at the sink, atomically with the effect, or it checks nothing at all. Section 6 measures the window where even that is not enough.

**The silent danger: a repeated token is not a stale token.** The sixth call in Section 3 showed it: `sink.write(2, "retry")` returns `True` and overwrites `"new"` with `"retry"`. Fencing stops a write from an older generation. It does nothing about a write from the same generation applied twice. If the effect is "charge the customer", a retried write charges twice, and the fence watched it happen.

Fencing is not idempotency, and a system that needs both must build both: the token for recency, and a separate idempotency key for duplicates. Confusing the two is how a team ships fencing, tests it against stale workers, and discovers the duplicate charge in production.

One more detail deserves a second look: the coordinator's `last` field. Suppose the coordinator has seen time 10, and a caller asks at time 9 and is refused. If the refusal did not advance `last`, the caller could keep asking at time 9 forever, and each refusal would leave the coordinator exactly where it was. Advancing `last` on every call means the coordinator's clock only moves forward, and a caller that keeps presenting old times keeps failing — which is the correct outcome for a caller whose clock is wrong.

<a name="chapter-section-6"></a>

## 6. The hard question: what can fencing not see?

So far fencing has looked airtight: the stale write is rejected, the sink remembers, the token counts upward. Now the question that justifies the careful wording in Section 1. What happens when the stale worker writes *before* the new worker's first write reaches the sink?

Consider the timeline. A acquires token 1 at time 0, expiring at 5. A pauses. B acquires token 2 at time 5. But B's first write does not reach the sink immediately — B has work to do first, or the network is slow. Suppose B's first write lands at time 8. Between time 5 and time 8, the sink has seen only token 1. It has no way of knowing that token 2 exists.

If A wakes up at time 7 and writes with token 1, the sink accepts it. The token is not older than the highest accepted — it is equal to it, because the sink's highest is still 1, or 0 if A never wrote. The write lands, and B's newer ownership is violated before B ever touched the resource. **Fencing alone cannot detect expiration.** It can only detect that a newer token has already been accepted, and until that happens, the sink cannot infer anything about the lease.

![Timeline 0 to 10 with a shaded window between 5 and 8 where the sink cannot see token 2](../../docs/diagrams/textbook/41-blind-window.svg)

**Figure 41.4.** B gets token 2 at 5 but its first write lands only at 8; between 5 and 8 the sink cannot see token 2, so A's late write with token 1 slips through. Fencing works only after a newer token has landed.

The vulnerable window is the interval between B acquiring its token and B's first write reaching the sink. Its length is not fixed by the protocol: it is the time B spends working before its first write, plus the network delay, plus any queueing at the sink. In the example above it is $8 - 5 = 3$ time units, where 8 is the time B's first write lands and 5 is the time B acquired its token.

In a real system it could be milliseconds or minutes, and the longer it is, the more stale writes slip through. Nothing in the token protocol shortens it. The only thing that shortens it is B writing early — touching the sink as soon as it acquires the lease, before doing the slow work — so that the fence is raised before A can wake up.

There is a second, quieter gap in the same shape. Suppose A writes with token 1 at time 4, while its lease is still valid, and the write is slow: it sits in a queue and reaches the sink at time 7, after B has already written with token 2 at time 6.

The sink rejects it, because by then the highest is 2. But suppose the order is reversed: A's slow write reaches the sink at time 5.5, and B's first write reaches it at time 6. The sink accepts A's write, then accepts B's. The final value is B's, so the outcome is correct — but only because B wrote last. **The sink orders writes by arrival, not by token.** The token decides acceptance; arrival decides the final value among accepted writes.

> **Key idea.** Fencing is a filter, not a clock. It rejects writes that are older than what the sink has already accepted. It cannot reject a write the sink has no reason to suspect, and it cannot order writes that arrive out of order. The vulnerable window is real, it is measurable in time, and the only cure is to raise the fence early — write with the new token as soon as the lease is granted.

A production system needs one more piece that this chapter's code does not provide: a way to make the fence visible before the first write. Some systems have the new worker write a "claim" record the moment it acquires the lease, so that any stale write arriving afterwards is rejected even if the real work has not started.

Others give the sink a clock and an expiry, so that the sink itself can reject a token whose lease has passed. Both add machinery the teaching code deliberately omits — and both are worth building only after you have measured the window in your own system, because the window is the only number that says whether the gap matters.

<a name="chapter-section-7"></a>

## 7. From code to a state machine

Up to now we have talked about fencing as code. It is useful to step back and describe it as a state machine, because the state machine makes the design's promises explicit — and explicit promises can be tested.

Represent the coordinator's state as $(t, u, l)$, where $t$ is the last token issued, $u$ is the expiry of the current lease, and $l$ is the largest time ever seen. Here $t$ is a nonnegative integer, $u$ and $l$ are monotonic times, and the coordinator starts at $(0, -\infty, -\infty)$. Represent the sink's state as $(h, v)$, where $h$ is the highest token accepted and $v$ is the last accepted value. Here $h$ is a nonnegative integer starting at 0, and $v$ starts as `None`.

A state machine describes categories of state and the transitions allowed between them. The lease and the sink have a small set of transitions, and every path in the code maps to exactly one of them:

| Event | Transition | Invariant |
|---|---|---|
| `acquire` after expiry | $(t, u, l) \to (t+1, now+ttl, now)$ | Tokens strictly increase |
| `acquire` inside a lease | state unchanged, return `None` | $t$ and $u$ unchanged |
| `acquire` with a bad clock or TTL | — → REJECTED | State untouched, error raised |
| `write` with $token \geq h$ | $(h, v) \to (token, value)$ | $h$ never decreases |
| `write` with $token < h$ | state unchanged, return `False` | $h$ and $v$ unchanged |

Read the invariant column as a list of promises. Each one is a property you can write a test for. "Tokens strictly increase" is a test: acquire five leases in sequence and check that the tokens are 1, 2, 3, 4, 5. " $h$ never decreases" is a test: write with tokens 2, then 1, then 3, and check that the highest is 3 and the value is the one written with token 3. The state machine turns good intentions into checkable facts.

The sink's invariant deserves its own name, because it is the safety property of this chapter:

$$h_{n+1} \geq h_n$$

Here $h_n$ is the highest token accepted after $n$ writes, and $h_{n+1}$ is the highest after $n+1$ writes. In words: the highest accepted token never goes down. The proof is one line: a write is accepted only if its token is at least the current highest, so the new highest is the maximum of the old highest and the token, and a maximum never decreases. Every accepted write moves the fence forward or leaves it where it is; no accepted write ever moves it back.

Production needs a few more states than this chapter's lease and sink. A lease can be RENEWED, extending its expiry without changing its token — and renewal has its own failure mode, because a renewal that arrives after the lease expired must be refused, not granted. A coordinator can CRASH, and on restart it must recover a token counter larger than any token it issued before the crash, or the new token 1 will collide with the old token 1 and the fence will accept stale writes from before the crash.

And a sink can be PARTITIONED from the coordinator, in which case the sink must keep enforcing the fence from its own memory alone — which is exactly why the sink's memory, not the coordinator's, is the fence.

> **Common mistake.** Treating the token as a timestamp. A token counts generations: 1, then 2, then 3. A timestamp measures time, and time is not generation — two leases can be granted in the same millisecond, and a clock correction can make a later lease carry an earlier timestamp. The token orders ownership. The clock only bounds how long one generation may last.

<a name="chapter-section-8"></a>

## 8. The mathematics of the token order

Everything so far has been about one handover. Now step back and prove the safety property, because the proof shows where the guarantees come from — and where they stop.

Start with the token sequence. The coordinator issues tokens by incrementing a counter, so the $n$-th granted lease receives token:

$$t_n = n$$

Here $t_n$ is the token of the $n$-th granted lease, and $n$ counts the grants starting from 1. The first lease gets token 1, the second gets token 2, and so on. The sequence is strictly increasing: $t_{n+1} = n + 1 > n = t_n$. No token is ever reused, and no token is ever skipped. That is arithmetic, not policy: the counter increments by exactly 1 per grant, and no code path decrements it.

Next, the expiry arithmetic. A lease granted at time $now$ with time-to-live $ttl$ expires at:

$$until = now + ttl$$

Here $now$ is the acquisition time, $ttl$ is the time-to-live, and $until$ is the expiry. The lease is active for times $t$ with $now \leq t < until$, and free for $t \geq until$. The boundary is exact: at $t = until$ the lease is free, which is why `acquire(5, 5)` after `acquire(0, 5)` returns a new token. The measured check: `acquire(0, 5)` gives token 1 with `until` 5, and `acquire(9.999, 5)` after `acquire(5, 5)` returns `None`, because $9.999 < 10$.

Now the safety theorem. Claim: once the sink has accepted a write with token $k$, no write with a token smaller than $k$ will ever be accepted afterwards.

$$h \geq k \text{ after accepting token } k, \text{ forever}$$

Here $h$ is the highest token the sink has accepted, and $k$ is any token the sink has accepted. Prove it from the sink's invariant in Section 7: the highest never decreases, so once it reaches $k$ it stays at least $k$ forever, and any later write with a token smaller than $k$ is smaller than the highest and is rejected. The proof is short because the sink does the hard work: one number, one comparison, and the monotonicity is enforced by the rule itself.

Two consequences follow that are worth stating plainly. First, the theorem is about the sink's memory, not about the workers. It says nothing about a stale worker that has not yet written, and nothing about a stale write that arrives before any newer token reaches the sink — the vulnerable window from Section 6.

The theorem's hypothesis is "once the sink has accepted a write with token $k$", and until that hypothesis is true, the theorem says nothing at all. Second, the theorem does not say the newest token's value wins. It says the oldest tokens lose. Among the accepted writes, the last one to arrive determines the value, and arrival order is the network's business, not the token's.

The clock rule has its own arithmetic, and it is worth writing down. The coordinator records the largest time it has seen:

$$l_{n+1} = \max(l_n, now_{n+1})$$

Here $l_n$ is the largest time seen after $n$ calls, $now_{n+1}$ is the time of the next call, and $\max$ takes the larger of its two arguments. A call is accepted only if $now_{n+1} \geq l_n$ — the new time is at least the largest seen so far. In words: the coordinator's clock never goes backwards, and any caller whose clock is behind is rejected. The rule is enforced before the lease decision, so a refused call still advances the clock, and a caller cannot rewind the coordinator by failing.

![Staircase of tokens 1 to 5 with the highest accepted never going down and token 1 bouncing off step 2](../../docs/diagrams/textbook/41-staircase.svg)

**Figure 41.5.** Tokens climb 1, 2, 3, 4, 5, and the highest accepted never goes down; token 1 bounces off step 2. Once the sink has accepted token k, no smaller token is ever accepted again.

The vulnerable window from Section 6 can also be written as arithmetic, and the formula shows what controls it. If B acquires token 2 at time $t_a$ and its first write reaches the sink at time $t_w$, then the window is:

$$W = t_w - t_a$$

Here $W$ is the length of the vulnerable window, $t_a$ is the acquisition time, and $t_w$ is the arrival time of B's first write. In the example, $t_a = 5$ and $t_w = 8$, so $W = 3$ time units. The window is the time B spends before its first write plus the network delay, and the protocol cannot shrink it — only B's behavior can, by writing early.

A window of zero would require B's first write to arrive at the instant of acquisition, which is impossible over a real network. The window is always positive, and the honest question is never "how do we eliminate it?" but "how short can we make it, and what happens inside it?"

<a name="chapter-section-9"></a>

## 9. The cost of fencing

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what fencing costs, and where that cost is paid.

First, the cost of the check itself. The coordinator holds three numbers and the sink holds two, so the state is $O(1)$ — constant, independent of how many leases have been granted or how many writes have landed. Here $O(1)$ means the cost does not grow with the number of operations.

Each acquisition is a handful of comparisons and one increment; each write is one comparison and at most one assignment. There is no list to scan, no table to grow, no history to replay. Fencing is cheap because the whole protocol is one number per side: the next token, and the highest accepted.

Second, the cost of renewal. A lease lasts `ttl` time units, so a worker whose job takes longer must renew. With a TTL of 5 and a job that takes 60 time units, the worker needs $\lceil 60 / 5 \rceil = 12$ leases, where $\lceil x \rceil$ is the ceiling function, the smallest integer greater than or equal to $x$, and $60 / 5 = 12$ exactly.

Renewing at half the TTL, which is the usual practice so that a single slow renewal does not let the lease lapse, doubles that to 24 renewals. Each renewal is one coordinator call, and each call is a chance for the coordinator to be unreachable — which is why production systems renew early and often, and why a lease that cannot be renewed must stop the worker rather than let it continue on an expired lease.

A worker that keeps working after its renewal fails is exactly the stale worker this chapter exists to stop.

Third, the cost of the coordinator's memory. The token counter is a single integer, and Python integers have no fixed upper bound, so the counter itself never overflows. But the counter's persistence is the real cost: if the coordinator restarts and its counter restarts at 0, the next token 1 collides with the token 1 issued before the crash, and the fence accepts stale writes from before the crash as if they were current.

The fix is to persist the counter — to disk, to a replicated store — and to recover it to a value larger than any token ever issued. That persistence is the most expensive part of a real lock service, and it is the part this chapter's in-memory coordinator deliberately omits. A fence whose counter can rewind is not a fence; it is a suggestion.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-operation property, repeated across many operations, becomes a structural property of the system. The token increments by 1 per grant, so after a thousand grants the token is a thousand. The highest never decreases, so after a thousand writes the fence has only moved forward.

The response is also the same in both cases: keep the token strictly increasing, keep the check atomic with the write, and let the sink enforce what the worker cannot.

<a name="chapter-section-10"></a>

## 10. Three ways to stop a stale worker

Three approaches sit on the same spectrum, and choosing between them is easier once you have seen the fence working. They differ in one thing: where the staleness is detected.

A **lease alone** grants time-bounded permission and trusts the worker to stop when it expires. It is simple, it is the method the other two are built from, and it is wrong for a paused worker: Section 1 showed A sleeping through its own expiry and writing afterwards, and no part of the lease can stop it, because the lease lives in the worker's belief, not in the resource.

Use it to understand the idea. Do not use it to protect a downstream write, ever, in any system where a worker can pause — and in a system with garbage collection, networks, and disks, a worker can always pause.

**Lease plus fencing**, this chapter's method, issues a monotonically increasing token with each lease and has the sink reject any token older than the highest it has accepted. It is the practical version: the check happens at the resource, atomically with the write, and the stale write in Section 3 is rejected with the value untouched.

Its weakness is the one Section 6 measured: the fence only rises when a newer token reaches the sink, so a stale write inside the vulnerable window still lands. It is also not idempotency: a repeated token applies twice.

**Fencing plus idempotency** adds a separate idempotency key to every write, so that a repeated write with the same key is harmless even though it passes the fence. It is the method production systems prefer, because it closes both gaps at once: the token stops the older generation, and the key stops the duplicate within a generation.

Its weakness is the bookkeeping: the sink must store the keys it has seen, the keys must be retained long enough to catch late retries, and the key store itself needs the same atomicity as the fence. Fencing plus idempotency trades storage and complexity for completeness, and the trade is only good when duplicates are as dangerous as stale writes — which, for a payment, they are.

These three compose in history, not in code: the lease alone is the bug the other two fix, fencing is the fix for a stale worker, and idempotency is the fix for a repeated write. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with a lease plus fencing, and have the new worker touch the sink as soon as it acquires the lease, so the fence rises early. If the effect must happen exactly once, add an idempotency key — the token proves recency, the key proves uniqueness, and neither can do the other's job. Never rely on the lease alone, however tempting the simplicity looks — the sleeping worker in Section 1 is what that simplicity costs.

The common failure is the reverse: shipping fencing, testing it against stale workers, and discovering the duplicate charge in production — because the team tested the token and forgot the retry. Test both gaps, or the second one will test you.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "A lease stops a stale worker."** No. A lease gives a worker permission for a bounded time. A paused worker does not know its lease expired, and nothing in the lease can tell it. Only the token at the resource can stop it, because only the resource knows a newer generation exists.

> **Misunderstanding 2 — "Fencing makes stale writes impossible."** No. Fencing makes stale writes impossible *after* a newer token has reached the sink. Inside the vulnerable window — between the new lease and the new worker's first write — a stale write still lands. A fence that has not been raised yet protects nothing.

> **Misunderstanding 3 — "A repeated write is safe because fencing rejected the stale one."** No. Fencing rejects an older token. A repeated write carries the same token, which is not older, so the fence lets it through and the effect applies twice. Fencing is not idempotency, and a retried charge is a second charge.

> **Misunderstanding 4 — "The token is a timestamp."** No. The token counts generations: 1, then 2, then 3. A timestamp measures time, and two leases can be granted in the same millisecond. The token orders ownership; the clock only bounds how long one generation may last.

> **Misunderstanding 5 — "If the coordinator is down, fencing stops working."** No. The coordinator's job ends when it issues the token. The sink enforces the fence from its own memory, and it needs no coordinator to do it. What stops working when the coordinator is down is the granting of *new* leases — which is a liveness problem, not a safety problem, and the fence keeps rejecting stale writes throughout.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a handover by hand before trusting it.

### Q1 · Beginner: trace a handover

**Question.** A lease is acquired at time 0 with a TTL of 5. Trace `acquire(4, 5)`, `acquire(5, 5)`, `sink.write(2, "new")`, and `sink.write(1, "old")`. Give the result of each call and the sink's state after it.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The first acquisition grants token 1 with expiry $0 + 5 = 5$. The call at time 4 is inside the lease, because $4 < 5$, so it returns `None` and nothing changes. The call at time 5 is exactly at the expiry, because $5 < 5$ is false, so it grants token 2 with expiry $5 + 5 = 10$.

The write with token 2 is accepted, because the highest is 0 and $2 \geq 0$, so the highest becomes 2 and the value becomes `"new"`. The write with token 1 is rejected, because the highest is 2 and $1 < 2$, so the value stays `"new"`.

**Answer.** `None`; `2`; `True`, highest 2, value `"new"`; `False`, highest 2, value `"new"`.

**What this teaches.** The boundary is exact: time 5 is free, time 4.999 is not. If you expected the call at time 5 to return `None`, re-read the comparison: it is `now < until`, a strict inequality, and exact equality belongs to the new lease.

</details>

### Q2 · Calculation: how many renewals?

**Question.** A job takes 60 time units and the lease TTL is 5. How many leases does the worker need if it renews at expiry, and how many if it renews at half the TTL? What is the token of the last lease in each case?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Renewing at expiry, the worker needs $\lceil 60 / 5 \rceil = 12$ leases, where $\lceil x \rceil$ is the ceiling function and $60 / 5 = 12$ exactly. The tokens run 1 through 12, so the last lease has token 12. Renewing at half the TTL, the worker renews every 2.5 time units, so it needs $\lceil 60 / 2.5 \rceil = \lceil 24 \rceil = 24$ leases, and the last lease has token 24.

Each renewal is one coordinator call, and a renewal that arrives after the lease expired must be refused, not granted.

**Answer.** 12 leases, last token 12; 24 leases, last token 24.

**What this teaches.** Renewal is not free: it costs coordinator calls, and each call is a chance for the coordinator to be unreachable. If you thought the worker could renew once and be done, check the expiry arithmetic: a lease lasts `ttl` time units, and a 60-unit job outlives a 5-unit lease twelve times over.

</details>

### Q3 · Coding: implement and test the failure exits

**Question.** Implement `Lease.acquire(now, ttl)` and `Sink.write(token, value)`, and add tests for a backwards clock, a zero TTL, and a stale write.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): the coordinator validates monotonic time and TTL, checks the expiry, and increments the token; the sink rejects non-integer, nonpositive, or older tokens, and otherwise updates the highest and the value atomically. The tests in [test_lab.py](test_lab.py) check the backwards clock (`acquire(10, 1)` then `acquire(9, 1)` must raise `ValueError`), the zero TTL (`acquire(12, 0)` must raise `ValueError`), and the stale write (`sink.write(1, "old")` after `sink.write(2, "new")` must return `False` with the value still `"new"`). Add a test of your own for the overflowing expiry:

```python
def test_overflow_expiry(self):
    with self.assertRaises(ValueError):
        Lease().acquire(1e308, 1e308)
```

Trace it: $10^{308} + 10^{308}$ overflows to infinity in floating point, so `math.isfinite(now + ttl)` is `False`, and the second guard raises `ValueError("invalid expiry")` before the coordinator's state is touched.

**What this teaches.** Negative tests — tests that something *must* fail — are how you prove the guards work. A test suite that only checks successful handovers cannot catch an implementation that silently accepts a backwards clock or grants a lease that never expires.

</details>

### Q4 · Intermediate: the vulnerable window

**Question.** A acquires token 1 at time 0 with a TTL of 5. B acquires token 2 at time 5, but B's first write reaches the sink at time 8. A wakes up at time 7 and writes with token 1. Is A's write accepted? How long is the vulnerable window, and what would shorten it?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Between time 5 and time 8, the sink has seen only token 1, so its highest is at most 1. A's write with token 1 is not older than the highest, so the sink accepts it. The window is $W = t_w - t_a = 8 - 5 = 3$ time units, where $t_a = 5$ is B's acquisition time and $t_w = 8$ is the arrival time of B's first write.

The only thing that shortens it is B writing earlier — touching the sink as soon as it acquires the lease, before doing the slow work — so that the fence rises before A can wake up.

**Answer.** Yes, A's write is accepted; the window is 3 time units; B writing immediately after acquiring shortens it.

**What this teaches.** Fencing is a filter, not a clock: it rejects writes older than what the sink has accepted, and it cannot reject a write the sink has no reason to suspect. If you expected A's write to be rejected, you were assuming the sink knows about token 2 — and the sink only knows what has reached it.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that fencing actually stops stale writes, rather than merely changing the numbers?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a fake lock service that issues increasing generations, and a fault schedule with clock jumps, worker pauses, and delayed writes. Interleave expiry, renewal, and crash around the handover, and compare three designs: lease-only, a fenced sink, and a fenced sink with idempotency keys. Count stale writes accepted, duplicate effects applied, and writes rejected, for each design, over the same schedule.

The fenced sink should show zero stale writes accepted after a newer token reaches it, and the fenced-plus-idempotent sink should additionally show zero duplicate effects from same-token retries. Include the vulnerable window explicitly: delay B's first write and count the stale writes that land inside it, and report the window length alongside the counts.

If the fenced sink ever accepts a stale write after a newer token arrived, or the idempotent sink ever applies a duplicate, say so in the report rather than assuming the textbook is right.

**Limits.** A fake lock service with virtual time establishes mechanism behavior, not production performance. It has a single coordinator, no persistence, no network partitions, and no external APIs that cannot check fencing tokens. A real deployment adds all four, and any of them can dominate the effect of the fence. State these limits in the report, alongside the results, and do not present virtual-time numbers as evidence about a distributed lock service.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A lease is time-bounded permission, and a paused worker keeps believing it holds the lease after it has expired — so the lease alone cannot stop a stale write. A fencing token is a monotonically increasing generation number, and the sink accepts a write only if its token is at least the highest it has already accepted, which makes the highest never decrease.

The check and the write must be atomic at the resource, because a worker that checks its own lease is checking a fact that is already stale. Fencing stops stale writes after a newer token reaches the sink, but not inside the vulnerable window before the new worker's first write lands — and the only cure is to raise the fence early.

Fencing is not idempotency: a repeated token passes the fence and applies twice, so an effect that must happen exactly once needs a separate key. And the token counter must survive a coordinator restart, or the fence rewinds and starts accepting the past as if it were the present.

**Self-check.** Can you explain the inputs, the state, the outputs, and the termination conditions without naming a lock service? Can you trace the six calls in Section 3 by hand and say why the fifth is rejected and the sixth is accepted? Can you write a new assertion, add it to the tests, and show it failing on an incorrect implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 41-fencing-tokens --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into leases versus downstream fencing and a layered research experiment. Lesson 42 turns the fence into a boundary — the point where the question stops being "who holds the lease?" and becomes "who is allowed to do this at all?"
