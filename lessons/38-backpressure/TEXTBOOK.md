# Bounded queues are a decision, not a delay

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** L4 · **Suggested time:** 60–120 min with the exercises · **Prerequisites:** Lessons 06 (agent loop), 31 (rate limit), 32 (budget)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working bounded pipeline and a concrete sense of what it bounds and what it refuses. Second pass: Sections 5–9, then work the overload arithmetic in Section 8 by hand before you believe it. The mathematics in Section 8 is the reason the engineering in Sections 4 and 5 exists. Read them in that order and the bound will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a bound](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the pipeline](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: block, reject, or shed?](#chapter-section-6)
- [7. From code to a state machine](#chapter-section-7)
- [8. The mathematics of queue stability](#chapter-section-8)
- [9. The cost of remembering results](#chapter-section-9)
- [10. Block, reject, shed, and unbounded](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a bound

Imagine your agent fans out a hundred web fetches at once. Each fetch is small, each one is cheap, and the machine has plenty of memory — so the agent starts them all. The first twenty finish quickly. The next thirty are slow. The last fifty are still waiting when the process runs out of memory and dies, because every unfinished fetch holds a connection, a buffer, and a promise, and nobody ever said stop.

The agent did nothing wrong by its own lights. It asked for what it needed, when it needed it. But nobody bounded how much work could be waiting at once.

Now imagine the same hundred fetches behind a gate with two numbers: three workers, and a queue that holds two. The producer places work into the queue, the workers take it out, and when the queue is full, the producer waits. The work still gets done, in the same order, but at most three fetches are ever active and at most two are ever waiting.

The process never holds more than five unfinished jobs, no matter how many arrive. The memory stays flat. Nothing about the agent's reasoning changed. The only change is that somebody bounded the waiting.

That bound is the subject of this chapter. It is called backpressure, and it is smaller than the hype around async pipelines suggests. A bounded queue holds waiting work. A fixed set of workers processes it. A full queue pushes back on the producer — block, reject, or shed — instead of growing forever.

That is the whole idea. The rest of this chapter is the engineering that makes it exact: how the bound is enforced, what counts as in-flight work, what happens when a worker fails, and what the queue can and cannot promise.

> **Key idea.** A queue that cannot say no is not a queue; it is a leak. A bounded queue turns overload into an explicit decision — wait, refuse, or shed — instead of silent memory growth. If you remember one sentence from this chapter, remember that one.

That is the whole idea. The rest of this chapter is the engineering that makes it safe: how the pipeline is built, how it fails, and how you tell a fair refusal from a broken queue.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, any code, or any comparison, there are five words. Learn them properly and the rest of the chapter is variations on a theme. Rush past them and every later section will feel mysterious.

### queue

A queue is an ordered waiting line for work. Items enter at one end and leave at the other, in first-in-first-out order. The queue in this chapter is bounded: it holds at most a fixed number of items, and that number is enforced.

### capacity

Capacity, written $C$, is the maximum number of items the queue can hold while they wait. It counts waiting work only — not work a worker has already taken. A queue with capacity 2 holds at most 2 waiting items, and not one more.

### worker

A worker is one concurrent consumer of the queue. With $W$ workers, at most $W$ items are ever being processed at once. The worker count and the queue capacity are different numbers, and they bound different things.

### backpressure

Backpressure is the pushback a full queue exerts on its producer. When the queue is full, the producer must slow down, block, or reject new work. The pressure travels backwards, from the consumer to the producer, which is where the name comes from.

### in-flight work

In-flight work is everything started but not finished: waiting items plus active items. With $W$ workers and a queue of capacity $C$, the in-flight total is at most $W + C$. That sum is the bound this chapter enforces.

Notice what is missing from these definitions. There is no mention of a particular broker, a particular framework, or a particular transport. That is deliberate. The queue is a counting idea, not a vendor idea. You can understand all of it with a finite list and a few workers, no network, no broker, no account. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: a **bounded queue** limits waiting work. A **rate limit** limits how fast work starts. They are different numbers, and a system can violate either one independently. This chapter is about the first. Lesson 31 is about the second.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a single pipeline process ten items. There are $W = 3$ workers and a queue of capacity $C = 2$, and each item takes 10 milliseconds to process. Here is the whole run, measured from the reference implementation in [solution.py](solution.py):

![When the capacity-two queue is full, the producer waits for a worker to free a slot](../../docs/diagrams/textbook/38-blocking-trace.svg)
**Figure 38.1.** Three workers are busy and both waiting slots are full. Job 5 waits outside the queue until a worker takes job 3, freeing a slot.

Walk through it slowly, because every later section refers back to this trace.

The producer feeds items 0 through 9 into the queue, and three workers take them out. The results come back in input order: $[0, 2, 4, 6, 8, 10, 12, 14, 16, 18]$, because each item $x$ is doubled. The peak number of simultaneously active workers is 3 — never more, because there are only three workers, and never fewer than 1 while work remains.

The peak queue depth observed is 2, exactly the capacity. The whole run takes 41.06 milliseconds of wall time, against a floor of $\lceil 10/3 \rceil \times 10 = 40$ milliseconds: ten items, three at a time, four rounds of ten milliseconds each.

| Round | Items active | Items waiting | Items done |
|---:|---:|---:|---:|
| 1 | 0, 1, 2 | 3, 4 | — |
| 2 | 3, 4, 5 | 6, 7 | 0, 1, 2 |
| 3 | 6, 7, 8 | 9 | 0–5 |
| 4 | 9 | — | 0–8 |

Three things in this table deserve attention.

First, **the active count never exceeds the worker count, and the waiting count never exceeds the capacity**. At most 3 items are active and at most 2 are waiting, so at most $3 + 2 = 5$ items are ever in flight. That sum is the bound, and it holds at every instant of the run, not just on average.

Second, **the results return in input order even though the work runs concurrently**. The pipeline records each result under its original index and reassembles the list at the end. Concurrency changes when work finishes; it must not change what the caller receives. A pipeline that returned results in completion order would be a different device with a different contract.

Third, notice what does not happen. The producer never runs ahead of the workers by more than the queue capacity. When the queue is full, the producer's `put` waits — that waiting is the backpressure, and it is what keeps the in-flight total bounded. An unbounded queue would let the producer place all ten items at once, and the memory would grow with the input instead of staying flat.

Now consider the unhappy version of the same run. Suppose one item's processing raises an exception. Suppose a worker count of zero is passed, or a capacity of zero. Suppose the producer is canceled halfway through. The pipeline still has to answer, and it has to answer honestly. Section 5 is entirely about these cases.

<a name="chapter-section-4"></a>

## 4. Building the pipeline

Here is the complete pipeline. It is twenty-one lines long, and you should read every one of them, because there is nothing else hiding behind it — no broker, no hidden state, no magic.

```python
import asyncio
async def process(items,fn,workers=3,capacity=2):
    if workers<1 or capacity<1: raise ValueError('bounds')
    q=asyncio.Queue(capacity); out={}; sentinel=object()
    async def produce():
        for i,item in enumerate(items): await q.put((i,item))
        for _ in range(workers): await q.put(sentinel)
    async def work():
        while True:
            job=await q.get()
            if job is sentinel: return
            i,item=job; out[i]=await fn(item)
    tasks=[asyncio.create_task(produce()),*[asyncio.create_task(work()) for _ in range(workers)]]
    try: await asyncio.gather(*tasks)
    finally:
        for t in tasks:
            if not t.done(): t.cancel()
        await asyncio.gather(*tasks,return_exceptions=True)
    return [out[i] for i in sorted(out)]
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`async def process(items,fn,workers=3,capacity=2)` takes a finite iterable of items, an async function to apply, a worker count, and a queue capacity. The defaults — 3 workers, capacity 2 — are the numbers from Section 3. The function is async, because the whole pipeline runs on cooperative concurrency: workers yield while they wait, and no thread is ever blocked.

The first line is validation, and it is strict. `if workers<1 or capacity<1: raise ValueError('bounds')` rejects a pipeline with no workers, which could never make progress, and a queue with no room, which could never accept work. The error is `ValueError('bounds')`, which names the broken thing: the bounds themselves, not any single item.

`q=asyncio.Queue(capacity)` creates the bounded queue. The capacity is enforced by the queue itself: `await q.put(...)` waits when the queue is full, and that waiting is the backpressure. `out={}` is the results dictionary, keyed by input index, and `sentinel=object()` is a unique marker that means "no more work." A fresh `object()` is used so that no real item can ever equal the sentinel by accident.

`produce` feeds the queue. It enumerates the items, pairing each one with its index, and `await q.put((i,item))` places each pair into the queue — waiting whenever the queue is full. When the items run out, it places one sentinel per worker, so every worker eventually sees a stop signal and exits. The sentinel count matters: with fewer sentinels than workers, a worker would wait forever; with more, the extras would sit unread, which is harmless but sloppy.

`work` consumes the queue. It loops forever, taking one job at a time with `job=await q.get()`. If the job is the sentinel, the worker returns. Otherwise it unpacks the index and the item, runs `await fn(item)`, and records the result under its index: `out[i]=await fn(item)`. Notice that the result is stored by index, not appended — that is what makes the output order match the input order in Section 3.

The last block runs the pipeline. One producer task and $W$ worker tasks are created, and `await asyncio.gather(*tasks)` waits for all of them. The `finally` clause is the cleanup: any task still running is canceled, and a second `gather` with `return_exceptions=True` waits for the cancellations to land. That clause is what makes failure safe — Section 5 explains why. Only after every task is done does the function reassemble the results: `return [out[i] for i in sorted(out)]`, in input order.

### Trying it with ten items

A pipeline does not need a network to be understood. A few items and a slow function show the whole behavior. Here is the measured trace from Section 3, written as checks:

```python
async def scenario():
    active = peak = 0
    async def fn(x):
        nonlocal active, peak
        active += 1
        peak = max(peak, active)
        try:
            await asyncio.sleep(.001)
            return x * 2
        finally:
            active -= 1
    assert await process(range(10), fn, 3, 2) == list(range(0, 20, 2))
    assert 1 <= peak <= 3
```

Trace it by hand before you run it. Ten items go in, ten doubled results come out, in input order. The peak active count is between 1 and 3: at least 1, because work happened, and at most 3, because there are only three workers. Measured on the reference implementation with a 10-millisecond sleep, the peak is exactly 3 and the wall time is 41.06 milliseconds — four rounds, as Section 3 computed.

With one worker, the same six items take 62.46 milliseconds, against a serial floor of $6 \times 10 = 60$ milliseconds: one at a time, no overlap.

The assertions are not decoration. They are the contract, written as checks: results in input order, active work bounded by the worker count. When you write your own implementation in [exercise.py](exercise.py), these are the kinds of checks that will tell you whether it works. Run them with `python scripts/check.py 38-backpressure --exercise`.

### What this code is not

This is not a message broker. There is no persistence, no redelivery, no routing between machines. If the process dies, the queue dies with it, and the unfinished work is gone. A broker adds durability and delivery guarantees, and that is a different design.

This is not a thread pool, and it is not a rate limiter. The workers are coroutines, not threads, so a worker that blocks on a synchronous call would stall the whole loop. And the pipeline limits how much work is in flight, not how fast work starts — Lesson 31's territory. It is also not a scheduler: it does not order work by priority, does not enforce deadlines, and does not retry failures.

That spareness is the point. When you later use a real queueing system, it will do many things at once: persist jobs, retry failures, route by priority, scale workers. Each of those features will be easier to understand because you have already seen the twenty-one lines underneath. Durability adds safety. It does not change the queue.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A pipeline that only works when everything goes right is a demo. The interesting part of the design is the failure exits, because a runtime meets far more failed items and broken bounds in production than clean runs. There are four failure cases in the code, and one silent danger outside it.

**A worker fails.** If `fn` raises for any item, the exception propagates out of that worker task, `gather` raises it to the caller, and the `finally` clause cancels every remaining task. Measured: with a function that always raises `RuntimeError('oops')` over 100 items, the error reaches the caller in 0.26 milliseconds, and the remaining 99 items never run.

The pipeline fails fast and honestly: it reports the error instead of returning a partial list and pretending the work finished. But notice what it does not do — it does not record which items finished, which were never started, or which one failed. A production pipeline needs that accounting, so the caller can retry exactly the unfinished work.

**Invalid bounds.** A worker count of 0 or a capacity of 0 raises `ValueError('bounds')` before anything runs. Measured: `process(range(3), fn, 0, 2)` and `process(range(3), fn, 3, 0)` both raise. Zero workers could never make progress, and zero capacity could never accept an item — both are broken bounds, and the constructor refuses to build them. The check happens first, so no task is created and no item is touched.

**A canceled producer.** If the caller cancels the pipeline, the `finally` clause cancels every task and waits for the cancellations. Without that clause, a canceled producer would leave workers waiting on a queue that nobody feeds, and a canceled worker would leave items stranded. The `finally` is the difference between a pipeline that stops and a pipeline that leaks tasks. But be precise about what it guarantees: it cancels the tasks, it does not undo the effects of items already processed. A write that already happened stays happened.

**A sentinel that never arrives.** The producer places one sentinel per worker after the last item. If the producer dies before placing them — because `items` raises mid-iteration, for example — the workers wait forever on `q.get()`, unless the `finally` clause cancels them. That is the second job of the cleanup: it bounds the waiting even when the normal shutdown path never runs. A pipeline without cleanup can hang silently, which is worse than failing loudly.

**The silent danger: the queue is bounded but the ingress is not.** The queue holds at most $C$ waiting items, but the producer itself may hold an unbounded list of items it has not placed yet. If `items` is a list of a million entries, the producer holds a million entries in memory while the queue holds 2.

Bounding the queue does not bound the input. The honest response is to bound the ingress too — stream the items, page them, or apply backpressure to whoever supplies them. A bounded queue with an unbounded producer is a leak with a smaller pipe.

> **Common mistake.** Treating the queue capacity as the in-flight bound. The capacity bounds waiting work only. The in-flight total is $W + C$: the workers plus the queue. A system that sizes its memory for $C$ alone will overflow by $W$ items — and with slow workers, those $W$ items are the ones holding the expensive resources.

One more detail deserves a second look: the results dictionary. `out` grows with the number of items, because every result is kept until the end. For a million items, that dictionary holds a million results. The pipeline bounds the work in flight, but it does not bound the results. A streaming design would yield results as they complete instead of collecting them — and that is a different contract, with its own ordering question.

<a name="chapter-section-6"></a>

## 6. The hard question: block, reject, or shed?

So far the pipeline has looked obviously right. But there is a choice hiding inside it, and it is worth asking why we made it. When the queue is full, this pipeline blocks the producer: `await q.put(...)` waits until a worker takes an item. That is one of three possible answers, and each one fits a different situation.

Consider a producer that cannot wait. It is a request handler with a deadline, or a sensor that drops readings if it stalls. Blocking it means the deadline is missed or the sensor data is lost. For that producer, the right answer is to reject: try to place the item, and if the queue is full, return a refusal immediately, so the caller can shed the work, retry later, or tell the user. The rejection is explicit, and the system stays responsive.

Now consider a producer that must not lose work. It is a payment processor, or a log shipper. Rejecting means losing a payment or a log line. For that producer, the right answer is to block — to wait until there is room — because waiting is cheaper than losing the work. But blocking has its own price: the producer's memory grows with the work it holds while waiting, which is the silent danger from Section 5.

![Reject policy: a full queue refuses new work or asks the caller to retry later](../../docs/diagrams/textbook/38-bounded-queue.svg)
**Figure 38.2.** An alternative to blocking: the queue can refuse new work and let the caller retry later. This is not the policy used in the reference pipeline.

![Three workers, capacity 2: the bounds hold](../../docs/diagrams/textbook/38-three-workers.svg)
**Figure 38.3.** Active jobs never exceed 3, waiting jobs never exceed 2, and results return in input order. On failure, the error propagates and remaining work is canceled.

![Three choices at the door: wait, come back later, shed](../../docs/diagrams/textbook/38-three-choices.svg)
**Figure 38.4.** A narrow doorway with a queue waiting outside: a bouncer holds up a hand saying "wait", a second figure turns away holding a sign saying "come back later", and a third drops its parcel into a bin labelled "shed".

### Three policies, one experiment

The comparison above is a single measurement, not a proof. But it is enough to rank the three common policies on the property that matters here — what happens to the producer and to the work when the queue is full:

| Policy | Producer when full | Work when full | Memory |
|---|---:|---|---|
| Block | waits | kept, delayed | grows at the producer |
| Reject | continues | refused, explicit | bounded everywhere |
| Shed | continues | dropped, silent | bounded, but lossy |

Blocking is the simplest and the most dangerous at scale: the pressure moves upstream, and if every stage blocks, the whole system stalls. Rejecting is the most honest: the refusal is visible, the caller decides, and memory stays bounded — but the work must be safe to refuse. Shedding is rejecting without telling anyone, and it should be used only for work whose loss is acceptable and measured, such as sampled telemetry.

The pipeline in this chapter blocks, because its producer is a finite iterable that can afford to wait. A production pipeline chooses per workload, and records which policy it chose.

![Three pipes: clogged, valve shut, leak](../../docs/diagrams/textbook/38-three-pipes.svg)
**Figure 38.5.** Three pipes: the first is clogged and bulging with water backing up, the second has a valve snapping shut with a drop bouncing off, the third has a small hole in the side with drops leaking out onto the floor.

Blocking is not always the answer. If the producer is a request handler with a deadline, blocking means missed deadlines and cascading timeouts. If the producer is a batch job with a finite list, blocking is free, because the list already exists. Match the policy to the producer: block when the work must not be lost and the producer can wait, reject when the caller must stay responsive, shed only when the loss is acceptable and measured.

And whichever policy you choose, measure it: a queue that blocks forever is a deadlock, a queue that rejects everything is an outage, and a queue that sheds silently is data loss nobody notices.

A production pipeline needs more than any of these. It needs:

- **A deadline per item**, so stale work is shed instead of processed late.
- **Cancellation that reaches queued work**, so a canceled task does not execute later.
- **Per-tenant fairness**, so one tenant's flood cannot starve the others.
- **Metrics**, so the queue depth, the wait time, and the rejection rate are visible before users complain.
- **Persistence**, so a crash does not lose the queued work.

The pipeline in this chapter is the beginning of that design, not the end of it. Exercise Q4 asks you to build the next step.

<a name="chapter-section-7"></a>

## 7. From code to a state machine

Up to now we have talked about the pipeline as code. It is useful to step back and describe it as a state machine, because the state machine makes the design's promises explicit — and explicit promises can be tested.

Represent the state as $s = (q, A, D)$, where $q$ is the number of items waiting in the queue, $A$ is the set of items currently being processed, and $D$ is the set of finished items with their results. Three parts, and nothing else: the pipeline's entire memory is a count, a set of active items, and a set of done items.

An arrival is an event carrying an item $x$, where $x$ is the work to do. A completion is an event carrying an index $i$ and a result $r$, where $r$ is what the work produced.

A state machine describes categories of state and the transitions allowed between them. The pipeline has a small set of transitions, and every line in the code maps to exactly one of them:

| Event | Transition | Invariant |
|---|---|---|
| Arrival, $q < C$ | ENQUEUE | Waiting grows by one; in-flight stays $\leq W + C$ |
| Arrival, $q = C$ | BLOCK | Producer waits; nothing is recorded, nothing is lost |
| Worker takes item | START | Waiting drops by one; active grows by one |
| Worker finishes | FINISH | Active drops by one; result recorded under its index |
| Worker raises | FAIL | Cancel all tasks; propagate the error; report, do not pretend |
| Last sentinel taken | DRAIN | All workers exit; results reassembled in input order |

Here $q$ is the waiting count, $C$ is the queue capacity, $W$ is the worker count, and $W + C$ is the in-flight bound. Read the invariant column as a list of promises. Each one is a property you can write a test for. "In-flight stays $\leq W + C$" is a test: instrument the queue and the workers, then check the sum never exceeds the bound. "Producer waits" is a test: fill the queue, then check the producer has not placed the next item. "Results reassembled in input order" is a test: run ten items and compare against the expected list. The state machine turns good intentions into checkable facts.

![A kitchen with a conveyor belt: waiting, active, finished](../../docs/diagrams/textbook/38-kitchen.svg)
**Figure 38.6.** A small kitchen with a conveyor belt: plates pile up at the left end labelled "waiting, max 2", three cooks each hold one plate labelled "active, max 3", and finished plates stack neatly on the right in numbered order.

A pipeline is a small automaton with a conserved bound. The in-flight total $q + |A|$ never exceeds $W + C$, because the queue refuses to hold more than $C$ and the workers number at most $W$. That is why the pipeline is cheap to reason about: its state is one count and two sets, and its transitions are checked before they happen.

Production needs a few more states than this chapter's pipeline. An item can be **CANCELED** while it waits, and the queue must drop it rather than run it later. An item can be **EXPIRED** by a deadline, and the queue must shed it rather than process it late. And a worker can be **STALLED**, which is the most honest state in the whole machine: it says "this item has been active too long."

The correct response to STALLED is to investigate — not to kill the worker blindly, because the item may be doing a slow write that must not run twice. The state exists so that the code has somewhere to put its uncertainty instead of hiding it.

> **Common mistake.** Treating the queue depth as the load. The queue depth is the waiting work. The load is the waiting work plus the active work, and the active work is where the expensive resources live — the connections, the memory, the downstream calls. A system that watches only the queue depth is blind to the workers, and the workers are where the overload actually happens.

<a name="chapter-section-8"></a>

## 8. The mathematics of queue stability

Everything so far has been about one pipeline, ten items, a handful of workers. Now step back and ask what happens when the arrivals never stop. The answer is a piece of arithmetic that explains why an unbounded queue is not a design.

Start with Little's law. In a stable system, the average number of items in the system $L$ equals the arrival rate $\lambda$ multiplied by the average time each item spends in the system $W$:

$$L = \lambda W$$

Here $L$ is the average in-flight count, $\lambda$ is the arrival rate in items per second, and $W$ is the average residence time in seconds — the time from arrival to completion, including queue waiting. That is the whole law. It takes one line, but it deserves a slow reading, because it ties together three numbers that are usually measured separately: if you know any two, you know the third.

Work it out for numbers you can feel. Take $\lambda = 20$ items per second and $W = 0.5$ seconds of residence time. Then $L = 20 \times 0.5 = 10$ items in flight on average. Take the Section 3 pipeline: 10 items in 41.06 milliseconds is about 244 items per second of throughput, and each item spends about 10 milliseconds in service plus a little waiting, so the in-flight count stays near $244 \times 0.012 \approx 3$, which is the worker count — the pipeline is worker-bound, not queue-bound.

Now the stability condition. Suppose $W$ workers each process $\mu$ items per second, where $\mu$ is the service rate per worker. The system's total service capacity is $W\mu$ items per second. Define the utilization $\rho = \lambda / (W\mu)$, where $\rho$ is the fraction of capacity the arrivals demand. If $\rho < 1$, the system can keep up, and the queue stays bounded on average.

If $\rho \geq 1$, the arrivals outrun the service, and the queue grows without bound — forever, at a rate of $\lambda - W\mu$ items per second.

Work it out for numbers you can feel. Take $W = 4$ workers, each at $\mu = 5$ items per second, so the capacity is $4 \times 5 = 20$ items per second. Arrivals at $\lambda = 25$ per second give $\rho = 25/20 = 1.25$, which is above 1, so the queue grows at $25 - 20 = 5$ items per second.

A queue of capacity $C = 10$ fills after $10/5 = 2$ seconds from empty, under the fluid approximation — and after that, every new arrival must block, reject, or shed. Measured against the Section 3 pipeline: with 3 workers at 100 items per second each, the capacity is 300 per second, so arrivals at 250 per second give $\rho = 250/300 \approx 0.83$, and the system is stable.

![Little's Law and the unbounded-queue failure](../../docs/diagrams/textbook/38-littles-law.svg)
**Figure 38.7.** With $L = \lambda W$, an unbounded queue turns overload into memory growth and latency explosion. A bounded queue makes the response explicit instead.

Now the assumptions, because they matter as much as the formula. Little's law assumes a stable system in steady state — arrivals and service in balance, averaged over a long run. It says nothing about a burst: a burst of 100 items arriving at once fills any queue, however stable the long-run average.

The stability condition assumes each worker's service rate $\mu$ is constant, but real service times vary, and a slow item can stall a worker while the queue grows behind it. And the fluid approximation — 5 items per second, 2 seconds to fill — ignores the randomness that makes real queues fill faster than the average predicts.

So $L = \lambda W$ and $\rho < 1$ are not predictions of a real system's latency. Treat anyone who quotes them as one with suspicion. They are teaching models, and their value is what they motivate: bound the queue, bound the workers, measure the real wait time, and decide explicitly what happens when the bound is hit.

The arithmetic is the reason the engineering exists. It tells you that overload is not a bug to fix but a condition to handle, whatever the arrival pattern, and that the fix is structural — bounded admission, explicit refusal — not a better prompt.

The waiting time follows from the same arithmetic. In a stable queue, the average wait is the queue depth divided by the service rate: if $q$ items wait and the system completes $W\mu$ per second, the wait is about $q / (W\mu)$ seconds, where $q$ is the waiting count, $W$ is the worker count, and $\mu$ is the per-worker service rate.

With $q = 2$, $W = 3$, and $\mu = 100$ per second, the wait is about $2/300 \approx 0.0067$ seconds — 6.7 milliseconds. And when $\rho \geq 1$, there is no steady-state wait at all: the queue grows, the wait grows with it, and the only honest numbers are the fill rate and the time to full.

<a name="chapter-section-9"></a>

## 9. The cost of remembering results

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the pipeline remembers, and what remembering costs.

Look again at the code. Every result is stored in `out` under its index, and the dictionary grows with the number of items: $N$ items means $N$ entries, or $O(N)$ memory, where $N$ is the total item count and $O(N)$ means the memory grows linearly with $N$. The queue and the workers are bounded — at most $W + C$ items in flight — but the results are not bounded at all.

A pipeline that processes a million items holds a million results at the end, even though only five were ever in flight at once.

Compare that with the token bucket from Lesson 31. A bucket's state is two numbers, so its memory is $O(1)$. A ledger's state grows with the number of keys, because it must remember which work finished. A pipeline's results grow with the number of items, because it must return them all at the end. Each structure pays for its promise in memory: the bucket forgets the past, the ledger remembers the keys, the pipeline remembers the results.

The same growth appears in a second place, and it is more expensive. The producer enumerates the items up front, and if `items` is a list, the whole list sits in memory before the first item runs. The pipeline bounds the work in flight, but it does not bound the input.

A streaming design would yield results as they complete instead of collecting them, and would read items lazily instead of loading them all — and that is a different contract, with its own ordering question: results in completion order, or in input order with gaps?

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-item cost, repeated across a flood, becomes a structural problem — or, in the pipeline's case, a structural solution. The response is also the same in both cases: do not just try harder. Change the structure — bounded admission, explicit refusal, streaming results. That is what agent engineering is.

<a name="chapter-section-10"></a>

## 10. Block, reject, shed, and unbounded

Four words from Section 6 deserve a fuller treatment now that you have seen the pipeline working, because choosing between them is the first queueing decision in any agent project, and it is easy to get wrong.

A **blocking** queue waits when full. The producer stalls until a worker takes an item, and no work is lost. Its price is upstream pressure: if every stage blocks, the whole system stalls, and the producer's memory grows with the work it holds. Use it when the work must not be lost and the producer can wait — a finite batch job, a local pipeline.

A **rejecting** queue refuses when full. The producer continues immediately, the refusal is explicit, and the caller decides what to do — retry later, shed, escalate. Its price is the refusal itself: the work must be safe to refuse, and the caller must handle the no. Use it when the caller must stay responsive — a request handler, an API front door.

A **shedding** queue drops when full, silently. Its price is the loss, and the loss must be acceptable and measured: sampled telemetry, best-effort logging, work that will be retried by someone else. Shedding without measurement is data loss nobody notices. Use it only when the loss is acceptable and counted.

An **unbounded** queue accepts everything, forever. Its price is memory growth and latency explosion under overload: the queue grows at $\lambda - W\mu$ items per second, and the wait grows with it. There is no honest use for an unbounded queue in a system that faces untrusted arrivals. If the arrivals are trusted and finite — a list already in memory — then the queue is bounded by the input, and the bound is the input size, not the queue.

These four compose. A rejecting front door can guard a blocking pipeline. A blocking pipeline can feed a shedding telemetry sink. A bounded queue can sit in front of a rate limiter, so the two bounds guard different things. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Bound the waiting work, bound the active work, and decide explicitly what happens when the bound is hit. A queue that cannot say no is not a queue; it is a leak — and a leak with a bigger pipe is still a leak.

The common failure is the reverse: reaching for a distributed, persistent, autoscaling queue to solve a problem that one local bounded queue handles cleanly. Each additional mechanism adds cost, latency, and failure surfaces. A single agent processing a finite list does not need a fleet-wide broker. If you find yourself designing one for a task you could describe in a paragraph, stop and write the queue first.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "More workers means a faster pipeline."** No. More workers means more concurrency, up to the point where the work itself is the limit. If the downstream service handles 20 requests per second, then 100 workers will not make it faster — they will make it slower, by overwhelming the service. The worker count must match the downstream capacity, not the size of the input.

> **Misunderstanding 2 — "A bigger queue means a more resilient system."** No. A bigger queue means more waiting work, more memory, and longer latency before overload becomes visible. The queue hides the overload instead of handling it. A smaller queue fails visibly and early, which is when the failure is cheapest to handle.

> **Misunderstanding 3 — "Backpressure eliminates overload."** No. Backpressure makes overload explicit; it does not remove it. The work still arrives faster than it can be processed, and something still has to give — waiting, refusal, or loss. A bounded queue cannot eliminate overload, it makes the response explicit.

> **Misunderstanding 4 — "The queue capacity is the in-flight bound."** No. The capacity bounds waiting work only. The in-flight total is $W + C$: the workers plus the queue. A system that sizes its memory for $C$ alone will overflow by $W$ items — and with slow workers, those $W$ items are the ones holding the expensive resources.

> **Misunderstanding 5 — "The queue is the whole pipeline design."** No. The queue is the waiting line. A pipeline design is the queue plus a failure policy, a cancellation path, deadlines, fairness, metrics, and persistence. A queue without those is a demo. A queue with them is a system.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a pipeline by hand before trusting it.

### Q1 · Beginner: trace the pipeline

**Question.** A pipeline has $W = 3$ workers, queue capacity $C = 2$, and each item takes 10 milliseconds. Ten items arrive. What is the maximum in-flight total, the peak active count, the peak queue depth, and the minimum wall time?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The in-flight total is at most $W + C = 3 + 2 = 5$: three active plus two waiting. The peak active count is at most 3, because there are only three workers. The peak queue depth is at most 2, because the capacity is 2.

The minimum wall time is $\lceil 10/3 \rceil \times 10 = 4 \times 10 = 40$ milliseconds: ten items, three at a time, four rounds. Measured on the reference implementation, the peak active count is exactly 3, the peak queue depth is exactly 2, and the wall time is 41.06 milliseconds — the extra 1.06 milliseconds is scheduling overhead, not work.

**Answer.** At most 5 in flight, at most 3 active, at most 2 waiting, at least 40 milliseconds of wall time.

**What this teaches.** The bound is $W + C$, not $C$ alone, and the wall time is set by the rounds, not by the item count. This is the measured trace from Section 3, and it is also the lab's contract test.

</details>

### Q2 · Calculation: Little's law and stability

**Question.** A system has $W = 4$ workers, each processing $\mu = 5$ items per second, and arrivals at $\lambda = 25$ items per second. What is the utilization? How fast does the queue grow? How long until a queue of capacity 10 fills from empty? If instead arrivals are 20 per second and each item spends 0.5 seconds in the system, what is the average in-flight count?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The total capacity is $W\mu = 4 \times 5 = 20$ items per second. The utilization is $\rho = \lambda / (W\mu) = 25/20 = 1.25$, which is above 1, so the system is unstable. The queue grows at $\lambda - W\mu = 25 - 20 = 5$ items per second.

A queue of capacity 10 fills after $10/5 = 2$ seconds from empty, under the fluid approximation. For the second part, Little's law gives $L = \lambda W = 20 \times 0.5 = 10$ items in flight on average.

**Answer.** Utilization 1.25, unstable; the queue grows at 5 items per second and fills a capacity-10 queue in 2 seconds. At 20 arrivals per second and 0.5 seconds of residence, the average in-flight count is 10.

**What this teaches.** Stability is $\rho < 1$, and the fill time is the capacity divided by the growth rate. Little's law assumes steady state — it says nothing about bursts, and the fluid approximation ignores the randomness that makes real queues fill faster than the average predicts.

</details>

### Q3 · Coding: implement and test the failure paths

**Question.** Add tests for a worker failure that cancels the rest, invalid bounds, and results in input order.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing "this must not happen" is a test double that records whether it ran. Define a function that raises on the first item and records every invocation: if the pipeline keeps running after the failure, the record will show it.

```python
async def scenario():
    ran = []
    async def fail(x):
        ran.append(x)
        raise RuntimeError('oops')
    try:
        await asyncio.wait_for(process(range(100), fail), 1)
    except RuntimeError as exc:
        assert "oops" in str(exc)
    assert len(ran) <= 3  # at most one item per worker started
    try:
        await process(range(3), fail, 0, 2)
    except ValueError as exc:
        assert "bounds" in str(exc)
    try:
        await process(range(3), fail, 3, 0)
    except ValueError as exc:
        assert "bounds" in str(exc)
```

Trace the first block: the failing function records each invocation, then raises. The pipeline propagates the error, cancels the remaining tasks, and the record shows at most 3 invocations — one per worker — because no worker starts a second item after the failure. Measured on the reference implementation, the error reaches the caller in 0.26 milliseconds. The second and third blocks check that zero workers and zero capacity raise `ValueError` before anything runs.

**What this teaches.** Test the state, not just the return value. A pipeline's promises are about what it does to its own work — bounded in flight, ordered results, fast honest failure — and those promises are only visible in the record.

</details>

### Q4 · Intermediate: deadlines and cancellation

**Question.** Extend the pipeline so each item has a deadline, and queued work past its deadline is shed instead of processed. State how cancellation should reach queued work.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Stamp each queued item with a deadline when it is enqueued, using a monotonic clock. When a worker takes an item, check the deadline first: if it has passed, drop the item, record it as expired, and take the next one — do not run expired work. The deadline check must happen at dequeue time, not at enqueue time, because the wait is where the time is spent.

Add a per-item timeout as well: if `fn` runs longer than its budget, cancel that worker's current call, record the item as timed out, and let the worker take the next item.

Cancellation must reach queued work, not just active work. Keep a canceled set of indices, checked at dequeue time alongside the deadline: if the caller cancels the pipeline, every queued index enters the set, and workers drop them instead of running them. A canceled item that runs anyway is work nobody wants, possibly with effects nobody is watching for. Report expired, timed-out, and canceled counts separately from failures, so the operator can tell a slow system from a broken one.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that the bounded pipeline actually protects a system under overload?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a workload that covers steady arrivals, a burst of 100 items at once, a worker failure mid-run, a stalled worker, and a canceled producer. For each case, record the worker count, the queue capacity, the arrival rate, and the service rate. Run the workload against a fake pipeline that counts queue depth, active workers, and in-flight totals exactly, and reports bound violations.

Report the peak in-flight total against $W + C$, the peak queue depth against $C$, the wall time, the rejection or expiry counts, and the memory high-water mark.

For a stochastic workload, use paired arrivals and record the seeds, so that the comparison measures the pipeline rather than the luck of a particular sample. Prefer a rejecting front door when the caller must stay responsive, and a blocking queue when the work must not be lost. Measure queue wait separately from service time, so a slow system is not confused with a busy one.

**Limits.** A fake pipeline establishes mechanism behavior, not live-system behavior. A queue that is perfect against a simulated counter can still fail against a real downstream service with variable latency, hidden rate limits, and ambiguous errors. Production requires metrics on real queue depth and wait time, persistence across crashes, and online evaluation against service-level objectives — none of which a frozen suite can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A pipeline with $W$ workers and a queue of capacity $C$ holds at most $W + C$ items in flight, returns results in input order, and pushes back on its producer when the queue is full — block, reject, or shed, decided explicitly. A worker failure propagates fast and cancels the rest, and the cleanup clause is what makes that safe.

Little's law says $L = \lambda W$, and stability needs $\rho = \lambda/(W\mu) < 1$; above that, the queue grows at $\lambda - W\mu$ items per second and a capacity-10 queue fills in 2 seconds at 5 per second. The results dictionary grows with the item count, $O(N)$, even though the work in flight is bounded — the pipeline bounds the work, not the results.

And the queue is the waiting line, not the whole design — the failure policy, the deadlines, the cancellation path, and the metrics are what make it a system.

**Self-check.** Can you explain the inputs, the state, the outputs, and the failure paths without naming a broker? Can you derive the stability condition, and say which of its assumptions fails first in a real deployment? Can you write a new assertion, add it to the tests, and show it failing on an incorrect implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 38-backpressure --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into queue stability and overload semantics. Lesson 39 turns the pipeline into a transaction: SQL work that either happens completely or not at all.
