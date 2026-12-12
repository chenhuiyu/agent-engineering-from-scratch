# Memory TTL: how long a fact stays true

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** L3 · **Suggested time:** 90–180 min with the exercises · **Prerequisites:** Lesson 25 (memory versioning), especially explicit conflicts

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working time-aware memory and a concrete sense of what "expired" really means. Second pass: Sections 5–9, then replay the experiment in Section 6 yourself and change one variable at a time.

The mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the half-open interval will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs an expiry date](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the memory](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: how long should a fact live?](#chapter-section-6)
- [7. From code to a state machine](#chapter-section-7)
- [8. The mathematics of staleness and refetch](#chapter-section-8)
- [9. The cost of remembering everything](#chapter-section-9)
- [10. No TTL, fixed TTL, type-specific TTL, and invalidation](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs an expiry date

A quote is cached at second 100 for 30 seconds. Do reads at 129 and 130 return the same result?

![Three-panel example: Cache the quote — Expires at 130 — Usable only before expiry. / Read at second 129 — Quote is returned — The quote has not expired yet. / Read at second 130 — The quote expires; miss — Fetch again; don't rely on the old quote.](../../docs/diagrams/textbook/81-mobile-example.svg)
**Figure 81.1.** Fetch again; don't rely on the old quote.

Imagine your agent remembers that the on-call engineer this week is Priya. On Monday it pages Priya, and that is correct. On Friday the rota changes and the on-call engineer is now Mateo — but nobody tells the agent. On Saturday the agent pages Priya again, at 3 a.m., about an outage she no longer owns. The memory was correct when it was written. It is wrong now. Nothing in the memory says so.

What went wrong is not mysterious once you see the arithmetic. A memory without an expiry date is a claim that a fact stays true forever. Most facts do not. Rotas change, prices change, opening hours change, people change their minds. A store that never forgets is a store that eventually serves stale facts with the same confidence as fresh ones — and the agent cannot tell the difference, because the store never recorded when the fact stops being trustworthy.

This is the problem a time-to-live was built for. A TTL attaches an expiry date to a fact at write time: the fact is valid until a deadline, and after the deadline a read returns nothing instead of a stale value. The mechanism is small — a timestamp, a duration, a comparison — but the semantics are the whole chapter: what "valid" means, what happens exactly at the boundary, and what expiry does and does not do to the stored data.

> **Key idea.** A TTL is a promise about freshness, not a deletion. It says "trust this fact until this time, and after that, ask again." If you remember one sentence from this chapter, remember that one.

The rest of this chapter is the engineering that makes that promise safe: how the clock is guarded, how the boundary is defined, how expiry interacts with overwrites, and how you tell a memory that forgets too slowly from one that forgets too fast.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later section will feel mysterious.

### time-to-live (TTL)

A time-to-live, written $\tau$, is a duration: how long a stored fact stays valid after it is written. Here $\tau$ is a positive, finite number, measured in the same units as the clock. A TTL of $\tau = 5$ means the fact is valid for five time units after its write time, and not one unit longer.

### expiry and deadline

The deadline of a fact written at time $w$ with TTL $\tau$ is $w + \tau$, where $w$ is the write time and $\tau$ is the TTL. The fact is valid for reads with a read time $t$ satisfying $w \leq t < w + \tau$, and expired for reads with $t \geq w + \tau$. Here $t$ is the time of the read, and the interval $[w, w + \tau)$ is half-open: it includes its start and excludes its end.

### validity interval

The validity interval of a fact is the half-open interval $[w, w + \tau)$, where $w$ is the write time and $\tau$ is the TTL. A read inside the interval returns the value. A read at or after the end returns `None`. The interval is half-open on purpose: a fact written at 10 with TTL 5 is valid at 14.999 and expired at 15, with no ambiguous instant in between.

### logical expiry

Logical expiry is the moment a fact stops being returned, whether or not its bytes are still stored. A read after the deadline returns `None`, and the caller must treat that as "unknown — go and find out", not as "the fact is false". Logical expiry is a decision about what reads may see. It says nothing about what is physically stored.

### monotonic clock

A monotonic clock is a clock that never goes backwards. This chapter's memory keeps one: `self.last` records the latest time it has ever seen, and any operation stamped with an earlier time is rejected. Here "earlier" means strictly less than `self.last`. The guard exists because a clock that runs backwards can resurrect expired facts — a read stamped 9 after a read stamped 10 would see the world as it was before the fact expired.

Notice what is missing from these definitions. There is no mention of wall-clock time, time zones, or a network time service. That is deliberate. This chapter's clock is an abstract, caller-supplied number, and the memory only promises consistency relative to that clock: times never go backwards, and validity is decided by comparison. Real systems must decide which physical clock to trust, and Section 10 returns to that choice.

One more distinction, because it prevents a common confusion later: **expiry is not deletion.** Logical expiry hides a fact from reads. Physical deletion removes its bytes. This chapter's memory does the first and never the second — after a fact expires, its row is still sitting in the dictionary, invisible to reads but present in storage. Section 5 shows how to observe that, and Section 9 explains why the distinction matters for privacy.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a single fact go through its life. Write `"fact"` under key `"a"` at time $t = 10$ with TTL $\tau = 5$. Here $t = 10$ is the write time $w$ and $\tau = 5$ is the TTL, so the deadline is $w + \tau = 10 + 5 = 15$ and the validity interval is $[10, 15)$. Work through it slowly, because every later section refers back to this trace.

Read at $t = 14.9$. The read time satisfies $10 \leq 14.9 < 15$, so the read is inside the interval and returns `"fact"`. Read at $t = 14.999999$. Still inside the interval, still `"fact"` — the fact is valid until the last representable instant before 15, not until some rounded value.

Read at $t = 15$. Now $t \geq w + \tau$, so the read is expired and returns `None`. There is no instant at which the fact is both valid and expired. The boundary is a single point, and the half-open interval puts that point on the expired side.

![Timeline 10 to 16: valid until 15, expired after; flag at 15, magnifier at 14.999](../../docs/diagrams/textbook/81-ttl-timeline.svg)
**Figure 81.2.** The fact is valid on [10, 15): a read at 14.999 still returns it, but at 15 the interval has closed. The boundary is a single point, and it belongs to the expired side.

| Time $t$ | $t < 15$? | Result |
|---|---|---|
| 10 | yes | `"fact"` (just written) |
| 14.9 | yes | `"fact"` |
| 14.999999 | yes | `"fact"` |
| 15 | no | `None` (expired) |
| 16 | no | `None` (expired) |

Three things in this table deserve attention.

First, **the boundary is exact, not approximate**. The fact is valid at 14.999999 and expired at 15. A comparison using `>` instead of `>=` would return the value at 15 — one stale read, at exactly the instant the fact stops being trustworthy. The test in [test_lab.py](test_lab.py) checks this boundary directly: `get("a", 14.9)` must return `"fact"` and `get("a", 15)` must return `None`. If your implementation uses the wrong comparison, this test is the one that catches it.

Second, **an expired read returns `None`, not an error**. Expiry is a normal event, like a cache miss: the fact is no longer available, and the caller should go and find the current value. Raising an exception would turn every expired fact into a crash, and a memory full of expiring facts would crash constantly. `None` is the honest answer: "I do not know anymore."

Third, **the interval starts at the write time, not at the first read**. A fact written at 10 with TTL 5 expires at 15 whether anyone reads it or not. Reading does not extend the TTL — this chapter's `get` never refreshes the deadline.

Now the overwrite version of the same run. Write `"old"` at $t = 1$ with TTL 1, so its deadline is 2. Then write `"new"` at $t = 2$ with TTL 2, so its deadline is 4. Read at $t = 3$: the stored row is now `("new", 4)`, and $3 < 4$, so the read returns `"new"`.

Read at $t = 4$: $4 \geq 4$, expired, `None`. The overwrite replaced both the value and the deadline. A memory that replaced the value but kept the old deadline would expire `"new"` at 2 — before it was even written — and a memory that kept the old value would answer stale. The test checks this too: after the two writes, `get("a", 3)` must return `"new"`.

<a name="chapter-section-4"></a>

## 4. Building the memory

Here is the complete implementation. It is short, and you should read every line of it, because there is nothing else hiding behind it — no background thread, no hidden state, no magic.

```python
class Memory:
    def __init__(self):
        self.data={};self.last=float("-inf")
    def clock(self,now):
        import math
        if not math.isfinite(now) or now<self.last:raise ValueError("invalid clock")
        self.last=now
    def put(self,key,value,now,ttl):
        import math
        if not math.isfinite(ttl) or ttl<=0 or not math.isfinite(now+ttl):raise ValueError("invalid ttl")
        self.clock(now);self.data[key]=(value,now+ttl)
    def get(self,key,now):
        self.clock(now)
        row=self.data.get(key)
        if row is None or now>=row[1]:return None
        return row[0]
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`__init__` builds the state: `self.data` is a dictionary from keys to `(value, deadline)` pairs, and `self.last` is the monotonic clock's high-water mark, starting at negative infinity so that any finite first time is accepted. Each row stores the deadline directly — `now + ttl` computed once at write time — rather than storing the write time and the TTL separately. That choice makes every read a single comparison instead of an addition plus a comparison, and it means the deadline is fixed at write time and can never drift.

`clock` is the guard for the monotonic clock. It rejects any `now` that is not finite — infinities and `NaN` are not times — and any `now` that is less than `self.last`, the latest time seen so far. Anything failing these checks raises `ValueError("invalid clock")` before any state changes. Then it records the new high-water mark: `self.last = now`.

Every operation in the class passes through `clock`, including reads: a `get` at time 10 moves the clock to 10, and a later `get` at time 9 is rejected, even though the read itself would have changed nothing. That strictness is deliberate. A clock that is allowed to go backwards for reads but not for writes is a clock that can still resurrect expired facts, because the expiry decision depends on the read time.

`put` validates first, then writes. The guard checks three things: the TTL must be finite, the TTL must be positive (`ttl <= 0` is rejected — a zero or negative TTL would be a fact that is already expired at birth), and `now + ttl` must be finite, so that adding the TTL cannot overflow to infinity.

Anything failing raises `ValueError("invalid ttl")` before the clock is touched or the row is stored. Then `self.clock(now)` advances the clock, and `self.data[key] = (value, now + ttl)` stores the value with its deadline, replacing any previous row for the key — value and deadline together, as Section 3 required.

`get` is three lines. `self.clock(now)` advances the clock and rejects backwards time. Then the row is looked up: if there is no row, the key was never written, and the answer is `None`. If there is a row, the expiry check is `now >= row[1]` — the read time against the stored deadline — and an expired row returns `None` exactly like a missing one.

Only a row that exists and is still inside its interval returns its value, `row[0]`. Note what `get` does not do: it does not delete the expired row, it does not refresh the deadline, and it does not distinguish "never written" from "expired" in its return value. All three are deliberate, and Sections 5 and 9 explain each one.

### Trying it with the Section 3 trace

Run the trace from Section 3 through the code and check that the answers match your hand computation:

```python
m = Memory()
m.put("a", "fact", 10, 5)
assert m.get("a", 14.9) == "fact"
assert m.get("a", 15) is None
m.put("a", "old", 1, 1)
```

Wait — that last line cannot run as written. The clock has already advanced to 15, and a `put` at time 1 is a backwards step, so `clock` rejects it with `ValueError("invalid clock")`. That is the guard working. Use a new object for the overwrite trace:

```python
m2 = Memory()
m2.put("a", "old", 1, 1)
m2.put("a", "new", 2, 2)
assert m2.get("a", 3) == "new"
assert m2.get("a", 4) is None
```

Trace it by hand before you run it. The first put stores `("old", 2)`. The second put replaces the row with `("new", 4)` — new value, new deadline. The read at 3 is inside $[2, 4)$ and returns `"new"`; the read at 4 is at the deadline and returns `None`. These assertions are the contract, written as checks — they are the tests in [test_lab.py](test_lab.py). Run them with `python scripts/check.py 81-memory-ttl --exercise`.

### What this code is not

This is not a distributed store. Nothing here handles two processes, a network, or a shared disk, and a monotonic timestamp from another process may not be comparable to this one's clock at all. This is not a persistent store either: the dictionary lives in memory, and a restart loses every fact and resets the clock to negative infinity. And this is not a deletion mechanism — expiry hides facts from reads but never removes their bytes, and Section 9 is about what that gap costs.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A memory that only works when everything goes right is a demo. The interesting part of the design is the failure modes, because a memory meets far more awkward inputs in production than clean ones. There are five failure modes in this chapter, and one silent danger outside the code.

**Clock rollback.** A read or write stamped earlier than the latest time seen raises `ValueError("invalid clock")`. Concretely: after `put("a", "x", 10, 5)`, a `get("a", 9)` raises, and so does a `put("b", "y", 9, 5)`. The danger it prevents is resurrection: at time 9 the fact is still valid, so a backwards read would return a value that the clock has already moved past.

Without the guard, a stale replica or a retried request with an old timestamp could bring expired facts back to life. The guard's price is strictness — a legitimate caller with a slightly skewed clock is rejected outright — and Section 10 discusses when that price is too high.

**Invalid TTL.** A TTL of 0, a negative TTL, an infinite TTL, or a `NaN` TTL all raise `ValueError("invalid ttl")`. A zero TTL would be a fact expired at birth: written and unreadable in the same instant, which is a contradiction, not a policy. A negative TTL is worse — its deadline lies before its write time, so the validity interval is empty and the row can never be read.

An infinite TTL is a fact that never expires, which is exactly the no-TTL memory this chapter is trying to replace, smuggled in through the back door. Each is rejected at write time, before the row exists.

**Overflow.** The guard also checks `math.isfinite(now + ttl)`. A write at a huge time with a huge TTL could overflow to infinity, and an infinite deadline would never expire — the same smuggled no-TTL memory, this time through arithmetic. The check makes the overflow loud instead of silent. In practice this matters most when the clock is wall-clock seconds since the epoch (already above 1.7 billion) and the TTL comes from untrusted configuration.

**The wrong boundary comparison.** The expiry check is `now >= row[1]`, with `>=`. A check using `>` would return the value at exactly the deadline — one stale read at the precise instant the fact stops being trustworthy. The test catches it: `get("a", 15)` must return `None` for a fact written at 10 with TTL 5. This is the single most likely off-by-one error in the chapter, and it is worth a dedicated test because the two versions agree on every time except the boundary itself.

**Expiry is not erasure.** After `put("a", "fact", 10, 5)` and a read at 15, the fact is logically expired — reads return `None` — but the row is still physically present: `"a" in m.data` is `True`, and the dictionary still holds `("fact", 15)`. Lazy expiry hides data; it does not remove it. A memory that promises deletion on expiry must do more work than this chapter's code, and Section 9 measures how much more.

> **Common mistake.** Treating `None` from `get` as "the fact is false". `None` means "unknown": the key was never written, or it expired, or it was overwritten and the new row expired. The caller cannot distinguish these cases from the return value, and must not conclude that the fact is false. An expired on-call rota does not mean there is no on-call engineer; it means go and find out who it is now.

**The silent danger: the clock is caller-supplied.** Nothing in this code checks that `now` is a real time. A caller that passes a counter, a timestamp from another machine, or a wall clock that jumps backwards at a daylight-saving change can break every guarantee in this chapter without raising an error. The monotonic guard catches backwards steps within one `Memory` object, but it cannot catch two objects disagreeing about what time it is. Which clock to trust is a deployment decision, and Section 10 names the options.

<a name="chapter-section-6"></a>

## 6. The hard question: how long should a fact live?

So far the argument for TTL has been a story about one stale page. Stories are cheap. The honest question is what a TTL costs and what it buys, measured on a workload where facts actually change — and "actually change" here means a fact with a known change schedule, read often, by a caller that refreshes the fact whenever it changes.

The experiment simulates 60 reads, one per second from $t = 0$ to $t = 59$. The truth changes every 20 seconds: version `v0` is true from 0 to 19, `v1` from 20 to 39, `v2` from 40 to 59. A writer re-puts the current version whenever the truth changes, and the reader reads once a second.

Four memories are compared: no TTL (the fact is put once at $t = 0$ and never refreshed), TTL 5, TTL 10, and TTL 25. Each number below is a real run of the code, not a prediction.

![Truth staircase v0, v1, v2; no-TTL memory stuck at v0; TTL memory drops to gaps](../../docs/diagrams/textbook/81-ttl-staircase.svg)
**Figure 81.3.** Truth steps up every 20 seconds (v0, v1, v2). A memory with no TTL stays stuck at v0; a memory with a TTL misses and refetches every time its TTL runs out.

| Memory | Fresh reads / 60 | Misses / 60 | Stale reads / 60 |
|---|---:|---:|---:|
| No TTL (put once) | 20 | 0 | 40 |
| TTL 5 | 15 | 45 | 0 |
| TTL 10 | 30 | 30 | 0 |
| TTL 25 | 60 | 0 | 0 |

Read the table slowly, because it refuses to give a simple winner.

First, **no TTL is the worst option on the only metric that matters: 40 stale reads out of 60.** The fact was correct for its first 20 seconds and wrong for the next 40, and every one of those 40 reads returned the old version with full confidence. Zero misses is not a virtue here — it means the reader never once discovered the fact had changed. A memory that never misses and often lies is worse than a memory that sometimes admits it does not know.

Second, **a TTL trades misses for freshness, and the exchange rate is exact.** With TTL 10, each 20-second window contributes 10 fresh reads (seconds 0–9 after the write) and 10 misses (seconds 10–19, after expiry, before the next write). Three windows give 30 fresh and 30 misses. With TTL 5, each window gives 5 fresh and 15 misses: 15 fresh and 45 misses in total.

The general rule, for a change interval $T$ and a TTL $\tau$ shorter than $T$, is $\text{misses per window} = T - \tau$ reads — here $T = 20$, so TTL 10 misses 10 per window and TTL 5 misses 15. Shorter TTL means fewer stale reads and more refetches, and the price is paid in reads that return `None`.

Third, **TTL 25 breaks the trade-off, and the reason matters.** The TTL is longer than the 20-second change interval, so each write's deadline falls after the next write: the entry written at 0 expires at 25, but the writer already replaced it at 20, and the entry written at 20 expires at 45, but the writer replaced it at 40.

No read ever meets an expired entry, so there are 0 misses and 0 stale reads — 60 fresh out of 60. But notice what made that possible: the writer knew when the truth changed and re-put promptly. A TTL longer than the change interval only works when the writer refreshes reliably.

If the writer stops — a crashed updater, a missed event — the TTL is the only thing standing between the reader and a stale fact, and a long TTL means a long window of confident wrongness.

> **Key idea.** A TTL bounds how wrong a read can be, not whether a read is wrong. Without a TTL there is no bound at all: a fact can be stale for 40 seconds, 40 days, or forever. With a TTL of $\tau$, a stale read can only happen inside the window between a change and the next expiry — and in this experiment, where the writer refreshes on every change, that window is empty, so there are no stale reads at all.

There is one more number in this experiment that deserves a second look: the refetch rate. TTL 10 turns half of all reads into misses (30 of 60), and each miss is work the caller must do. TTL 5 turns three quarters into misses (45 of 60). The TTL converts silent staleness into visible misses, and the caller pays for every one of them.

<a name="chapter-section-7"></a>

## 7. From code to a state machine

Up to now we have talked about the memory as code. It is useful to step back and describe it as a state machine, because the state machine makes the design's promises explicit — and explicit promises can be tested.

The state of one key is $(v, d, L)$, where $v$ is the stored value (or nothing), $d$ is the stored deadline, and $L$ is the clock's high-water mark `self.last`. The validity of a read at time $t$ is a single comparison: the read is fresh exactly when $t < d$, where $t$ is the read time and $d$ is the deadline. Every event in the code maps to exactly one transition:

| Event | Transition | Invariant |
|---|---|---|
| Write at $t$ with TTL $\tau$ | absent/expired $\to$ valid until $t + \tau$ | $t \geq L$; $\tau > 0$; $t + \tau$ finite |
| Read at $t < d$ | valid $\to$ valid | Returns $v$; $L$ advances to $t$ |
| Read at $t \geq d$ | valid $\to$ expired | Returns `None`; row stays stored |
| Read/write at $t < L$ | any $\to$ rejected | `ValueError("invalid clock")`; nothing changes |
| Overwrite at $t$ | valid $\to$ valid until $t + \tau'$ | New value and new deadline together |

Read the invariant column as a list of promises. Each one is a property you can write a test for. "Returns `None`; row stays stored" is a test: expire a fact, read it, and check both the return value and the dictionary. "New value and new deadline together" is a test: overwrite a fact and check that the old deadline does not survive. "Nothing changes" is a test: attempt a backwards operation and check that the clock, the data, and the return values are all untouched.

The state machine also makes the half-open interval visible as a design decision rather than an accident. The interval $[w, w + \tau)$ includes its start because a fact must be readable at the instant it is written — a read at the write time is the most common read of all, and excluding it would make every fresh write unreadable.

It excludes its end because a fact must stop being readable at the instant its TTL runs out — including the end would grant one extra instant of trust that was never purchased. Both endpoints are load-bearing, and the test in Section 3 checks both: a read at 10 returns the value, and a read at 15 returns `None`.

![Three states: VALID, EXPIRED, REJECTED](../../docs/diagrams/textbook/81-ttl-states.svg)
**Figure 81.4.** Three states, three promises: a valid read returns the value, an expired read returns None while the row stays stored, and a backwards clock changes nothing.

A second property of the machine is worth naming, because it is easy to miss: **the clock advances on reads, not just on writes.** A `get` at time 10 sets $L = 10$, and a later `put` at time 9 is rejected. That means the read path can make a future write illegal, which surprises people who think of reads as side-effect-free.

The alternative — a clock that only advances on writes — would let a backwards read return a value the system has already moved past, which is the resurrection failure from Section 5. The design trades a surprising write rejection for an impossible stale read: a rejected write is loud and debuggable, while a resurrected fact is silent and wrong.

<a name="chapter-section-8"></a>

## 8. The mathematics of staleness and refetch

Everything so far has been about one fact and one experiment. Now step back and derive the two pieces of arithmetic that decide whether a TTL is worth its cost.

First, the staleness bound. Suppose the truth changes at some time $c$, and the memory holds a version written at $w \leq c$ with TTL $\tau$. The stored version becomes stale at $c$, and it stops being returned at its deadline $w + \tau$. So the window in which a read can return this stale version is $[c, w + \tau)$ — it starts at the change and ends at the deadline — and its length is $w + \tau - c$.

Here $w$ is the write time, $\tau$ is the TTL, and $c$ is the change time. Two consequences follow. If the writer refreshes promptly, so that it re-puts at $c$, the old row is replaced at $c$ and the stale window is empty in practice — no read ever sees the old version, which is why the Section 6 experiment measured zero stale reads at every TTL.

If the writer stops, so that $w$ is old, the window is long: a fact written at 0 with TTL 25 stays returnable until 25 no matter how many times the truth changes in between. **The TTL bounds the stale window by $\tau$ from the write, never from the change.** A long TTL with a dead writer is a long window of confident wrongness, and no TTL can fix a writer that has stopped.

Second, the refetch arithmetic from Section 6. Suppose the truth changes every $T$ seconds, the writer re-puts on every change, and reads arrive once a second. In each window of length $T$, the entry is fresh for the first $\tau$ seconds and expired for the remaining $T - \tau$ seconds, as long as $\tau < T$.

So the misses per window are $T - \tau$ reads, and the fresh reads per window are $\tau$. Here $T$ is the change interval and $\tau$ is the TTL. On the Section 6 numbers, $T = 20$: TTL 10 gives $20 - 10 = 10$ misses per window and 10 fresh reads, three windows giving 30 and 30 — exactly the measured table.

TTL 5 gives $20 - 5 = 15$ misses per window, three windows giving 45 — exactly the measured table. When $\tau \geq T$, the entry is replaced before it ever expires, so misses fall to zero — TTL 25 measured 0 misses — but only because the writer is reliable.

The formula is exact for this deterministic setup, and it is the right way to think about the trade-off: **each second of TTL buys one fresh read per window and costs nothing until the TTL exceeds the change interval, after which it buys nothing at all.**

The honest summary of the mathematics is one paragraph: validity is the half-open interval $[w, w + \tau)$, the stale window after a change is $[c, w + \tau)$ and is bounded by the TTL only from the write, and the refetch price is $T - \tau$ misses per change window when the TTL is shorter than the change interval. Everything else is engineering around this core, and Section 9 lists the largest gap.

<a name="chapter-section-9"></a>

## 9. The cost of remembering everything

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the memory remembers after a fact has expired — and what remembering costs.

Look again at the code. `get` never deletes an expired row. `put` only replaces the row for its own key. Nothing in the class ever removes a row. So expired rows accumulate, one per distinct key ever written, for the lifetime of the object. How bad is that? Measure it: write 1,000 distinct keys, one per second from $t = 0$ to $t = 999$, each with TTL 10, then advance the clock to 2000.

At $t = 2000$ every deadline has passed, so 0 rows are logically live — and all 1,000 rows are still physically present in the dictionary. The memory holds 1,000 dead rows and 0 live ones. Overwriting does not save it by itself: rewriting the same 10 keys 100 times each still leaves 10 rows, because each overwrite replaces its own row — but a workload that keeps meeting new keys grows without bound.

Now scale that up. An agent that writes one new fact a second with a one-hour TTL accumulates 3,600 dead rows an hour, 86,400 a day, and the dictionary keeps growing long after every fact in it has expired. The cost is memory, and it is also a privacy cost: a fact the user asked to forget, or a fact whose TTL promised it would stop being served, is still sitting in the dictionary, recoverable by anyone who can read the process memory or a heap dump.

Logical expiry is not deletion, and a system that treats it as deletion is misrepresenting its retention.

Two consequences follow.

First, **a TTL needs a sweeper.** A background pass that deletes rows whose deadline has passed turns logical expiry into physical deletion. The sweeper's cost is one scan of the dictionary per pass, and the pass interval is a trade-off of its own: sweep too often and the scan itself costs CPU; sweep too rarely and dead rows linger.

The simplest correct version is a periodic scan that deletes every row with $d \leq \text{now}$, where $d$ is the deadline and $\text{now}$ is the current time. This chapter's code has no sweeper, and that is a documented gap, not an oversight you should discover from a heap dump.

Second, **the refetch price from Section 6 is a real, recurring cost.** TTL 10 turned 30 of 60 reads into misses — a 50% refetch rate — and each miss is work the caller must do. A TTL that is too short does not make the system safer; it makes it busier, and a busy system under load starts timing out, which looks exactly like the staleness it was trying to prevent.

The TTL must be set from the change interval, not from superstition: Section 8's arithmetic says a TTL near the change interval $T$ buys nearly all the freshness for nearly no misses, and a TTL far below $T$ buys the same freshness for a flood of refetches.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-fact cost, repeated across many facts, becomes a structural problem. The response is also the same in both cases: do not just try harder. Change the structure — sweep the dead rows, set the TTL from the change interval, invalidate on events instead of guessing. That is what memory engineering is.

<a name="chapter-section-10"></a>

## 10. No TTL, fixed TTL, type-specific TTL, and invalidation

Four mechanisms sit on the same spectrum, and choosing between them is easier once you have seen the TTL working. They differ in one thing: what makes a fact stop being trusted.

**No TTL** trusts a fact forever. It is simple, it is the default of every dictionary, and it is correct exactly when facts never change. Its weakness is the one from Section 1: a fact can be stale for 40 seconds, 40 days, or forever, and no read will ever notice. Section 6 measured it: 40 stale reads out of 60. Use it for immutable facts — a user's name, a birth date, a constant — and nowhere else.

**Fixed TTL** gives every fact the same lifetime, which is this chapter's mechanism. It bounds the stale window by $\tau$ from the write, and its refetch price is $T - \tau$ misses per change window when $\tau < T$. Its weakness is the one from Section 8: one duration cannot fit facts that change at different rates.

A TTL of 25 is generous for a rota that changes weekly and reckless for a price that changes hourly. Use it when facts change at roughly the same rate, which is most agent memories at first.

**Type-specific TTL** gives each kind of fact its own lifetime: a rota gets a week, a price gets an hour, a user's stated preference gets a day. It is the same code with a table of durations instead of one constant, and it removes the worst of the fixed TTL's compromise. Its weakness is the table itself: every duration is a guess about a change rate, and a wrong guess is silent. Use it when you have measured change rates per fact type.

**Event-driven invalidation** does not guess at all: when the truth changes, an event deletes or refreshes the fact immediately. It has no stale window and no refetch price — the Section 6 table would read 60 fresh, 0 misses, 0 stale at any TTL, because the TTL would never be reached.

Its weakness is the event channel: something must reliably deliver the change, and a missed event leaves a stale fact with no TTL to catch it. Use it when changes are observable events — a webhook, a database trigger, a message — and keep a TTL as a backstop for the events that never arrive.

These four compose: a type-specific TTL with event-driven invalidation and a sweeper is the production default. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with a fixed TTL set near the measured change interval. Add type-specific TTLs when one duration visibly mistreats some fact types. Add invalidation when changes arrive as events you can subscribe to. Keep the TTL as a backstop in every case — it is the only mechanism that works when the writer, the events, and the sweeper all fail at once.

The common failure is the reverse: running no TTL on changing facts because the store never complained, and discovering the staleness from a user asking why the agent paged the wrong person at 3 a.m.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real trust.

> **Misunderstanding 1 — "Expired means deleted."** No. Expiry hides a fact from reads; deletion removes its bytes. This chapter's memory never deletes: after expiry the row is still in the dictionary, and Section 9 measured 1,000 dead rows still present after 1,000 writes. A retention promise needs a sweeper, not a TTL.

> **Misunderstanding 2 — "A longer TTL is always safer."** No. A longer TTL means a longer window of confident wrongness when the writer stops. Section 6's TTL 25 was perfect only because the writer refreshed reliably. With a dead writer, TTL 25 serves a stale fact for 25 seconds where TTL 5 would have admitted ignorance after 5.

> **Misunderstanding 3 — "A read refreshes the TTL."** No. In this chapter's code a `get` never touches the deadline. A fact written at 10 with TTL 5 expires at 15 no matter how often it is read. If reads refreshed the TTL, a popular stale fact would never expire at all — which is the opposite of what a TTL is for.

> **Misunderstanding 4 — "The clock is just the wall clock."** No. The clock is a caller-supplied number, and the memory only promises consistency relative to it. Wall clocks jump backwards at daylight-saving changes and disagree across machines. A monotonic clock, or a single authoritative time source, is a design decision, not a default.

> **Misunderstanding 5 — "`None` means the fact is false."** No. `None` means unknown: never written, expired, or overwritten and then expired. An expired on-call rota does not mean there is no on-call engineer. Treating an expired fact as a false fact is how agents confidently report things that are not true.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a memory by hand before trusting it.

### Q1 · Beginner: the boundary

**Question.** Write `"fact"` under key `"a"` at $t = 10$ with TTL 5. What does `get("a", 14.9)` return, what does `get("a", 15)` return, and why is there no ambiguous instant?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The deadline is $w + \tau = 10 + 5 = 15$, and the validity interval is the half-open $[10, 15)$. The read at 14.9 satisfies $10 \leq 14.9 < 15$, so it is inside the interval and returns `"fact"`. The read at 15 satisfies $15 \geq 15$, so it is expired and returns `None`.

There is no ambiguous instant because the interval includes its start and excludes its end: every time is either inside or outside, and the boundary point 15 belongs to exactly one side — the expired side.

**Answer.** `get("a", 14.9)` returns `"fact"`; `get("a", 15)` returns `None`. The half-open interval puts the boundary on the expired side.

**What this teaches.** The boundary is a single point, and the comparison operator decides which side owns it. A `>` where a `>=` belongs grants one stale read at exactly the instant the fact stops being trustworthy, and the test in [test_lab.py](test_lab.py) is the only thing that catches it, because the two versions agree everywhere else.

</details>

### Q2 · Calculation: misses per window

**Question.** The truth changes every $T = 20$ seconds, the writer re-puts on every change, and reads arrive once a second. For TTL 10 and TTL 5, how many misses and fresh reads are there in 60 seconds? What changes at TTL 25?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** In each 20-second window the entry is fresh for the first $\tau$ seconds and expired for the remaining $T - \tau$ seconds, as long as $\tau < T$. For TTL 10: $20 - 10 = 10$ misses and 10 fresh reads per window; three windows give 30 misses and 30 fresh reads.

For TTL 5: $20 - 5 = 15$ misses and 5 fresh reads per window; three windows give 45 misses and 15 fresh reads. At TTL 25, $\tau \geq T$, so each entry is replaced before it ever expires: 0 misses and 60 fresh reads — but only because the writer refreshes reliably.

**Answer.** TTL 10: 30 misses, 30 fresh. TTL 5: 45 misses, 15 fresh. TTL 25: 0 misses, 60 fresh, conditional on a reliable writer.

**What this teaches.** The refetch price is exact, not a feeling: $T - \tau$ misses per window. A TTL far below the change interval buys the same freshness as a TTL near it, for a flood of refetches. Set the TTL from the measured change interval, not from superstition.

</details>

### Q3 · Coding: implement and test the clock guard

**Question.** Implement `Memory` in [exercise.py](exercise.py) and add tests for a clock rollback and an invalid TTL.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): a monotonic clock guarded by `self.last`, a `put` that validates the TTL and stores the deadline, and a `get` that compares the read time against the deadline with `>=`. The tests in [test_lab.py](test_lab.py) check the boundary and the overwrite. Add tests of your own for the two guards:

```python
def test_rollback(self):
    m = Memory()
    m.put("a", "x", 10, 5)
    with self.assertRaises(ValueError):
        m.get("a", 9)

def test_bad_ttl(self):
    m = Memory()
    with self.assertRaises(ValueError):
        m.put("a", "x", 0, 0)
```

Trace the first: the put advances the clock to 10, so the read at 9 is a backwards step and `clock` raises before anything is looked up. Trace the second: a TTL of 0 fails `ttl <= 0` before the clock is touched or the row is stored. Both tests prove the guard runs before the operation, not after it — a guard that runs after the mutation has already let the damage happen.

**What this teaches.** Negative tests — tests that something must fail — are how you prove the guard works. A test that only checks correct values cannot catch an implementation that silently accepts a backwards clock or a zero TTL.

</details>

### Q4 · Intermediate: wall clock versus monotonic clock

**Question.** The memory must survive a process restart and serve facts written by another process. What breaks, and what would you change?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Two things break. First, the restart: `self.data` lives in memory and `self.last` resets to negative infinity, so every fact is lost and the clock guard forgets what it has seen. A restarted memory accepts any time, including times older than facts written before the crash — the resurrection failure from Section 5, now across a restart.

Second, the other process: a monotonic timestamp from another process is not comparable to this one's clock, so two writers can disagree about which write is newer, and the "later" write can lose to an "earlier" one. Run it yourself: two `Memory` objects, one writes at 10, the other writes at 9, and neither object rejects anything — the guard only sees its own clock.

**Reference design.** Persist each row as `(value, deadline)` with an absolute wall-clock deadline, and persist the clock's high-water mark alongside it, so a restart resumes the guard instead of resetting it. For cross-process writes, use one authoritative time source — a single time service, or the database's own clock — and stamp every operation from it. Keep the monotonic guard as a second line of defense inside each process. A deadline stored as an absolute timestamp survives restarts; a deadline stored as a duration since an in-memory start does not.

**What this teaches.** The TTL mechanism is relative to a clock, and the clock is a deployment decision. A teaching memory can take the clock as a parameter; a production memory must say which clock, who stamps it, and what happens when two clocks disagree.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that a TTL actually helps, rather than merely changing the numbers?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a changing-fact workload: a fact with a known change schedule (every 20 seconds, as in Section 6), reads once a second for 60 seconds, and a writer that re-puts on every change. Run four memories — no TTL, TTL 5, TTL 10, TTL 25 — against the same schedule and the same code path.

Report fresh reads, misses, and stale reads separately, because Section 6 showed that a miss count without a stale count proves nothing: no TTL scores 0 misses and 40 stale reads. Then kill the writer halfway through and repeat: the TTL memories should show stale reads bounded by their TTL, while the no-TTL memory keeps serving the last version indefinitely.

If the TTL does not bound the stale reads when the writer dies, the TTL is not doing the job you think it is doing, and you should say so in the report rather than assuming the textbook is right.

**Limits.** A frozen schedule establishes mechanism behavior, not production performance. It has no clock skew, no concurrent writers, no varying change rates, and no real cost for a refetch. A real agent memory has all four, and any of them can dominate the effect of the TTL. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A TTL is a promise about freshness, not a deletion: a fact is valid inside its half-open interval $[w, w + \tau)$ and returns `None` after it, and the boundary point belongs to the expired side. The clock is monotonic within one memory — any backwards step is rejected before anything changes — because a backwards read can resurrect an expired fact.

A TTL trades misses for freshness at an exact rate, $T - \tau$ misses per change window, and a TTL longer than the change interval only works when the writer refreshes reliably. Expiry hides a fact from reads but never removes its bytes: 1,000 dead rows stayed present after 1,000 writes, so a TTL needs a sweeper to become a retention promise.

And the TTL is the backstop, not the mechanism: invalidation and type-specific lifetimes do the fine work, and the TTL is what catches the writer, the events, and the sweeper when they all fail at once.

**Self-check.** Can you explain the half-open interval $[w, w + \tau)$ without naming the code? Can you compute the misses per window for $T = 20$ and $\tau = 8$ by hand, and say what changes if the writer stops? Can you write a new assertion, add it to the tests, and show it failing on an incorrect implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 81-memory-ttl --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into temporal validity, expiry, and stale reads. Lesson 82 turns from how long a memory stays true to which memories are worth retrieving at all — the point where expiry stops being enough.
