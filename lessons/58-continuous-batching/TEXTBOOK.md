# Continuous batching: never let a finished slot sit idle

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 55, especially KV memory accounting (Lesson 55)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have scheduled the same four requests two ways and measured, in ticks, what the second way saves. Second pass: Sections 5–9, then change one variable at a time in [solution.py](solution.py): the lengths, the capacity, the order.

The mathematics in Sections 8 and 9 is the reason the heap in Section 4 always picks the earliest-free slot. Read them in that order and the heap will feel earned rather than clever.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a free slot](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete example, step by step](#chapter-section-3)
- [4. Building the scheduler](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: when does continuous batching not help?](#chapter-section-6)
- [7. From code to a scheduler](#chapter-section-7)
- [8. The mathematics of waiting](#chapter-section-8)
- [9. The cost of waiting, at scale](#chapter-section-9)
- [10. Static, continuous, and prefill-aware](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a free slot

One of two requests has finished while the other is still decoding. When can a queued request join?

![Three-panel example: First decode tick — A needs 3 steps, B needs 1 — B finishes after this tick / Static batching — Only A runs next — C waits for A to finish / Continuous batching — A and C run next — C enters the vacated slot](../../docs/diagrams/textbook/58-mobile-example.svg)
**Figure 58.1.** C enters the vacated slot.

Imagine you run the same chat service as the last two chapters. Four requests arrive at once: one needs a single token — a yes-or-no answer — one needs five tokens, a short paragraph, and two more need one token each. Your server has two slots: it can run two requests at the same time, and every active request produces one token per tick.

The naive way is static batches: take the first two requests, run them together until both are done, then the next two. The first batch holds the one-token request and the five-token request. The one-token request finishes after one tick — and then it waits. Its slot sits empty for four more ticks while the five-token request finishes, because the next batch cannot start until the whole batch is done. Only at tick 5 do the last two requests start, finishing at tick 6.

Count the waste: the server had two slots for six ticks — 12 slot-ticks of capacity — and did 8 slot-ticks of work. A third of the capacity was idle, and the idle part was not spread evenly: one slot sat empty for four ticks while two requests waited outside.

The fix is to stop waiting for the batch: when the one-token request finishes at tick 1, its slot is free, and the next request should start at tick 1 — not at tick 5. That is continuous batching: admit a new request the moment any slot becomes free, retire a finished request the moment it completes.

> **Key idea.** A finished slot is a wasted slot until the next request takes it. Static batching waits for the slowest request in the batch; continuous batching waits for nothing. If you remember one sentence from this chapter, remember that one.

The rest of the chapter is the arithmetic that makes the schedule exact: how completion times are computed under each rule, when the second rule helps and when it does not, and what the model leaves out.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later number will feel arbitrary.

### batch

A batch is a set of requests running at the same time. In a static batch, the set is fixed when the batch starts and changes only when the whole batch finishes. In continuous batching, the set changes at every iteration, whenever a slot frees.

### slot (capacity)

A slot is one unit of parallel work, and the capacity is how many slots the server has: two slots mean two requests can decode at once. A request occupies a slot from the tick it starts until the tick it completes.

### tick

A tick is one decoding step: the unit of time in this chapter's model. Every active request produces exactly one token per tick. Ticks are not milliseconds — a teaching clock, and Section 9 explains what a real clock adds.

### completion time

A request's completion time is the tick at which its last token is produced. The list of completion times, one per request in arrival order, is the scheduler's output. Mean completion time is their average, and it is the number this chapter optimizes.

### makespan

The makespan is the tick at which the last request completes — the maximum of the completion times. It measures the total time the workload occupies the server, and it is what a throughput calculation divides by.

Notice what is missing from these definitions: no particular GPU, serving engine, or model. That is deliberate. The scheduling is an arithmetic idea, not a hardware idea. You can do all of it with pencil and paper, no GPU, no account. That is what this chapter does.

One more distinction: **completion time is not latency**. A request that arrives at tick 0 and completes at tick 6 waited 6 ticks, but one that arrives at tick 4 and completes at tick 6 waited only 2. This chapter's model sends every request at tick 0, so completion time and latency coincide — and that coincidence is an assumption, not a fact. Section 9 returns to what changes when requests arrive late.

<a name="chapter-section-3"></a>

## 3. One complete example, step by step

Let us schedule the four requests from Section 1 — lengths `[1, 5, 1, 1]`, capacity 2 — both ways, tick by tick. Here is the whole run.

Walk through the static schedule first: it is the baseline everything else is measured against.

The first batch takes requests 1 and 2, lengths 1 and 5. They start at tick 0 and run together: request 1 finishes at tick 1, request 2 at tick 5. The second batch takes requests 3 and 4, lengths 1 and 1. They start at tick 5 and both finish at tick 6. Completion times are `[1, 5, 6, 6]`: mean $(1 + 5 + 6 + 6) / 4 = 18 / 4 = 4.5$ ticks, makespan 6 ticks.

Now the continuous schedule. Think of two slots, each with a clock showing when it frees, both at 0. Request 1 takes the first free slot and finishes at $0 + 1 = 1$. Request 2 takes the other and finishes at $0 + 5 = 5$. Request 3 takes the earliest-free slot — freed at tick 1 — and finishes at $1 + 1 = 2$.

Request 4 takes the next earliest-free slot, freed at tick 2, and finishes at $2 + 1 = 3$. Completion times are `[1, 5, 2, 3]`: mean $(1 + 5 + 2 + 3) / 4 = 11 / 4 = 2.75$ ticks, makespan 5 ticks.

| Request | Length | Static completion | Continuous completion | Saved |
|---|---:|---:|---:|---:|
| 1 | 1 | 1 | 1 | 0 |
| 2 | 5 | 5 | 5 | 0 |
| 3 | 1 | 6 | 2 | 4 |
| 4 | 1 | 6 | 3 | 3 |
| Mean | — | 4.5 | 2.75 | 1.75 |

Three things in this table deserve attention.

First, **the long request is unaffected**. Request 2 finishes at tick 5 under both rules. Continuous batching does not speed up the longest request; it cannot, because the longest request occupies its slot from the start either way. What it speeds up is everything waiting behind it.

Second, **the gain concentrates in the short requests that arrive after a long one**. Request 3 saves 4 ticks, request 4 saves 3, requests 1 and 2 save nothing. The mean falls from 4.5 to 2.75 ticks — 1.75 ticks per request on average — but the average hides the shape. The distribution matters more than the mean, and Section 6 shows a workload where the mean does not move at all.

Third, **the makespan improves by only one tick, from 6 to 5**. The mean improves by much more than the makespan, because the mean counts every request's waiting and the makespan counts only the last one. A scheduler reporting only the makespan would call this a small win; one reporting the mean would call it a large one. Both numbers are correct, and Section 8 explains which to use for which decision.

![Static vs continuous batching: the empty slot gets filled](../../docs/diagrams/textbook/58-static-vs-continuous.svg)
**Figure 58.2.** Static batching leaves slot 1 empty from tick 1 to tick 5; continuous batching fills the gap with short requests at ticks 1 and 2. The long request in slot 2 is unaffected.

Scale the same idea up: make the long request 8 tokens instead of 5 — lengths `[1, 8, 1, 1]`, capacity 2. Static batching gives `[1, 8, 9, 9]`: mean $(1 + 8 + 9 + 9) / 4 = 27 / 4 = 6.75$ ticks. Continuous batching gives `[1, 8, 2, 3]`: mean $(1 + 8 + 2 + 3) / 4 = 14 / 4 = 3.5$ ticks.

The long request still finishes at tick 8 either way, but the mean nearly halves, from 6.75 to 3.5. The longer the long request, the more the short ones behind it suffer under static batching — and the more continuous batching is worth.

<a name="chapter-section-4"></a>

## 4. Building the scheduler

Here is the complete scheduler. Fifteen lines, and you should read every one of them, because there is nothing else hiding behind it — no hidden state, no approximation, no magic.

```python
def schedule(lengths, capacity, continuous):
    if type(capacity) is not int or capacity < 1 or any(type(n) is not int or n < 1 for n in lengths):
        raise ValueError("invalid workload")
    if not continuous:
        out = []; t = 0
        for i in range(0, len(lengths), capacity):
            group = lengths[i:i + capacity]
            out.extend(t + n for n in group)
            t += max(group)
        return out
    import heapq
    slots = [0] * capacity
    heapq.heapify(slots); out = []
    for n in lengths:
        end = heapq.heappop(slots) + n
        out.append(end); heapq.heappush(slots, end)
    return out
```

This is the reference implementation in [solution.py](solution.py), and the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`if type(capacity) is not int or capacity < 1 or any(type(n) is not int or n < 1 for n in lengths)` validates the workload: the capacity must be a positive integer, and every length a positive integer. The check uses `type(x) is not int` rather than `isinstance`, so a boolean — which Python counts as an integer — is rejected too.

A capacity of zero means no slot can ever run, and a length of zero means a request with no tokens, which has no completion time. Both are mistakes, and the function refuses them before doing any scheduling. An empty list of lengths is allowed: there is nothing to schedule, and the function returns `[]`.

`if not continuous:` takes the static branch. `out = []; t = 0` prepares the answer and the clock, where `t` is the tick at which the current batch starts. `for i in range(0, len(lengths), capacity)` walks the requests in groups of `capacity`. `group = lengths[i:i + capacity]` takes one group — the last may be smaller, if the request count is not a multiple of the capacity. `out.extend(t + n for n in group)` records each request's completion time as the batch start plus its own length: every request in the group starts at `t` and finishes at `t + n`. `t += max(group)` advances the clock by the longest request in the group, because the next batch cannot start until the slowest member of this one finishes. That one line is the whole static rule: the batch ends when its slowest member ends.

The continuous branch starts with `import heapq` and `slots = [0] * capacity`. The `slots` list holds one number per slot: the tick at which that slot becomes free. All slots start free at tick 0. `heapq.heapify(slots)` turns the list into a min-heap, so the smallest free time is always at the front. The heap is the whole scheduling policy: at every step, the scheduler takes the earliest-free slot — never a later-free one while an earlier is available, never leaving a free slot idle while a request waits.

`for n in lengths:` walks the requests in arrival order — first come, first served, with no reordering. `end = heapq.heappop(slots) + n` pops the earliest free time and adds the request's length: the request starts when the slot frees and finishes `n` ticks later. `out.append(end)` records that completion time. `heapq.heappush(slots, end)` puts the slot back with its new free time: busy until `end`, available after it.

The loop never looks ahead and never looks back. Each request is placed the moment it arrives, on the best slot available at that moment, and the placement is final.

### Trying it with the worked example

Run the example from Section 3 through the scheduler and check every number by hand first:

```python
assert schedule([1, 5, 1, 1], 2, False) == [1, 5, 6, 6]
assert schedule([1, 5, 1, 1], 2, True) == [1, 5, 2, 3]
assert schedule([2, 3], 1, True) == [2, 5]
```

Trace the continuous case by hand before you run it. The heap starts as `[0, 0]`. Request 1 pops 0, finishes at 1, heap `[0, 1]`. Request 2 pops 0, finishes at 5, heap `[1, 5]`. Request 3 pops 1, finishes at 2, heap `[2, 5]`. Request 4 pops 2, finishes at 3. The answers are `[1, 5, 2, 3]`, exactly the table in Section 3. Run the tests with `python scripts/check.py 58-continuous-batching --exercise`.

### What this code is not

This is not a measurement of a real server. Nothing here runs a model, touches a GPU, or measures wall-clock time. It is an exact computation of a simplified model — one token per tick, all requests arriving at tick 0, prefill free — and the simplification is the point: when the model and a measurement disagree, the disagreement is information, and Section 9 explains how to read it.

It is also not a complete scheduler. It has no arrival times, no priorities, no prefill cost, no token budget, and no fairness rule. A request that arrives late is treated as if it arrived at tick 0. A long request can never be preempted. Those are the subjects of Sections 5, 9, and 10.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A scheduler that only works when the workload is sensible is a calculator. The interesting part is what it refuses, and what it silently does not cover: two refusals in the code, and three gaps outside it.

**Invalid workload.** A capacity below 1, a length below 1, or a non-integer anywhere raises `ValueError("invalid workload")`. The check happens before any scheduling, so a bad workload can never produce a plausible-looking list of completion times. That ordering matters: a function returning an empty list for a capacity of zero would be lying politely, and a caller trusting it would believe no work was ever needed.

The test suite checks the refusal with `schedule([0], 2, True)`, and the empty workload with `schedule([], 2, True)` returning `[]` — the input that looks wrong and is actually legal, because scheduling nothing takes no time.

**A boolean where an integer belongs.** `type(x) is not int` rejects `True` and `False`, which Python would otherwise accept as 1 and 0. This looks pedantic until a configuration file stores a flag next to a capacity and the two get swapped. Strictness is the point. A permissive function that guesses what a malformed input meant produces schedules nobody authorized.

The three gaps matter more than the two refusals, because the code cannot warn you about them.

**Arrivals.** The function assumes every request arrives at tick 0. A request that arrives at tick 4 is scheduled as if it had been waiting since the start, and its completion time is understated by exactly the ticks it had not yet arrived. In a real system, arrivals are staggered, and the scheduler's real job is to decide what to do when a slot frees and the next request has not arrived yet: wait for it, or start something else. The model has no answer, because it has no arrival times.

**Prefill.** The function assumes prefill is free: a request starts decoding the tick it is admitted. In reality, a request must first process its prompt — the prefill phase — and that work competes for the same compute as decoding. A long prompt can delay every request behind it, including ones already decoding. The tick model counts decode steps only, and any latency claim that forgets prefill is a claim about a system that does not exist.

**Memory.** The function assumes any set of requests that fits in the slot count can run together. In reality, every active request holds KV cache — Lesson 55 priced it — and the server admits requests only while the cache fits. A scheduler that ignores memory will admit a batch the card cannot hold, and the failure will land mid-generation, the worst possible moment to discover it.

Slots are not the only constraint, and a schedule that respects only the slot count is a schedule for a machine with infinite memory.

> **Common mistake.** Treating ticks as milliseconds. A tick is one decode step in a teaching model, and the model says nothing about how long a step takes on real hardware — which depends on batch size, model, hardware, and prefill load. A schedule that saves 3 ticks has saved 3 decode steps. Whether that is 30 milliseconds or 3 seconds is a measurement, not a derivation, and reporting ticks as time is how a teaching result becomes a false performance claim.

<a name="chapter-section-6"></a>

## 6. The hard question: when does continuous batching not help?

So far continuous batching has looked like a free win. It is not, and the cases where it does not help teach you what it actually does. Run each through the code before reading the explanation.

**Equal lengths.** Lengths `[3, 3, 3, 3]`, capacity 2. Static: the first batch finishes at tick 3, the second at tick 6, giving `[3, 3, 6, 6]`. Continuous: the heap places the first two at tick 3, the next two at tick 6, giving `[3, 3, 6, 6]`. Identical. When every request takes the same time, no slot ever frees early, so there is nothing for the continuous rule to exploit.

**One slot.** Capacity 1. Every request waits for the one before it, under either rule: `schedule([2, 3], 1, True)` is `[2, 5]`, and the static answer is the same. With one slot there is no parallelism to manage, and no policy can create any. The capacity is the constraint, not the rule.

**Capacity above the workload.** Capacity 4, lengths `[1, 5, 1, 1]`. Every request starts at tick 0 under either rule, giving `[1, 5, 1, 1]` both ways. When all requests fit at once, there is no queue, and no queue means no scheduling decision. The interesting regime is in between: more requests than slots, but not so many that the slots are never idle.

**The long request arrives last.** Lengths `[1, 1, 1, 1, 10]`, capacity 2. Static gives `[1, 1, 2, 2, 12]`; continuous gives `[1, 1, 2, 2, 12]`. Identical again — the most instructive case, because it looks like one where continuous batching should win. It does not, because the long request arrives last: by the time it starts, at tick 2, there is nothing left behind it to benefit from the freed slots.

Continuous batching helps the requests waiting behind a long one. A long request with nothing behind it is just a long request, and no scheduler can shorten it.

![Static and continuous: an identical schedule](../../docs/diagrams/textbook/58-same-schedule.svg)
**Figure 58.3.** With one slot, or with capacity above the workload, static and continuous batching produce identical schedules — there is no idle slot for continuous batching to fill.

Now the counterexample that breaks the naive rule "continuous is always at least as good." It is, in this model — every request finishes no later under continuous batching than under static batching, and the makespan never grows. That claim was checked by brute force over 20,000 random workloads: zero violations.

But the claim is about this model, with all requests arriving at tick 0 and no prefill cost. Add staggered arrivals and the picture changes: a static batch can wait for a request not yet arrived, while a continuous scheduler starting immediately may fill the slot with a long request and delay the newcomer.

Add prefill and it changes again: admitting a request with a huge prompt can stall every request already decoding. **The dominance holds inside the model. The model is not the server.** Section 10 returns to what a real scheduler adds to keep the dominance true in practice.

> **Key idea.** Continuous batching helps exactly when a slot frees early and another request is waiting to take it. Equal lengths, one slot, excess capacity, and a long request at the end all remove one of those two conditions, and the gain disappears with it. If you remember one diagnostic from this chapter, remember that one: find the freed slot, and find the waiter. If either is missing, the scheduler does not matter.

<a name="chapter-section-7"></a>

## 7. From code to a scheduler

Up to now we have talked about scheduling as a function. Step back and describe it as a scheduler, because the scheduler makes the design's promises explicit — and explicit promises can be tested.

Represent the state as a set of slots, each with a free time, plus a queue of waiting requests. The scheduler has a small set of operations, and every line of the code maps to one of them:

| Operation | Effect | Invariant |
|---|---|---|
| Admit request | Place it on the earliest-free slot | A request never starts before its slot frees |
| Complete request | Free its slot at its completion tick | A freed slot is reusable immediately |
| Start batch | Take up to `capacity` waiting requests | A batch never holds more than `capacity` requests |
| Advance clock | Move to the next batch start | The clock never moves backwards |

Read the invariant column as a list of promises. Each one is a property you can write a test for. "A request never starts before its slot frees" is a test: schedule `[1, 5, 1, 1]` with capacity 2 and check that no completion time is earlier than its slot allowed. "A freed slot is reusable immediately" is a test: check that request 3 completes at tick 2, not tick 5 — the freed slot was reused at once, not at the next batch boundary. "A batch never holds more than `capacity` requests" is a test: count the requests overlapping in time and check the count never exceeds the capacity.

The function in Section 4 computes the completion times for a frozen workload: given the lengths and the capacity, when does each request finish. It does not model arrivals, priorities, or preemption — which is why it is a teaching scheduler, not a production one. Production wraps the same heap logic in a policy: arrival handling, a token budget, a fairness rule, a preemption rule. That policy is where the real engineering lives.

One more detail deserves a second look: the heap always picks the earliest-free slot, and requests are always taken in arrival order. Those two choices together are first-come-first-served on the earliest slot. A real scheduler may break either deliberately: it may hold a slot for a request not yet arrived, or let a short request jump ahead of a long one.

Each break is a policy decision with its own trade-off, and Section 10 covers the main ones. The teaching code makes the simplest choices so the mechanism stays visible; the production code makes the choices the traffic demands.

<a name="chapter-section-8"></a>

## 8. The mathematics of waiting

Everything so far has been about one example. Now step back and derive the waiting in general, because the general form lets you predict the gain for a workload you have never measured.

Start with the two rules, written as recurrences. Let the requests have lengths $L_1, \ldots, L_N$ in arrival order, and let the capacity be $C$. Under static batching, requests are grouped in batches of $C$, and the $k$-th batch starts when the previous batch's slowest member finishes. The start time of batch $b$ is the sum of the maxima of all earlier batches, and a request in batch $b$ completes at that start time plus its own length.

Under continuous batching, each request is placed on the earliest-free slot, so its completion time is the smallest slot free time plus its own length, and that becomes the slot's new free time.

Now the claim Section 6 previewed. For the same lengths and the same capacity, with all requests arriving at tick 0, **every request finishes no later under continuous batching than under static batching**:

$$c_i \le s_i \quad \text{for every request } i$$

Here $c_i$ is request $i$'s completion time under continuous batching, $s_i$ under static batching, and $i$ counts requests in arrival order. The proof is an induction on the arrival order. The first $C$ requests start at tick 0 under both rules, so the claim holds for them. Suppose it holds for the first $i - 1$ requests.

Request $i$ under static batching starts at the beginning of its batch, which is no earlier than the previous batch's finish — and every request in that batch finishes no later under continuous batching, by the induction hypothesis, so some slot is free by then. The continuous rule places request $i$ on the earliest-free slot, free no later than the static batch start, so request $i$ starts no later and therefore finishes no later. The induction closes, and the claim holds for all $N$ requests.

Two consequences follow at once. First, the makespan never grows: $\max_i c_i \le \max_i s_i$, because the maximum of the continuous times is one of the $c_i$, each bounded by its $s_i$. Second, the mean never grows: the average of the $c_i$ is bounded by the average of the $s_i$, term by term. The gain is real — a guarantee inside the model, not an average over workloads, but a bound that holds for every workload.

Now the bound on the gain, because a guarantee without a size is only half the story. The most a request can save is the time it would have waited for its static batch to start, at most the length of the longest request in the earlier batches. In the Section 3 example, request 3 started at tick 1 instead of tick 5, saving $5 - 1 = 4$ ticks of waiting.

In general, the saving for any single request is bounded by the longest length among the requests before it, and the mean saving by the same quantity averaged over the workload. A workload of equal lengths saves nothing, because no batch ever waits for a longer member. A workload with one very long request early saves the most, because every request behind it was waiting on that one length.

Now the utilization, because the mean and the makespan do not show how much of the server was actually working. Utilization is busy slot-ticks divided by available slot-ticks: the total work is the sum of the lengths, the available capacity is the capacity times the makespan. For the Section 3 example, the total work is $1 + 5 + 1 + 1 = 8$ token-ticks.

Static batching runs for 6 ticks on 2 slots, so its utilization is $8 / (2 \times 6) = 8 / 12 \approx 0.667$, or 66.7%. Continuous batching runs for 5 ticks on 2 slots, so its utilization is $8 / (2 \times 5) = 8 / 10 = 0.8$, or 80%.

The same 8 token-ticks of work, the same 2 slots — and the continuous schedule wastes 2 fewer slot-ticks of idle capacity. Throughput, measured as requests per tick, is $4 / 6 \approx 0.667$ under static batching and $4 / 5 = 0.8$ under continuous batching: the same ratio, because the request count is the same and only the makespan changed.

Now the assumptions. The derivation assumed all requests arrive at tick 0, that every active request produces one token per tick, that prefill is free, and that memory never binds. Real serving violates all four. So the per-request bound $c_i \le s_i$ is a guarantee about the model, and its job is to tell you what the mechanism can do — so that a measurement on the real server can tell you how much of it survives contact with arrivals, prefill, and KV memory.

<a name="chapter-section-9"></a>

## 9. The cost of waiting, at scale

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing: what changes when the workload grows, and what the scheduler must pay to keep up.

First, the ordering. The teaching scheduler takes requests in arrival order and never reorders them. That is first-come-first-served, fair in the simplest sense: nobody jumps the queue. But it is also blind: a one-token request arriving behind a hundred-token request waits for a slot while the long request runs, and its completion time is set by the long request's length, not its own.

A scheduler sorting by length — shortest job first — would finish the short request sooner and lower the mean further. The price is starvation: a long request can wait forever while short ones keep arriving, so a real scheduler adds aging, promoting requests that have waited too long. The choice is a policy, and the teaching code makes the simplest one to keep the mechanism visible.

Second, the prefill. In the tick model, admitting a request costs nothing. In a real engine, admitting a request means processing its prompt, and a long prompt is a large block of compute competing with the decoding of every active request. A scheduler that admits prompts without a budget can stall the whole server on one long prefill, and the inter-token latency of every decoding request spikes.

The standard answer is chunked prefill: split a long prompt into pieces, interleaving one piece per iteration with the decoding work, so no single admission blocks the others. The tick model has no prefill at all, which is why it cannot see this failure — and why a latency claim built on ticks alone is incomplete.

Third, the memory. Every active request holds KV cache, and Lesson 55 priced it: at 131,072 bytes per token, a request that has generated 1,000 tokens holds $1000 \times 131072 = 131072000$ bytes, or 125 MiB. A scheduler admitting requests until the slots are full, without checking the cache, will run out of memory mid-generation — and the recovery is preemption: pause a request, drop its cache or swap it out, and resume it later.

Preemption is the scheduler's admission failure made visible, expensive in exactly the way a tick model cannot show: the preempted request's work is lost or moved, and its completion time jumps by more than any tick count in this chapter.

![Aging: short jobs wait behind a long one](../../docs/diagrams/textbook/58-aging.svg)
**Figure 58.4.** A 100-token request holds slot 1 while 1-token requests queue; the first squeezes into the freed slot 2, and aging promotes the request that has waited longest to the front of the queue.

Notice the pattern across Sections 8 and 9. Both are the same argument: a small per-unit cost — a tick of waiting, a token of prefill, a page of KV cache — multiplied across a dimension — requests, iterations, memory — becomes a structural problem. The response is the same in both cases: do not just try harder.

Change the structure — admit on slot-freeing instead of batch boundaries, chunk the prefill instead of blocking on it, budget the memory instead of assuming it, age the queue instead of letting it starve. That is what scheduling engineering is.

<a name="chapter-section-10"></a>

## 10. Static, continuous, and prefill-aware

Three ways to schedule decoding work, and choosing between them is the first architectural decision in any serving design, so it is worth getting the trade-offs exactly right.

A **static** scheduler groups requests into fixed batches and waits for each batch to finish. It is simple and predictable, and its weakness is the one from Section 1: a finished slot sits idle until the slowest member of the batch completes. Static batching is the right answer when the requests in a batch have similar lengths — the offline case, where the workload is known in advance and the batches can be sorted to match.

A **continuous** scheduler admits a new request whenever a slot frees, at iteration boundaries. It removes the idle slot, and its weakness is the one from Section 6: it helps only when a slot frees early and another request is waiting. It is the standard answer in online serving, where requests arrive unpredictably and lengths vary widely — and this chapter's function is its smallest form.

A **prefill-aware** scheduler adds the cost the tick model ignores: it budgets prefill work alongside decoding, chunks long prompts, and caps the KV pages alongside the slot count. It is the most complex of the three, and its weakness is that complexity itself: more knobs, more ways to misconfigure, more failure modes. It is the right answer when prefill is the bottleneck — long prompts, high arrival rates — and overkill when it is not.

These three compose: a continuous scheduler can chunk its prefills, and a static scheduler can run on top of a prefill budget. The rule for choosing is simple:

> **Key idea.** Start with continuous batching. Add prefill chunking when long prompts stall decoding, and add a memory budget when admission failures appear. Never pay for prefill-awareness before you have measured prefill as the bottleneck.

The common failure is the reverse: building a prefill-aware scheduler with token budgets, chunk sizes, and priority queues for a workload of short prompts and similar lengths, where the continuous rule alone would have been enough. Each added mechanism is a new way to be wrong, and the simplest scheduler meeting the measured need is the right one.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real latency.

> **Misunderstanding 1 — "Continuous batching makes every request faster."** No. The longest request finishes at the same tick under both rules — tick 5 in Section 3, tick 8 in the longer example. Continuous batching speeds up the requests waiting behind a long one. It cannot shorten the long one itself: the long one occupies its slot from the start either way.

> **Misunderstanding 2 — "A shorter makespan means a better scheduler."** Not by itself. The makespan measures only the last request to finish. In Section 3 it improves by one tick, from 6 to 5, while the mean improves by 1.75 ticks per request. A scheduler reporting only the makespan understates its own win — and a workload where the makespan does not move at all can still have a much better mean.

> **Misunderstanding 3 — "Ticks are milliseconds."** No. A tick is one decode step in a teaching model, and the model says nothing about how long a step takes on real hardware. A schedule that saves 3 ticks has saved 3 decode steps. Whether that is 30 milliseconds or 3 seconds is a measurement, and reporting ticks as time is how a teaching result becomes a false performance claim.

> **Misunderstanding 4 — "The heap is the scheduler."** No. The heap is a data structure returning the earliest-free slot. The scheduler is the policy around it: arrival order, admission, prefill budgeting, fairness, preemption. The heap makes one choice — which slot — and the policy makes all the others. Confusing the two is how a team optimizes the heap while the real problem sits in admission.

> **Misunderstanding 5 — "More slots always help."** No. More slots help only when requests are waiting to fill them, and only while memory holds. Section 6 showed capacity 4 on four requests: every request starts at once, and the schedule is the same under either rule. Past that point, extra slots are idle capacity, and the binding constraint is the KV memory from Lesson 55, not the slot count.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of scheduling by hand before trusting a server to do it.

### Q1 · Beginner: schedule two ways

**Question.** Lengths `[2, 4, 1]`, capacity 2. Compute the completion times under static and continuous batching, and the mean of each.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Static first. The first batch takes requests 1 and 2, lengths 2 and 4. They start at tick 0; request 1 finishes at 2, request 2 at 4, and the batch ends at tick 4. The second batch takes request 3, length 1, starting at tick 4 and finishing at 5. Static completion times are `[2, 4, 5]`, mean $(2 + 4 + 5) / 3 = 11 / 3 \approx 3.67$ ticks.

Continuous next. The heap starts as `[0, 0]`. Request 1 pops 0 and finishes at 2; the heap is `[0, 2]`. Request 2 pops 0 and finishes at 4; the heap is `[2, 4]`. Request 3 pops 2 — the earliest-free slot — and finishes at $2 + 1 = 3$. Continuous completion times are `[2, 4, 3]`, mean $(2 + 4 + 3) / 3 = 9 / 3 = 3.0$ ticks.

**Answer.** Static `[2, 4, 5]`, mean about 3.67; continuous `[2, 4, 3]`, mean 3.0. Check it in code: `schedule([2, 4, 1], 2, False)` returns `[2, 4, 5]`, `schedule([2, 4, 1], 2, True)` returns `[2, 4, 3]`.

**What this teaches.** The third request is where the two rules differ: its slot freed at tick 2 under the continuous rule but not until tick 4 under the static one. If your hand trace disagrees with the code, the disagreement is in which slot the third request took — and taking the earliest-free slot is the whole rule.

</details>

### Q2 · Calculation: how much does the mean move?

**Question.** Lengths `[6, 1, 1, 1]`, capacity 2. Compute both schedules, both means, and the utilization of each.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Static: the first batch takes 6 and 1, finishing at 6 and 1, and the batch ends at tick 6. The second batch takes 1 and 1, starting at 6 and finishing at 7 and 7. Static completion times are `[6, 1, 7, 7]`, mean $(6 + 1 + 7 + 7) / 4 = 21 / 4 = 5.25$ ticks.

Continuous: request 1 finishes at 6, request 2 at 1, request 3 takes the slot freed at 1 and finishes at 2, request 4 takes the slot freed at 2 and finishes at 3. Continuous completion times are `[6, 1, 2, 3]`, mean $(6 + 1 + 2 + 3) / 4 = 12 / 4 = 3.0$ ticks.

The total work is $6 + 1 + 1 + 1 = 9$ token-ticks. Static batching runs for a makespan of 7 ticks on 2 slots, so its utilization is $9 / (2 \times 7) = 9 / 14 \approx 0.643$, or 64.3%. Continuous batching runs for a makespan of 6 ticks, so its utilization is $9 / (2 \times 6) = 9 / 12 = 0.75$, or 75%.

The mean falls by 2.25 ticks per request, and utilization rises by nearly 11 points — on the same work, the same slots, and the same long request finishing at tick 6 either way.

**Answer.** Static `[6, 1, 7, 7]`, mean 5.25, utilization about 64.3%; continuous `[6, 1, 2, 3]`, mean 3.0, utilization 75%.

**What this teaches.** The mean and the utilization move together, because both count the same idle slot-ticks — and the long request is the reason for all of them. A single long request early in the queue is the worst case for static batching and the best case for continuous batching. That asymmetry is the whole economic argument for the continuous rule.

</details>

### Q3 · Coding: implement and test the edges

**Question.** Add tests for the empty workload, the single-slot case, and the invalid workload.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing a scheduler is to pick workloads where the answer is forced: an empty workload must return an empty list, a single slot must serialize everything in order, and an invalid workload must raise before any scheduling happens. The single-slot case is the most valuable: with capacity 1 the two rules coincide, and the test pins the running sum — each request starts when the previous one finishes.

```python
import unittest
from solution import schedule

class TestEdges(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(schedule([], 2, True), [])
        self.assertEqual(schedule([], 2, False), [])

    def test_single_slot(self):
        self.assertEqual(schedule([2, 3], 1, True), [2, 5])
        self.assertEqual(schedule([2, 3], 1, False), [2, 5])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            schedule([0], 2, True)
        with self.assertRaises(ValueError):
            schedule([1, 2], 0, True)
```

Trace the single-slot test: request 1 takes the only slot at tick 0 and finishes at 2; request 2 starts at 2 and finishes at 5. Both rules agree, because with one slot there is no scheduling decision to make. The invalid tests check both refusals: a zero length and a zero capacity. The empty tests check the legal edge: scheduling nothing returns nothing, under either rule.

**What this teaches.** Edge tests pin the contract at its boundaries, and the boundaries are where schedulers break. Notice what is not tested: whether the completion times are any good. The tests check that the function computes the rule correctly, not that the rule is the right policy for a real server. That judgment lives in the measurement, not in the unit test.

</details>

### Q4 · Intermediate: when the gain vanishes

**Question.** You measure a workload where continuous batching saves nothing over static batching. Name three possible causes, and say how you would tell them apart from the trace.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Start from the Section 6 cases, and match each to a signature in the trace.

First, equal lengths. If every request in the trace has nearly the same length, no slot ever frees early, and the two schedules coincide. The signature is a length histogram with almost no variance: the longest and shortest differ by a tick or two.

Second, excess capacity. If the capacity is at least the number of concurrent requests, every request starts at once under either rule. The signature is a queue usually empty: the arrival rate is below the service rate, and slots sit idle for lack of work rather than lack of freeing.

Third, the long request arrives last: the longest requests sit at the end of the trace, with nothing behind them to benefit from the freed slots. The signature is an ordering effect: sort the same trace by length, longest first, and the gain appears; in arrival order, it does not. The lengths are the same in both orders — only the sequence changed, and the gain followed it.

**Answer.** Equal lengths, excess capacity, or a long request at the end. Distinguish them by the trace: the length histogram, the queue depth over time, and the same trace re-sorted by length. Each cause has a different signature, and each calls for a different fix — or for no fix at all, because a workload with zero gain is one where the scheduler was never the bottleneck.

**What this teaches.** A zero gain is a measurement, not a failure — and the most informative measurement in this chapter, because it names the condition that was missing. Find the freed slot, and find the waiter. If either is missing, the scheduler does not matter, and the optimization budget belongs somewhere else.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that continuous batching improves a real serving system?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze an arrival and length trace covering the cases in this chapter: mixed lengths, equal lengths, a long request early, a long request late, and a burst exceeding capacity. Replay the same trace through the system twice — static batching, then continuous — keeping the model, the hardware, the KV budget, and the arrival times identical. Report mean completion time, the p95 completion time, the makespan, slot utilization, and the number of preempted requests.

For stochastic serving, use paired runs and record the engine version and configuration, so the comparison measures the scheduler rather than the luck of a particular arrival order. Prefer the mean and the p95 over the makespan alone, because the makespan counts only the last request. Measure time to first token and inter-token latency separately from completion time: a schedule finishing requests sooner can still stall the tokens in between.

**Limits.** A tick model establishes mechanism behavior, not live-server latency. A scheduler dominating on frozen traces can still lose on real traffic with staggered arrivals, prefill contention, KV pressure, and priorities — none of which the tick model contains. Production requires online measurement against service-level objectives, with preemption and fairness in the loop. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A finished slot is a wasted slot until the next request takes it: static batching waits for the slowest request in the batch, and continuous batching waits for nothing. For lengths `[1, 5, 1, 1]` at capacity 2, static batching gives `[1, 5, 6, 6]` with mean 4.5 ticks, continuous batching `[1, 5, 2, 3]` with mean 2.75 ticks — the long request finishing at tick 5 either way.

The continuous rule is a min-heap of slot free times, always placing the next request on the earliest-free slot, and it never finishes any request later than the static rule: $c_i \le s_i$ for every request $i$, with all requests arriving at tick 0. Utilization is busy slot-ticks over available ones — 66.7% static against 80% continuous in the worked example — and the gain vanishes when lengths are equal, capacity is ample, or the long request arrives last.

The tick model assumes free prefill, simultaneous arrivals, and unbounded memory, so production adds chunked prefill, a KV budget, and a fairness rule on top of the same heap. And a tick is a decode step, not a millisecond: the saving is counted in steps, the time is measured.

**Self-check.** Can you schedule `[2, 4, 1]` at capacity 2 by hand, both ways, without looking at the table? Can you explain why the long request finishes at the same tick under both rules, and why the mean still falls? Can you name three workloads where the gain vanishes, and each one's signature in the trace?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 58-continuous-batching --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into prefill chunking, token budgets, and fairness. Lesson 59 turns scheduling into indexing — the point where the server stops waiting for requests and starts finding the work worth doing.
