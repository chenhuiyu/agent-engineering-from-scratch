# Overlap the waiting, bound the work

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Foundation · **Suggested time:** 90–120 minutes with the exercises · **Prerequisites:** Lessons 01–02, especially message contracts (Lesson 01) and HTTP requests (Lesson 02)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working bounded client and a concrete sense of what it guarantees. Second pass: Sections 5–9, then implement the fixed-worker extension from the exercises and change one variable at a time. The mathematics in Sections 8 and 9 is the reason the engineering in Sections 5 and 6 exists. Read them in that order and the formulas will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. Ten APIs, two seconds, one waiting customer](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the bounded client](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: how many is too many?](#chapter-section-6)
- [7. From code to a state machine](#chapter-section-7)
- [8. The mathematics of waiting](#chapter-section-8)
- [9. The cost of waiting](#chapter-section-9)
- [10. Semaphore, queue, or serial](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. Ten APIs, two seconds, one waiting customer

Three API calls share two concurrency slots. Does call C's timeout begin while A and B are still using both slots?

![Three-panel example: Both slots in use — A and B run — C waits; its timer hasn't started. / A returns — A frees a slot; C starts — C's timer starts once it has the slot. / A request times out — B exceeds its own timeout — The lab cancels unfinished requests.](../../docs/diagrams/textbook/03-mobile-example.svg)
**Figure 3.1.** The lab cancels unfinished requests.

Imagine your retrieval agent must call ten independent APIs: an order service, a shipping service, a returns policy, and seven more. Each call waits about 200 milliseconds for the other service to answer. The CPU work in your program is tiny. Almost all of the time is waiting.

Run the calls one after another and the customer waits two seconds: ten calls times 200 milliseconds each. The network is idle most of that time — each call uses it for a moment, then waits — but your program waits for each answer before starting the next request. That is the serial schedule, and it is the default shape of code written as a straight list of steps.

Now overlap the waiting. Start the second call while the first is still waiting, and the third while the second waits. The calls share the same two hundred milliseconds instead of each taking their own. Ten calls at once finish in about 200 milliseconds, and the customer waits a tenth as long. That is the promise of concurrency, and it is real.

But there is a catch, and it is the whole chapter. Ten calls at once is fine. A thousand calls at once is not. Every call in flight holds a connection, a buffer, a task object, and a share of the remote service's capacity. Unbounded overlap turns a fast client into a denial-of-service attack on its own dependencies — and on itself. **Concurrency overlaps waiting; a bound decides how much overlap is allowed.** That one sentence is the whole chapter, stated in advance.

![Ten calls serial vs overlapped](../../docs/diagrams/textbook/03-serial-vs-parallel.svg)

**Figure 3.2.** Ten calls run one after another take 2 seconds; overlapped in one shared wait they take 200 ms — the same work, a tenth of the waiting.

The rest of this chapter is the engineering that makes it hold: how an event loop overlaps waiting without threads, how a semaphore bounds active work, how timeouts and cancellation clean up, and what it costs when the bound is in the wrong place. The client you build here is sixteen lines long. It is also the first piece of resilience engineering in the course, and every later chapter — retries, backpressure, budgets — reuses the distinctions it draws.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the lab will feel like a list of arbitrary rules.

### coroutine

A coroutine is a function that can pause in the middle and resume later. An `async def` function does not run when you call it; calling it creates a coroutine object. The body runs only when the object is awaited or scheduled.

### event loop

The event loop is the scheduler that runs coroutines. It advances each one until it pauses, then switches to another that is ready. One thread, many coroutines, and the switching happens only at pause points the code chose.

### await

An `await` is a pause point. It suspends the current coroutine until the awaited operation completes, letting the event loop run other work in the meantime. An already-completed awaitable may return immediately without yielding.

### task

A task is a coroutine scheduled on the event loop. Creating a task with `asyncio.create_task` starts it running in the background; `asyncio.gather` waits for several tasks and collects their results in input order.

### semaphore

A semaphore owns a finite number of permits. A coroutine acquires a permit before starting work and releases it when done. At most `limit` coroutines hold permits at once, so at most `limit` operations are active at once.

Notice what is missing from these definitions. There is no mention of threads, processes, or parallel CPU work. That is deliberate. Async concurrency is about overlapping waiting, not about doing two computations at the same instant. A single-threaded event loop can overlap I/O without providing any CPU parallelism at all. That distinction is the first thing to get right, and Section 11 returns to it.

One more distinction, because it prevents a common confusion later: **concurrency** means multiple tasks make progress during overlapping periods, while **parallelism** means computation happens simultaneously. A slow network call need not block another call — that is concurrency, and this chapter's subject. A long CPU-bound loop occupies the thread until it yields or finishes — that is the absence of both, and no amount of `async` fixes it. For CPU work, use threads or processes, not coroutines.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch four independent requests go through the bounded client. Each request waits 100 milliseconds, the concurrency limit is 2, and the results must come back in input order. Here is the whole run:

| Wave | Active calls | What happens | Elapsed |
|---|---|---|---|
| 1 | A, B | Two calls start together; C and D wait for a permit | 0–100 ms |
| 2 | C, D | A and B finish, release their permits; C and D start | 100–200 ms |
| Done | — | Results collected in input order: `[0, 2, 4, 6]` | 201.0 ms |

Walk through it slowly, because every later section refers back to this trace. The numbers are measured, by running [solution.py](solution.py) with a fake fetch that sleeps 0.1 seconds per call.

The first wave starts two calls and no more. The semaphore holds exactly two permits, and the third and fourth tasks wait — they exist, they are scheduled, but they cannot start work until a permit is free. That waiting is the bound doing its job.

The second wave starts the moment the first finishes. A permit is released when its holder exits the `async with` block, and a waiting task acquires it immediately. The handover costs almost nothing: the measured total is 201.0 ms against an ideal 200 ms, so the scheduling overhead is about 1 ms across the whole run.

The results come back in input order, not completion order. `gather` preserves the order of the tasks it was given, even though all four calls take the same time here. If the durations differed, the order would still be `[0, 2, 4, 6]`, because the order is a property of the collection, not of the finishing times.

Now the same four requests under different limits, all measured the same way:

| Limit | Measured time | Ideal time | What changed |
|---:|---:|---:|---|
| 1 (serial) | 401.7 ms | 400 ms | No overlap; four sequential waits |
| 2 | 201.0 ms | 200 ms | Two waves of two |
| 4 | 100.6 ms | 100 ms | One wave; the limit never binds |

Three things in this table deserve attention.

First, **the measured times track the ideal times to within about 1 ms**. The ideal is two waves of 100 ms for limit 2, one wave for limit 4, four sequential waits for limit 1. The overhead of the event loop, the semaphore, and the task machinery is small next to the waiting itself — which is exactly the regime where async helps. If the waits were microseconds instead of milliseconds, the overhead would dominate, and the table would look very different.

Second, **raising the limit past the number of requests buys nothing**. At limit 4 with four requests, every call starts at once and the run takes one wave. A limit of 40 would give the same 100.6 ms. The bound only matters when there is more work than permits.

Third, notice what does not happen. No call is skipped, no result is reordered, and no task is left running after the run ends. The `finally` block in the implementation guarantees the last of those; Section 4 shows how, and Section 5 shows what breaks when it is missing.

The six-request version of the same experiment confirms the pattern at a larger scale. Six requests of 200 ms each, measured: limit 1 takes 1203.0 ms against an ideal 1200 ms; limit 2 takes 601.5 ms against an ideal 600 ms; limit 6 takes 200.5 ms against an ideal 200 ms. The gap between measured and ideal stays near 1–3 ms in every row. The formula behind the ideal column is Section 8's subject.

<a name="chapter-section-4"></a>

## 4. Building the bounded client

Here is the complete client. It is sixteen lines long, and you should read every one of them, because there is nothing else hiding behind it — no thread pool, no hidden queue, no magic.

```python
import asyncio

async def fetch_all(items, fetch, limit=3, timeout=1):
    if limit < 1 or timeout <= 0:
        raise ValueError("invalid limits")
    sem = asyncio.Semaphore(limit)
    async def one(item):
        async with sem:
            return await asyncio.wait_for(fetch(item), timeout)
    tasks = [asyncio.create_task(one(item)) for item in items]
    try:
        return await asyncio.gather(*tasks)
    finally:
        for task in tasks:
            if not task.done(): task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`if limit < 1 or timeout <= 0: raise ValueError("invalid limits")` validates the configuration before any work starts. A limit of zero would deadlock — no permit could ever be acquired — and a non-positive timeout would expire immediately. Rejecting bad limits up front turns a mysterious hang into a loud, immediate error. Measured: `limit=0`, `limit=-1`, and `timeout=0` each raise `ValueError: invalid limits` before any fetch runs.

`sem = asyncio.Semaphore(limit)` creates the bound. The semaphore owns `limit` permits. Nothing else in the function knows about the limit; the semaphore is the only place the number lives, which means there is exactly one place to change it.

`async def one(item)` wraps a single unit of work. `async with sem` acquires a permit on entry and releases it on exit — including exceptional exit, so a failing call does not leak a permit and permanently reduce the concurrency. Inside, `await asyncio.wait_for(fetch(item), timeout)` runs the fetch with a per-operation timeout. Read that line carefully: the timeout starts **after** the permit is obtained. Time spent waiting for a permit is not counted. That is a deliberate design choice with a real consequence, and Section 5 works through it.

`tasks = [asyncio.create_task(one(item)) for item in items]` schedules every item at once. This is the eager part of the design, and it is worth pausing on. All tasks are created before any of them runs, so for 1,000 items there are 1,000 task objects waiting — measured: exactly 1,000 tasks exist before the first completes. The semaphore bounds how many are **active**, not how many **exist**. Section 6 measures what those waiting tasks cost, and why a bounded queue is the fix when it matters.

`return await asyncio.gather(*tasks)` waits for all tasks and returns their results in input order. If any task raises, `gather` propagates the exception — but it does not guarantee the other tasks are cancelled. That gap is what the `finally` block closes.

`finally: for task in tasks: if not task.done(): task.cancel()` cancels every unfinished task on any exit — normal or exceptional. Then `await asyncio.gather(*tasks, return_exceptions=True)` waits for the cancellations to finish, swallowing their exceptions, so the function never returns while a task is still running. Without this block, a timeout in one task would leave the others running in the background, holding connections and doing work nobody is waiting for.

The lab test for this is simple: after a timeout, no task survives. Measured: with three calls that sleep 0.5 seconds and a timeout of 0.05 seconds, `fetch_all` raises `TimeoutError` after 50.5 ms — not after 500 ms — because the outstanding tasks are cancelled rather than awaited.

### Trying it with the lab tests

The lab tests in [test_lab.py](test_lab.py) state the contract as checks, including the concurrency bound itself:

```python
async def check():
    active, peak = 0, 0
    async def fetch(x):
        nonlocal active, peak
        active += 1; peak = max(peak, active)
        await asyncio.sleep(0.001)
        active -= 1
        return x * 2
    assert await m.fetch_all(range(8), fetch, 2) == list(range(0, 16, 2))
    assert peak == 2
    with self.assertRaises(TimeoutError): await m.fetch_all([1], lambda x: asyncio.sleep(0.1), timeout=0.001)
```

Three assertions, three guarantees. The results are correct and in order. The peak active concurrency is exactly 2 — never 1, never 3 — which proves the semaphore binds tightly rather than approximately. And a call that sleeps 0.1 seconds with a 0.001-second timeout raises `TimeoutError`. Run them with `python scripts/check.py 03-async-resilience --exercise` for your implementation and `python scripts/check.py 03-async-resilience` for the reference. Both must pass.

### What this code is not

This is not parallelism. Nothing here runs on two CPUs at once. This is not a thread pool, and there is no operating-system thread per task. And this is not a production HTTP client — there is no connection pooling, no retry policy, no circuit breaker, no shared deadline.

That spareness is the point. When you later use a real async client, it will do many things at once: manage connections, retry failures, enforce deadlines. Each of those features will be easier to understand because you have already seen the sixteen lines underneath. Libraries add convenience. They do not change the semaphore.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A client that only works when every call succeeds is a demo. The interesting part of the design is the failure exits, because a runtime meets far more timeouts, cancellations, and ambiguous effects in production than clean runs. There are four failure families, and one silent danger that no error message will catch.

**Invalid limits.** A limit of zero, a negative limit, a non-positive timeout. All are rejected up front with `ValueError("invalid limits")`, before any task is created. The alternative — discovering the problem mid-run, when a task waits forever for a permit that can never exist — is a hang with no error at all. Configuration errors should fail at configuration time.

**Timeout.** A call that takes longer than the timeout raises `TimeoutError`, and the `finally` block cancels the rest. Measured: three calls sleeping 0.5 seconds with a 0.05-second timeout raise after 50.5 ms, and nothing is left running. But read the timeout's scope carefully. The per-operation timeout starts after the permit is obtained, so it excludes semaphore queueing time.

A call that waits 10 seconds for a permit and then runs for 1 second can still take 11 seconds end to end, even though the "timeout" is 1 second. **A per-call timeout is not a deadline.** Section 9 gives the deadline arithmetic that fixes this.

**Cancellation.** Cancelling a Python task controls local execution, not a remote transaction. `task.cancel()` asks the coroutine to stop at its next `await`; a coroutine that ignores cancellation, or that takes a long time to clean up, can delay the `wait_for` well past its configured timeout while awaiting cleanup. Cancellation is cooperative, and the `finally` block's second `gather` waits for that cooperation to finish.

If a fetch swallows `CancelledError` and keeps working, the client cannot force it to stop — it can only stop waiting for it. That is a property of the coroutine, not a bug in the client.

**A task that raises.** If one task raises, `gather` propagates the exception, and the `finally` block cancels the others. But notice the order: the exception propagates first, and the cancellation happens as part of unwinding. A task that already finished before the failure keeps its result, and a task that was mid-flight gets cancelled. The caller sees one exception — the first failure — not a summary of everything that happened. That is a deliberate simplification: the lab isolates the control flow, and error aggregation is a separate concern.

**The silent danger: a timeout after a write.** Suppose a refund commits on the remote service, but the response is lost. The client times out. Did the refund happen? The timeout alone cannot say. Retrying immediately can charge the customer twice. Not retrying can leave the refund undone. The correct response is neither: reuse a stable idempotency key bound to the logical operation, or query the authoritative status, and only then decide.

If neither is supported, report the effect as unknown and reconcile — never guess. **A `TimeoutError` is not proof that a write did not happen.** Semaphores and local cancellation cannot guarantee exactly-once external effects. Lesson 06's unknown-effect state is this danger given a name.

![Refund reply lost in a storm cloud](../../docs/diagrams/textbook/03-lost-reply.svg)

**Figure 3.3.** The refund was paid on the server, but the reply was lost on the way back — the client cannot tell from the timeout alone whether the write happened.

> **Common mistake.** Treating `gather` as a cleanup mechanism. `gather` collects results and propagates the first exception. It does not cancel the surviving tasks when one fails, and it does not wait for them. The `finally` block in `fetch_all` exists precisely because `gather` does not do that job. If you remove the `finally` block, a single timeout leaves every other task running in the background, and the program's exit becomes the only thing that stops them.

One more detail deserves a second look: the semaphore release on exceptional exit. `async with sem` releases the permit in its `__aexit__`, which runs whether the body returned normally or raised. If the permit leaked on failure, each failure would permanently reduce the concurrency by one, and after `limit` failures the client would deadlock with tasks waiting for permits that will never come back. The `async with` is not syntactic sugar here. It is the guarantee that the bound survives failures.

<a name="chapter-section-6"></a>

## 6. The hard question: how many is too many?

So far the bound has been a number you choose: 2, 3, 6. But how do you know when the number is wrong? The semaphore answers one question — how many operations are active — and is silent about another: how many operations are waiting. That silence is the hardest problem in this chapter.

Consider the eager creation in Section 4. For 1,000 items, 1,000 task objects are created before the first completes. Measured, that is exactly what happens: the list comprehension builds all 1,000 tasks, and only the semaphore decides how many run. At 1,000 items the cost is negligible. At a million items, it is not: a million task objects, a million wrappers, a million pending queue entries — all waiting for a permit, all consuming memory, before any of them does useful work.

Measured with 20,000 tasks waiting on a semaphore, the traced memory peaks at 17.0 MB — about 850 bytes per waiting task, plus the machinery around them. That is the cost of admission without a queue: the semaphore limits active work, but the waiting work is unbounded, and its memory grows with the input.

![Semaphore doorway and bounded-queue waiting room](../../docs/diagrams/textbook/03-semaphore-queue.svg)

**Figure 3.4.** The semaphore lets three tasks through at a time while the crowd waits behind it; the bounded queue holds six and turns the rest away — both the active work and the waiting work have a size.

The fix is to bound the waiting work as well as the active work. A bounded queue with fixed workers does both: a producer puts jobs into a queue of fixed size, and `limit` workers take one job at a time. When the queue is full, the producer waits — it cannot create more waiting work than the queue holds. The number of live task objects stays near `limit` plus the queue size, no matter how large the input is.

The reference implementation from the core lesson's advanced section shows the shape:

```python
async def bounded_map(items, fetch, limit=3, queue_size=6):
    if limit < 1 or queue_size < 1:
        raise ValueError("invalid limits")
    queue = asyncio.Queue(maxsize=queue_size)
    result = []

    async def producer():
        for i, item in enumerate(items):
            result.append(None)
            await queue.put((i, item))
        for _ in range(limit):
            await queue.put(None)

    async def worker():
        while True:
            job = await queue.get()
            try:
                if job is None:
                    return
                i, item = job
                result[i] = await fetch(item)
            finally:
                queue.task_done()

    async with asyncio.TaskGroup() as group:
        group.create_task(producer())
        for _ in range(limit):
            group.create_task(worker())
    return result
```

Measured on the same 20,000 items, this version peaks at 0.82 MB of traced memory — about 20 times less than the 17.0 MB of the semaphore-waiting version — and returns the identical results in input order. The producer blocks on `queue.put` when the queue is full, so at most `queue_size` jobs wait, and only `limit` workers plus one producer exist as tasks.

The trade is real: this version still retains all outputs, so memory is not entirely independent of input size, and it omits per-call timeouts and a shared deadline. Those are additions, not corrections — the shape is right, and the missing pieces are the same ones Sections 5 and 9 already describe.

So when is the semaphore enough, and when do you need the queue? The rule is simple, and it is worth memorizing:

> **Key idea.** A semaphore bounds active work. A bounded queue bounds waiting work too. Use a semaphore when the input is small enough that creating one task per item is cheap. Use a bounded queue with fixed workers when the input is a stream, or large enough that the waiting tasks themselves become the cost. The question is never "which is better" — it is "which cost grows with the input, and can I afford it?"

That is also why this chapter's client creates all tasks eagerly and says so openly. For a bounded lab with a handful of items, eager creation is the simplest correct behavior. Production replaces it with admission control — and that control is a design decision with its own trade-offs, not an afterthought. Lesson 38, backpressure, takes this question to its full scale.

<a name="chapter-section-7"></a>

## 7. From code to a state machine

Up to now we have talked about the client as code. It is useful to step back and describe it as a state machine, because the state machine makes the design's promises explicit — and explicit promises can be tested.

Each unit of work moves through a small set of states, and every event in the code maps to exactly one transition:

| Event | Transition | Invariant |
|---|---|---|
| Permit acquired | WAITING → RUNNING | Active count never exceeds `limit` |
| Result returned | RUNNING → DONE | Result stored at its input index |
| Timeout | RUNNING → TIMED_OUT | Remaining tasks are cancelled |
| Task raises | RUNNING → FAILED | First failure propagates; siblings cancelled |
| Cancel requested | Any → CANCELLED | No task survives `fetch_all` returning |
| Timeout after write | RUNNING → UNKNOWN_EFFECT | Reconcile, never blindly retry |

Read the invariant column as a list of promises. Each one is a property you can write a test for. "Active count never exceeds `limit`" is a test: count the peak, assert it equals the limit, and the lab test in Section 4 does exactly that. "No task survives" is a test: raise a timeout, then check that every task is done. "Reconcile, never blindly retry" is a test of the caller's policy, not of the client — which is itself a useful distinction, because it says where the client's responsibility ends.

A task's state is not the only state that matters. The run as a whole has a state too: how many permits are held, how many tasks are waiting, how much of the deadline remains. The semaphore owns the first two numbers, and nothing in this chapter's client owns the third — there is no shared deadline, only per-call timeouts.

That gap is the subject of Section 9, and it is the reason a per-call timeout can never substitute for a deadline: the deadline is a property of the run, and the timeout is a property of one call.

Production needs a few more states than this chapter's client. A run can be CANCELLED by its caller, and the workers must stop promptly rather than finishing one more item first. A sensitive call can require WAITING_APPROVAL, where the pipeline pauses for a human. And the timeout-after-write case needs UNKNOWN_EFFECT, which is the most honest state in the whole machine: it says "we do not know whether the write happened."

The correct response to UNKNOWN_EFFECT is reconciliation — ask the environment what actually happened, using a stable receipt or query — and never a blind retry. Retrying a write you cannot see can charge a customer twice, book a flight twice, or send a message twice. The state exists so that the code has somewhere to put its uncertainty instead of hiding it.

> **Common mistake.** Treating a timeout as evidence about the world. A `TimeoutError` says the client stopped waiting. It says nothing about what the remote service did. If the operation was a read, retrying is safe. If it was a write, retrying is a gamble. The text of the error does not distinguish the two — the caller must, by knowing which kind of operation it issued. This is the same mistake as Lesson 01's silent danger, stated at the level of the whole system: an error about waiting is not evidence about effects.

<a name="chapter-section-8"></a>

## 8. The mathematics of waiting

Everything so far has been about one run, a handful of calls. Now step back and ask what happens when the numbers grow. The answer is three pieces of arithmetic, and together they explain why this chapter's client looks the way it does.

Start with the ideal completion time. For $n$ independent requests of identical duration $t$ and a concurrency cap $c$, ignoring contention and scheduling overhead, the requests form waves of $c$ at a time, and the number of waves is $n$ divided by $c$, rounded up. Write it as $T_{ideal} = \lceil n / c \rceil \cdot t$, where $T_{ideal}$ is the ideal total time, $n$ is the number of requests, $c$ is the concurrency cap, $t$ is the duration of one request, and $\lceil \cdot \rceil$ means rounding up to the next whole number.

The rounding-up matters: with $n = 10$, $t = 0.2$ seconds, and $c = 3$, the waves are $3 + 3 + 3 + 1$, which is $\lceil 10 / 3 \rceil = 4$ waves, taking $0.8$ seconds — and the last wave holds a single request.

| Cap $c$ | Ideal waves | Ideal time |
|---:|---:|---:|
| 1 | 10 | 2.0 s |
| 2 | 5 | 1.0 s |
| 3 | 4 | 0.8 s |
| 5 | 2 | 0.4 s |
| 10 | 1 | 0.2 s |

Measured against this formula, the six-request experiment from Section 3 lands within a few milliseconds: limit 1 measured 1203.0 ms against an ideal 1200 ms; limit 2 measured 601.5 ms against 600 ms; limit 6 measured 200.5 ms against 200 ms. The formula predicts the shape of the result — doubling the cap halves the time until the waves run out — and the measurement confirms the overhead is small.

Look at the table and notice two things. First, the gains shrink fast: going from $c = 1$ to $c = 2$ saves a full second, but going from $c = 5$ to $c = 10$ saves only 0.2 seconds. Second, the last wave is usually partial, which is why the formula rounds up: a cap of 3 on 10 requests still pays for 4 waves, and the fourth wave's single request costs as much as a full wave.

Now the assumptions, because they matter as much as the formula. The derivation assumed identical durations, no contention, and no scheduling overhead. Real requests have different durations and do not finish in discrete waves — a fast call in wave one frees its permit early, and a slow call holds its permit across waves. The formula is an analytical illustration, not a measured service result. It tells you the shape of the trade-off, not the latency of your service.

Second, the retry arithmetic. If attempts fail independently with fixed probability $p$ and there are at most $R$ additional retries, the expected number of attempts is $E[N] = 1 + p + p^2 + \cdots + p^R$, where $E[N]$ is the expected attempt count, $p$ is the per-attempt failure probability, $R$ is the maximum number of retries, and $N$ is the number of attempts actually made.

Each term is the probability of reaching that attempt: the first attempt always happens, the second happens only if the first failed, the third only if the first two failed, and so on. At $p = 0.5$ and $R = 2$, the expectation is $E[N] = 1.75$. At $p = 0.2$ and $R = 3$, it is $E[N] = 1.248$.

Measured by simulation — 200,000 trials with a fixed seed — the mean attempts came out at 1.7517 for $p = 0.5$, $R = 2$, against the analytical 1.75; and 1.2474 for $p = 0.2$, $R = 3$, against the analytical 1.248. The simulation confirms the formula, and the formula is the reason retries are bounded: without the cap $R$, the sum continues, and a persistently failing operation retries forever.

But the assumptions deserve the same scrutiny. The derivation assumed failures are independent with a fixed $p$. During overload, failures are often correlated — the service is down for everyone at once — and retries can change $p$ itself, because retry traffic adds load to an already overloaded service. Retries amplify load exactly when the service can least afford it, which is why a retry policy needs a budget and a backoff, not just a count. Lesson 20, retries, takes this further.

Third, Little's law. For a stable system, the average number of items in the system $L$ equals the arrival rate $\lambda$ multiplied by the average time an item spends in the system $W$: $L = \lambda \cdot W$, where $L$ is the average number of items present, $\lambda$ is the average arrival rate, and $W$ is the average time in the system.

It is a statement about averages, not about any single moment, and it assumes the system is stable — arrivals and completions balance over time. It does not hold for an overloaded queue, where the backlog grows without bound and no stable average exists. Used honestly, it tells you what a queue depth means: if items arrive at 100 per second and each spends 0.5 seconds in the system, about 50 are present on average.

If you measure 5,000 present, either the arrival rate or the wait has changed, and the law tells you which question to ask.

<a name="chapter-section-9"></a>

## 9. The cost of waiting

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what waiting costs, and where the costs hide.

Start with the timeout that is not a deadline. A one-second operation timeout after ten seconds in the semaphore queue still yields an eleven-second wait. The per-call timeout measures the call, not the run. The fix is an absolute deadline: a single clock that no part of the system can rewind, shared across admission, backoff, and I/O. Before each stage, recompute the remaining budget as $remaining = deadline - now$, where $remaining$ is the time left, $deadline$ is the absolute end time, and $now$ is the current time.

Admission consumes the same budget as acting, so a slow queue cannot hide behind a generous per-call timeout. If $remaining$ is zero or negative, stop — do not start another call that cannot finish in time.

The same deadline logic applies to retries. Each retry consumes deadline, and a retry policy without a deadline can spend its entire budget retrying a call that will never succeed in time. The expected-attempts formula from Section 8 tells you how many attempts to expect; the deadline tells you whether you can afford them.

Then the memory cost, measured in Section 6: 20,000 semaphore-waiting tasks peak at 17.0 MB of traced memory, while the bounded-queue version peaks at 0.82 MB for the same 20,000 items. The difference is not the work — both versions do the same 20,000 fetches — it is the waiting.

A task object is small, about 850 bytes in that measurement, but a million of them is about 850 MB, and the queue that holds them is not free either. **Waiting work is not free work.** A design that creates a task per item pays for every item twice: once in memory while it waits, once in time while it runs. A design with fixed workers pays only for the workers and the bounded queue.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-item cost, repeated across a large input, becomes a structural problem. The response is also the same in both cases: do not just try harder. Change the structure — waves instead of sequences, a deadline instead of a per-call timeout, a bounded queue instead of unbounded task creation. That is what agent engineering is, already, in the third chapter.

<a name="chapter-section-10"></a>

## 10. Semaphore, queue, or serial

Three ways of running the same work deserve a fuller treatment now that you have seen the bounded client working, because choosing between them is the first scheduling decision in any agent project, and it is easy to get wrong.

**Serial** runs one call at a time. It is predictable, trivially testable, and cheap: no task objects, no permits, no queue. Its weakness is the one from Section 1: every wait is paid in full, in sequence, and ten 200-millisecond calls cost two seconds. Use it when there is one call, when calls depend on each other's results, or when the remote service cannot handle any concurrency at all.

**Semaphore-bounded gather** runs up to `limit` calls at once and creates one task per item. It is simple, preserves input order, and bounds active work tightly — the lab test proves the peak is exactly the limit. Its weakness is the one from Section 6: the waiting tasks are unbounded, and their memory grows with the input. Use it when the input is a bounded list you already hold, small enough that one task per item is cheap.

**Bounded queue with fixed workers** runs `limit` workers that pull from a queue of fixed size. It bounds both active and waiting work, and its memory stays near flat as the input grows — 0.82 MB against 17.0 MB in the Section 6 measurement. Its weakness is complexity: a producer, workers, poison pills to stop them, and result ordering that must be reconstructed by index. Use it when the input is a stream, or large enough that the waiting tasks themselves become the cost.

These three compose. A serial step can call a bounded client for one fan-out. A bounded client can run inside a pipeline whose stages are fixed workers. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with serial. Add bounded concurrency only when waiting dominates the runtime. Add a bounded queue only when the waiting work itself becomes the cost. Each step adds machinery; each step must pay for itself in measured time or memory.

The common failure is the reverse: reaching for unbounded concurrency to solve a problem that a semaphore handles cleanly, or for a worker pool to solve a problem that a list of ten items never had. Each additional mechanism adds failure surfaces — a queue that fills, a worker that dies, a poison pill that is lost. A simple fan-out does not need a pipeline. If you find yourself designing a worker pool for ten requests, stop and write the gather first.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "Async means parallel."** No. Async means overlapping waiting. A single-threaded event loop runs one coroutine at a time and switches only at `await` points. Two CPU-bound computations do not run simultaneously because they are async — they take turns on one thread, and neither yields while it computes. Parallelism needs threads, processes, or hardware; async needs waiting.

> **Misunderstanding 2 — "More concurrency is always faster."** No. More concurrency overlaps more waiting, but every concurrent call holds a connection, a buffer, and a share of the remote service. Past the service's capacity, more concurrency means more contention, more timeouts, and more retries — and the retry traffic makes the overload worse. The ideal-time formula has no contention term; the real service does.

> **Misunderstanding 3 — "A semaphore bounds everything."** No. A semaphore bounds active work. It does not bound the number of waiting tasks, the memory they consume, or the queue depth behind them. Twenty thousand tasks waiting on a semaphore cost 17.0 MB in the Section 6 measurement. Bounding the waiting work needs a bounded queue, not a bigger semaphore.

> **Misunderstanding 4 — "A timeout means the operation did not happen."** No. A timeout means the client stopped waiting. A write can commit on the remote service after the response is lost, and the timeout cannot distinguish that from a write that never started. Retry a read freely; reconcile a write. The error text does not know which kind of operation it was.

> **Misunderstanding 5 — "`gather` cleans up after failures."** No. `gather` propagates the first exception and returns. It does not cancel the surviving tasks and does not wait for them. The `finally` block in `fetch_all` is the cleanup, and removing it leaves timed-out runs with orphaned tasks doing work nobody waits for. Collection is not cleanup.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of measuring a concurrent program instead of assuming how it behaves.

### Q1 · Beginner: ideal latency

**Question.** Twelve equal I/O requests each take 150 ms. At concurrency five, what is the ideal total?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The requests form waves of five at a time: five, five, then two. That is $\lceil 12 / 5 \rceil = 3$ waves, each taking 150 ms. The final wave contains two requests, and it costs as much as a full wave — the rounding-up in the formula is doing real work here.

**Answer.** 450 ms.

**What this teaches.** Ideal time is waves times duration, and a partial final wave costs a full wave. If the measured time is much larger than 450 ms, the gap is scheduling, connection limits, contention, or uneven durations — and the gap is the interesting measurement, not the ideal.

</details>

### Q2 · Calculation: why not completion order?

**Question.** Request A takes 300 ms and request B takes 50 ms. What ordering does `gather(A, B)` return?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** B finishes first, after 50 ms, while A is still waiting. But `gather` collects results in input order, not completion order. The returned list is `[A result, B result]`, after 300 ms, when the slower call finishes. The order is a property of the collection, not of the finishing times.

**Answer.** `[A result, B result]`.

**What this teaches.** If you need results as soon as each one finishes, `asyncio.as_completed` gives you that — but then the input identifiers must be tracked separately, because the completion order no longer tells you which result belongs to which request. Order and earliness are a trade-off, and `gather` chooses order.

</details>

### Q3 · Coding: measure maximum active concurrency

**Question.** Write a check proving that `limit=2` never permits more than two active calls, and that no call is left active afterwards.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick is a fake fetch that counts. Increment a counter on entry, record the peak, sleep briefly, and decrement in a `finally` so cancellation is counted too. Then assert the results, the peak, and the final count:

```python
import asyncio
from solution import fetch_all

async def check():
    active = peak = 0

    async def fetch(x):
        nonlocal active, peak
        active += 1
        peak = max(peak, active)
        try:
            await asyncio.sleep(0.01)
            return x * 2
        finally:
            active -= 1

    assert await fetch_all(range(8), fetch, limit=2) == list(range(0, 16, 2))
    assert peak == 2
    assert active == 0

asyncio.run(check())
```

Run it from the lesson directory. The measured result matches the lab test: peak is exactly 2, and the final active count is 0, proving no call leaked. The `finally` matters: without it, a cancelled fetch would leave the counter incremented, and the peak would overstate the concurrency — or the final count would never return to zero.

**What this teaches.** Concurrency bounds are claims about runtime behavior, and the only way to verify them is to count at runtime. A fake fetch with a counter is the standard instrument, and the `finally` clause is part of the instrument, not decoration. The repository's own lab test does the same counting with a 0.001-second sleep; this version additionally checks the final active count.

</details>

### Q4 · Intermediate: recognize ambiguous effects

**Question.** A refund commits remotely, but its response is lost. The client times out. Is it safe to retry immediately?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The timeout says the client stopped waiting. It says nothing about whether the refund committed. If it did commit, an immediate retry charges the customer twice. If it did not, doing nothing leaves the refund undone. There is no information in the timeout that distinguishes the two cases, so no retry policy based on the timeout alone can be safe.

**Answer.** No. Reuse a stable idempotency key bound to the logical operation, so a retry is recognized as the same operation, or query the authoritative status first. If neither is supported, report UNKNOWN_EFFECT and reconcile. Semaphores and local cancellation cannot guarantee exactly-once external effects.

**What this teaches.** Reads and writes need different failure policies, and the difference is not in the error type — both produce a `TimeoutError` — but in what the operation does to the world. A client that retries writes like reads is a client that double-charges customers. The unknown-effect state from Section 7 exists so the code has somewhere to put this uncertainty instead of hiding it in a retry.

</details>

### Q5 · Expert: design a fair experiment

**Question.** How would you establish that the bounded client improves on serial and unbounded variants?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze the controls: fixed durations, fixed inputs, a fixed seed, and a fake concurrency counter. Compare four variants on identical synthetic delays — serial, unbounded `gather`, semaphore-bounded `fetch_all`, and the fixed-worker `bounded_map` from Section 6. For each, measure peak active calls, peak queue depth, task count, p50 and p95 latency, timeout count, and cleanup: every accepted job either finishes or is cancelled, and no worker survives teardown.

Then inject one failure among 100 jobs and measure how the failure propagates: does one failure cancel the rest, and how long does cleanup take? Then run a large input stream and measure memory against input size, to show the semaphore version's waiting-task cost growing while the bounded queue stays near flat. Cap all retries with a single shared deadline, and report the deadline behavior alongside the latency.

**Limits.** A sleep-based simulation measures the client's mechanism, not a production service's behavior. Real services have connection limits, variable latency, and ambiguous errors that a fake fetch cannot reproduce. A detector tuned on synthetic delays can still fail on a live service, and an async sleep experiment says nothing about CPU speedup — do not infer it. Production requires online evaluation against service-level objectives, which no frozen suite can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Concurrency overlaps waiting, and a semaphore bounds how much overlap is allowed — the lab test proves the peak is exactly the limit, never more. `gather` preserves input order and propagates the first failure, but it does not clean up, so the `finally` block cancels every unfinished task and waits for the cancellations to finish.

A per-call timeout starts after the permit is acquired, so it is not a deadline; a deadline is a single clock shared across admission, backoff, and I/O, recomputed as $remaining = deadline - now$. A semaphore bounds active work but not waiting work — 20,000 waiting tasks cost 17.0 MB against the bounded queue's 0.82 MB — so large or streaming inputs need fixed workers and a bounded queue.

And a timeout after a write proves nothing about the write: reconcile with an idempotency key or an authoritative query, and never retry blindly.

**Self-check.** Can you explain the difference between concurrency and parallelism without mentioning threads? Can you trace `fetch_all` on four 100 ms calls at limit 2 and predict the 201 ms result before running it? Can you write a peak-concurrency test, add it to the suite, and show it failing on a client that drops the semaphore?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 03-async-resilience --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into Little's law, the million-task counterexample, and the layered experiment. Lesson 04 turns the bounded client into a model call — the point where waiting meets probability.
