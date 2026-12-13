# Observability: find where the seconds went

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 06 and 14, especially the agent loop and evaluation

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have summarized a real set of spans by hand and in code, and you will know exactly why a percentile is not an average. Second pass: Sections 5–9, then design the trace experiment in Section 12, Q4, and change one variable at a time.

The mathematics in Sections 6 and 8 is the reason the engineering in Sections 5 and 7 exists. Read them in that order and the critical path will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. The agent took nine seconds. Where did they go?](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the summary](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: sum, or critical path?](#chapter-section-6)
- [7. From code to a trace topology](#chapter-section-7)
- [8. The mathematics of percentiles](#chapter-section-8)
- [9. The cost of watching](#chapter-section-9)
- [10. Logs, metrics, and traces: three instruments, three jobs](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. The agent took nine seconds. Where did they go?

Nineteen calls take 10 ms and one takes 1,000 ms. Does this lab's p95 expose the one slow call?

![Three-panel example: Sort call durations — 19 × 10 ms; 1 × 1,000 ms — A single long wait sits in the tail. / Apply nearest-rank p95 — Item 19 → 10 ms — ceil(0.95 × 20) = 19. / Inspect the rest of the tail — Maximum → 1,000 ms — One percentile doesn't tell the whole story.](../../docs/diagrams/textbook/15-mobile-example.svg)
**Figure 15.1.** One percentile doesn't tell the whole story.

Imagine you run the shop from Lesson 14. A customer asks where order A100 is. Your agent answers correctly, but it takes nine seconds, and the customer has already opened a second chat window to complain about the wait. Nine seconds is not a catastrophe. It is a question: where did the nine seconds go?

There are four plausible answers, and they point at four different fixes. The agent may have made many sequential tool calls, each one fast, adding up to a slow total. The model provider may have been slow on one call. A retry may have doubled the cost of a single flaky step.

Or the context may have grown so large that every model call carried a small library with it. Each answer is a different bug, in a different component, fixed by a different person, and the end-to-end number — nine seconds — cannot tell them apart.

That is the whole problem of observability in one story. **A single latency number says that something is slow. It never says what is slow.** To answer the question you need the run broken into pieces, each piece timed, each piece labeled with what it was and whether it worked, and the pieces connected so you can see which ones ran in parallel and which ones waited for each other.

> **Key idea.** Logs say what happened, metrics say how much, and traces say in what order and how long. A slow agent is diagnosed from its trace, not from its stopwatch: read the distribution, find the critical path, and fix the piece on it. If you remember one sentence from this chapter, remember that one.

The rest of this chapter is the engineering that makes that sentence practical: how to record a span, how to read a percentile without fooling yourself, how to tell parallel work from sequential work, and how to observe a system without leaking its secrets into your logs.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any dashboard, any span, or any code, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later number will feel mysterious.

### log

A log is a timestamped record of one event. Here an event is one thing that happened: a tool call started, a model returned, a retry was scheduled. A log line says what happened and when. Logs are the raw material; everything else in this chapter is an aggregation or a connection built on top of them.

### metric

A metric is an aggregate of numeric measurements over time. Here a measurement is one number from one event, such as a duration in milliseconds or a token count, and the aggregate is a summary across many events, such as a count, a mean, or a percentile. Metrics answer "how much" and "how often". They do not answer "which request" or "in what order".

### trace

A trace is the set of spans belonging to one request, connected by their parent relationships. Here a request is one end-to-end unit of work, such as answering one customer message, and the trace is the complete record of everything that request did. A trace answers "what happened, in what order, and how long did each part take".

### span

A span is one timed unit of work inside a trace. It has an identifier, a parent span identifier, a name, a start time, a duration, and an outcome. Here the identifier is a unique string for this span, the parent identifier is the identifier of the span that caused it, the name says what it was, such as `model.call` or `tool.lookup`, the duration is how long it took, and the outcome says whether it succeeded. A span without a parent is the root span of the trace.

### percentile

A percentile is a value below which a given fraction of measurements fall. In symbols, the $q$-th percentile is the value at rank $\lceil q \times n \rceil$ in the sorted measurements, where $q$ is the fraction, such as $0.95$ for the 95th percentile, $n$ is the number of measurements, and $\lceil \cdot \rceil$ is the ceiling function, which rounds up to the next whole number.

Here the rank is counted from the smallest measurement, so the 95th percentile is the measurement that only $5\%$ of the data exceeds. The 50th percentile is the median, the typical case. The 95th percentile is the tail, the slow case your worst customers experience.

Notice what is missing from these definitions. There is no mention of a particular tracing backend, a particular dashboard, or a particular vendor. That is deliberate. Observability is a measurement idea, not a product idea. You can understand all of it with a list of twenty spans and a sort, no account, no agent, no dashboard. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: **wall-clock time and monotonic time answer different questions**. A wall clock says when something happened in the real world: 14:32:05. A monotonic clock says how much time passed between two moments: 842 milliseconds. Wall clocks can jump backwards when the system clock is corrected; monotonic clocks cannot.

Use the wall clock to label when, and the monotonic clock to measure how long. Mixing them up is how a span ends up with a negative duration, and Section 5 shows the code that refuses to accept one.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us summarize a set of completed spans, because it is the smallest system where every observability mistake is visible. The spans are durations in milliseconds, each with a flag saying whether it succeeded. The summary reports the count, the error count, and the 95th percentile.

Take the acceptance test first, because it is the whole contract in three lines:

```python
assert summarize([{"duration_ms": i, "ok": i != 5} for i in range(1, 21)]) == {"count": 20, "errors": 1, "p95_ms": 19}
assert summarize([])["p95_ms"] is None
with self.assertRaises(ValueError): summarize([{"duration_ms": -1, "ok": True}])
```

Read it slowly. The spans are the integers $1$ through $20$, in milliseconds, and exactly one of them — the span with duration $5$ — failed, because `ok` is `False` exactly when `i` equals $5$. So the count is $20$ and the errors are $1$. The 95th percentile uses the nearest-rank rule from Section 2: the rank is $\lceil 0.95 \times 20 \rceil = \lceil 19 \rceil = 19$, and the 19th smallest of the numbers $1$ through $20$ is $19$.

So `p95_ms` is $19$. That is the whole computation: sort, count to the rank, read the value.

The second line is the empty-set rule, the same honesty rule as Lesson 14: with no spans, there is no 95th percentile to report, so it is `None`, not $0$. Reporting $0$ would claim every span was instant, and nothing was measured. `None` means "no measurement exists".

The third line is the invalid-duration rule: a duration of $-1$ milliseconds is impossible — time does not run backwards — so the function raises `ValueError` instead of silently including it. A negative duration is not a slow span. It is a broken clock, a corrupted record, or a bug in the instrumentation, and the summary refuses to pretend otherwise.

![Waterfall of one request with p50 at 10 ms and p95 at 19 ms](../../docs/diagrams/textbook/15-waterfall.svg)

**Figure 15.2.** One request's waterfall: two long bars overlap in time, one short red bar is the failed span; the ruler reads p50 10 ms and p95 19 ms, the 19th of 20 sorted durations.

Now the worked examples that make percentiles concrete. Run `summarize` on the integers $1$ through $100$:

```python
summarize([{"duration_ms": i, "ok": True} for i in range(1, 101)])
# {'count': 100, 'errors': 0, 'p95_ms': 95}
```

The rank is $\lceil 0.95 \times 100 \rceil = 95$, and the 95th smallest of $1$ through $100$ is $95$. The 50th percentile, by the same rule, is the value at rank $\lceil 0.50 \times 100 \rceil = 50$, which is $50$. So for the numbers $1$ through $100$, the typical span takes $50$ ms and the tail span takes $95$ ms. The gap between the two is the story: the typical customer waits $50$ ms, the unlucky $5\%$ wait almost twice as long.

Shrink the sample and watch the percentile go unstable. On the integers $1$ through $10$, the rank is $\lceil 0.95 \times 10 \rceil = \lceil 9.5 \rceil = 10$, so `p95_ms` is $10$, the maximum. On $1$ through $5$, the rank is $\lceil 0.95 \times 5 \rceil = \lceil 4.75 \rceil = 5$, so `p95_ms` is $5$, again the maximum.

On a single span of $42$ ms, the rank is $\lceil 0.95 \times 1 \rceil = 1$, so `p95_ms` is $42$. **On a tiny sample, the 95th percentile is just the maximum wearing a fancier name.** A p95 computed from five spans is not a tail measurement. It is one slow span, and it should be reported with its sample count attached, or not at all.

| Spans | $n$ | Rank $\lceil 0.95 n \rceil$ | `p95_ms` |
|---|---|---|---|
| $1$– $20$ ms, one error | 20 | 19 | 19 |
| $1$– $100$ ms | 100 | 95 | 95 |
| $1$– $10$ ms | 10 | 10 | 10 — the maximum |
| $1$– $5$ ms | 5 | 5 | 5 — the maximum |
| One span, $42$ ms | 1 | 1 | 42 — the only value |
| Two spans, $10$ and $20$ ms, one error | 2 | 2 | 20 |

Three things in this table deserve attention.

First, **the percentile is a rank, not an average**. Nothing is added, nothing is divided. The computation is: sort the durations, count to the rank, read the value. That simplicity is the point: a percentile cannot be dragged upward by one enormous outlier the way a mean can, and it cannot be gamed by dropping the slowest spans without changing the count.

Second, **the error count is separate from the latency**. The $1$– $20$ fixture has one error and a p95 of $19$; the two-span fixture has one error and a p95 of $20$. Errors and latency are different measurements, reported side by side, never merged into one number. A system with fast errors and a system with slow successes need different fixes, and a merged number hides which one you have.

Third, notice what does not happen. The summary never reads the span contents, never logs a prompt, and never stores a tool argument. It reads three fields — duration, outcome, count — and returns three numbers. That restraint is a privacy design, and Section 5 explains what happens when it is abandoned.

<a name="chapter-section-4"></a>

## 4. Building the summary

Here is the complete summary function. It is eight lines long, and you should read every one of them, because there is nothing else hiding behind it — no backend, no hidden state, no magic.

```python
import math

def summarize(spans):
    spans = list(spans)
    durations = sorted(s["duration_ms"] for s in spans)
    if any(not math.isfinite(d) or d < 0 for d in durations): raise ValueError("invalid duration")
    n = len(durations)
    return {"count": n, "errors": sum(not s["ok"] for s in spans), "p95_ms": durations[math.ceil(.95 * n) - 1] if n else None}
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`spans = list(spans)` materializes the input. The caller may pass a generator, a list, or any iterable, and the function needs to walk it twice — once for durations, once for errors — so it takes a snapshot first. That snapshot is also a boundary: the function works on its own copy of the list, and a caller that mutates the original afterwards cannot change the result.

`durations = sorted(s["duration_ms"] for s in spans)` extracts the durations and sorts them from smallest to largest. Sorting is the whole percentile computation in disguise: once the durations are sorted, the 95th percentile is just an index into the list. The sort costs $O(n \log n)$ time, where $n$ is the number of spans, and that is the most expensive thing this function does. For the teaching scale — tens or hundreds of spans — it is free. For millions of spans, Section 9 explains why production uses histograms instead.

`if any(not math.isfinite(d) or d < 0 for d in durations): raise ValueError("invalid duration")` is the validation, and it happens before any number is returned. It rejects two kinds of impossible duration: non-finite values — infinity and `NaN` — which mean an earlier computation already failed, and negative values, which mean a clock went backwards or the instrumentation is broken.

The check uses `math.isfinite`, which is `False` for both infinity and `NaN`, so one test covers both. Anything failing raises `ValueError("invalid duration")` before a summary is ever produced. **Validation happens before reporting, always.** A summary that silently includes a negative duration is a summary that lies about the tail.

`n = len(durations)` counts the spans. It is the denominator of the whole summary: the count, the error rate, and the percentile rank all depend on it. Note that `n` counts durations, which is the same as counting spans, because every span contributes exactly one duration. If a span had no duration field, the extraction line would raise a `KeyError` before this line is ever reached, and that is a deliberate teaching choice: the lab's contract is that every span has `duration_ms` and `ok`, and a span that violates the contract fails loudly rather than being silently skipped.

The return line assembles the report: `{"count": n, "errors": sum(not s["ok"] for s in spans), "p95_ms": durations[math.ceil(.95 * n) - 1] if n else None}`. Three fields, three measurements. The count is $n$. The errors are the number of spans whose `ok` flag is false, counted with `not s["ok"]`, which treats any falsy value — `False`, `None`, $0$ — as an error.

The p95 is the nearest-rank value: the index is $\lceil 0.95 \times n \rceil - 1$, where the $-1$ converts the one-based rank into a zero-based list index, and the whole expression is guarded by `if n else None`, which is the empty-set rule from Section 3.

### Trying it with the fixtures

Run the acceptance cases from Section 3 and the small-sample cases, and check that the answers match your hand computation:

```python
assert summarize([{"duration_ms": i, "ok": i != 5} for i in range(1, 21)]) == {"count": 20, "errors": 1, "p95_ms": 19}
assert summarize([])["p95_ms"] is None
assert summarize([{"duration_ms": i, "ok": True} for i in range(1, 101)])["p95_ms"] == 95
assert summarize([{"duration_ms": 42, "ok": True}])["p95_ms"] == 42
```

These assertions are the contract, written as checks. If your implementation in [exercise.py](exercise.py) passes them, it agrees with the hand computation. Run them with `python scripts/check.py 15-observability --exercise`.

### What this code is not

This is not a distributed tracing backend. It does not connect spans across processes, it does not store traces, it does not sample, and it does not draw a waterfall. It summarizes a list of spans that somebody else collected. The collection — emitting spans, propagating trace identifiers, exporting them — is the harder engineering, and Section 7 describes what it requires.

It is also not a latency oracle. A p95 of $19$ ms on twenty spans says that nineteen of those twenty spans finished within $19$ ms. It says nothing about the twenty-first span, nothing about next Tuesday's provider, and nothing about whether the customer was happy. A percentile describes the past. Treat anyone who quotes it as a promise about the future with suspicion.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A summary that only works when the spans are clean and the clocks are honest is a demo. The interesting part of the design is the failure modes, because an observability system meets far more misleading numbers in production than clean ones. There are five failure modes in this chapter, and one silent danger outside the code.

**Invalid durations.** A negative duration, an infinite duration, or a `NaN` duration all raise `ValueError` before any number is returned. Here a negative duration means a clock went backwards or the instrumentation subtracted the wrong timestamps, an infinite duration means a timeout was recorded as a number, and a `NaN` means an earlier computation already failed.

The guard clause exists so that a broken span fails loudly at the summary, instead of quietly corrupting the percentile. The test in [test_lab.py](test_lab.py) checks one of these: a duration of $-1$ must raise `ValueError`.

**Logging secrets by default.** The most expensive observability failure is not a wrong number. It is a secret in a log. A span that records the full prompt, the full tool argument, or an API key has copied the user's data into a system that is designed to be retained, searched, and shared.

The fix is a rule: never log sensitive prompts or tool arguments by default, redact identifiers before export, and treat the trace store as untrusted storage. The teaching summary gets this right by construction: it reads only durations and outcomes, and it cannot leak what it never touches. Check your production spans for the same property, and be suspicious of any span that carries a free-text field nobody redacted.

**Averaging percentiles.** Percentiles are not additive, and averaging them is the most common arithmetic mistake in observability. Two hosts each report a p95, and the team averages the two numbers and calls it the fleet p95. That number is wrong, and Section 8 proves it with a worked example: host A has twenty spans with a p95 of $100$ ms, host B has one span with a p95 of $1000$ ms, the equal-weight average is $550$ ms, and the true pooled p95 is $200$ ms.

The average is off by a factor of almost three, because it gives one span the same weight as twenty. Merge the underlying data — or merge histogram buckets — never the percentiles.

**Sampling bias.** A trace store that keeps every error and one in a hundred successes will show an error rate near $100\%$, even if the true error rate is $10\%$. The arithmetic is in Section 8: keep all $100$ errors and $9$ of $900$ successes, and the naive error rate is $\frac{100}{109} \approx 0.917$, against a true rate of $0.10$.

The fix is to record the inclusion probability with every sampled span, and to compute rates from the unsampled counters, not from the sampled traces. A sampled error rate without a known inclusion probability is a rumor, not a measurement.

**Clock skew across processes.** Inside one process, a monotonic clock measures elapsed time correctly. Across two machines, wall clocks disagree by milliseconds or more, and a span that starts on one machine and ends on another can appear to take negative time or to finish before it started. The fix is causal, not numerical: within one process, measure with a monotonic clock; across processes, interpret timing through parent-child relationships and sequence, not through raw timestamps.

A trace that spans machines is a graph with uncertain edge lengths, and any analysis that treats its timestamps as exact is overconfident.

> **Common mistake.** Treating the sum of span durations as the end-to-end latency. Two parallel spans of $800$ ms each sum to $1600$ ms, but the request that contains them takes $1000$ ms, because the spans overlap in wall time. The sum is work, not latency. The end-to-end latency follows the critical path, and Section 6 makes that precise.

<a name="chapter-section-6"></a>

## 6. The hard question: sum, or critical path?

So far the chapter has treated a trace as a list of durations. Now ask the question that turns a list into a diagnosis: if a request takes $1000$ ms end to end, and two of its spans each take $800$ ms, why do the span durations sum to $1600$ ms?

Start with the two spans. Each one took $800$ ms, and together they account for $1600$ ms of work. But work and latency are different things. If the two spans ran in parallel — two tool calls issued at the same time, two retrievals over different indexes — then their $800$ ms overlap in wall time, and the request waits only $800$ ms for both of them, not $1600$ ms.

If they ran sequentially — the second could not start until the first finished — then the request waits $1600$ ms. The same two durations, the same sum, and two different end-to-end latencies, decided entirely by whether the spans overlapped.

Define the terms precisely, because the confusion lives in the words. The **duration** of a span is the time between its start and its end: $d = t_{\text{end}} - t_{\text{start}}$, where $d$ is the duration, $t_{\text{start}}$ is the start time, and $t_{\text{end}}$ is the end time, both measured on a monotonic clock.

The **end-to-end latency** of a request is the duration of its root span: the time from the request arriving to the response leaving. The **critical path** is the longest chain of spans where each one waits for the previous one, and the end-to-end latency equals the sum of the durations on the critical path, plus queueing time.

Here queueing time is the time a span spends waiting to start — for a worker, for a connection, for a rate-limit token — which is not the time it spends doing work.

Work it out for numbers you can feel. A request takes $1000$ ms end to end. Inside it, a model span takes $800$ ms and a tool span takes $800$ ms, and they overlap almost completely. The sum of the spans is $1600$ ms, the critical path is $800$ ms plus the root span's own overhead, and the remaining $200$ ms of the $1000$ ms is queueing and overhead outside both spans.

The editorial question in this lesson's dataset is exactly this case: an end-to-end request of $1$ s with two parallel spans of $0.8$ s each, whose durations sum to $1.6$ s. The answer is that the sum is work and the $1$ s is latency, and confusing the two is how a team optimizes the wrong span.

Now the counterexample that breaks the naive fix. Suppose the team sees the $1600$ ms sum, concludes the model span is the problem, and halves it to $400$ ms. If the model span was on the critical path, the request drops to $600$ ms and the fix worked. If the model span was parallel to a slower tool span that was the real critical path, the request stays at $1000$ ms and the fix changed nothing the customer can feel. **Optimizing a span that is not on the critical path is invisible to the customer.** The trace waterfall exists to answer one question — which spans are on the critical path — and any optimization that starts before that question is answered is a guess.

A production trace needs four more things the teaching summary does not provide. First, **start and end times**, not just durations, because overlap can only be computed from intervals. Second, **parent identifiers**, because the critical path is a chain of parents and children, not a sorted list. Third, **queue time separated from execution time**, because a span that waited $700$ ms and worked $100$ ms needs a bigger worker pool, not a faster function.

Fourth, **cancellation and terminal spans on exception**, because a span that never ends — a request abandoned mid-flight — leaves a hole in the trace that the summary will never see. The deep dive extends this chapter into exactly that design: a span validator for missing parents, out-of-order arrival, and redaction.

<a name="chapter-section-7"></a>

## 7. From code to a trace topology

Up to now we have talked about spans as a list. It is useful to step back and describe them as a topology, because the topology makes the design's promises explicit — and explicit promises can be tested.

A trace is a tree. The root span is the request itself. Its children are the top-level steps: a model call, a retrieval, a tool call. Their children are the sub-steps: the tool call's own retries, the retrieval's index lookups. The parent identifier is the edge of the tree, and the trace identifier is what says these spans belong to the same request.

Two spans with the same trace identifier and a parent-child link are causally related: the child happened because the parent caused it. Two spans with the same trace identifier and no link between them are concurrent: they happened during the same request, but neither caused the other.

The tree gives you three operations a flat list cannot provide. First, **the waterfall**: lay the spans out on a time axis, one row per span, indented by depth, and the critical path is visible as the chain of bars that end where the next one begins. Second, **the attribution**: a slow root span can be blamed on exactly one child, by walking down the tree to the child whose duration plus its own children explain the parent's duration.

Third, **the orphan test**: a span whose parent identifier names a span that never arrived is an orphan, and orphans mean the trace is incomplete — a span was dropped, a process crashed, an export failed. The teaching summary cannot run any of these three operations, because it never sees a parent identifier.

That is a deliberate teaching choice, and the stretch assignment in the lesson asks you to add exactly this structure.

![Span family tree: request 1000 ms, two overlapping 800 ms children, one orphan](../../docs/diagrams/textbook/15-span-tree.svg)

**Figure 15.3.** A request of 1000 ms contains two overlapping 800 ms children; the orphan span's dashed line points at a parent that never arrived.

The tree also gives you the vocabulary for the four slow-agent causes from Section 1. Many sequential tool calls are a deep chain: each child waits for the previous one, and the critical path is the whole chain. A slow provider is one fat bar on the critical path. Retries are repeated siblings under the same parent, each one adding its duration to the parent's.

Oversized context is a model span whose duration grows with the request, visible only when you plot duration against input size across many traces. Four causes, four shapes in the tree, and the waterfall is what tells them apart.

<a name="chapter-section-8"></a>

## 8. The mathematics of percentiles

Section 3 derived the nearest-rank rule. This section turns it into a planning tool: what a percentile can and cannot do, and how to combine measurements from many machines without lying.

Start with the definition again, because the rest follows from it. The $q$-th percentile is the value at rank $\lceil q \times n \rceil$ in the sorted measurements, where $q$ is the fraction, $n$ is the number of measurements, and $\lceil \cdot \rceil$ rounds up. For $q = 0.95$ and $n = 20$, the rank is $\lceil 19 \rceil = 19$.

For $q = 0.50$ and $n = 100$, the rank is $50$. For $q = 0.95$ and $n = 5$, the rank is $\lceil 4.75 \rceil = 5$, which is the maximum, and that is why a p95 on five spans is just the maximum wearing a fancier name.

Now the first theorem of this section, stated plainly: **percentiles are not additive**. The p95 of a sum is not the sum of the p95s, and the p95 of a whole is not the average of the p95s of its parts. The proof is a worked example, computed by hand and verified against `summarize`.

Take twenty requests. Each request has a model span and a tool span. In eighteen requests, both spans take $100$ ms. In request one, the model span takes $1000$ ms and the tool span takes $100$ ms. In request two, the model span takes $100$ ms and the tool span takes $1000$ ms.

The model durations are nineteen spans of $100$ ms and one of $1000$ ms, so the model p95 is the value at rank $\lceil 0.95 \times 20 \rceil = 19$, which is $100$ ms. The tool durations are the same multiset, so the tool p95 is also $100$ ms. The sum of the p95s is $200$ ms.

But the end-to-end durations are eighteen requests at $200$ ms and two requests at $1100$ ms. Sorted, that is eighteen values of $200$ followed by two values of $1100$, so the end-to-end p95 is the value at rank $19$, which is $1100$ ms. The sum of the p95s says $200$ ms.

The true end-to-end p95 is $1100$ ms. The sum is wrong by a factor of five and a half, because the slow model span and the slow tool span hit different requests, and the sum of percentiles assumes they hit the same one. **Never add percentiles. Measure the end-to-end latency directly.**

The second theorem is the averaging fallacy, and it is the one that corrupts fleet dashboards. Host A has twenty spans: nineteen at $100$ ms and one at $200$ ms. Its p95 is the value at rank $19$, which is $100$ ms. Host B has one span at $1000$ ms.

Its p95 is $1000$ ms. The equal-weight average of the two p95s is $\frac{100 + 1000}{2} = 550$ ms. But the pooled data has twenty-one spans: nineteen at $100$ ms, one at $200$ ms, one at $1000$ ms. Sorted, the value at rank $\lceil 0.95 \times 21 \rceil = \lceil 19.95 \rceil = 20$ is $200$ ms.

The true pooled p95 is $200$ ms, not $550$ ms. The average gives one span the same weight as twenty, and the error is almost a factor of three. I verified all three numbers — host A $100$ ms, host B $1000$ ms, pooled $200$ ms — by running them through `summarize`.

The fix for both theorems is the same: merge the underlying data, not the summaries. In practice that means merging histogram buckets — counts of spans in fixed duration ranges — because buckets add exactly, while percentiles do not. Two hosts each report how many spans fell in each bucket, the buckets are summed, and the percentile is computed once from the merged histogram.

A histogram is an approximation: the percentile is known only to within a bucket width. That approximation is honest, because the bucket width is stated, and it is the price of combining measurements across machines without moving every span to one place.

One more piece of arithmetic deserves a second look: the sampling bias from Section 5. Suppose the true error rate is $10\%$: $100$ errors out of $1000$ spans. Keep every error, and keep $1\%$ of the $900$ successes, which is $9$ spans. The sampled store holds $109$ spans, $100$ of them errors, and the naive error rate is $\frac{100}{109} \approx 0.917$, against a true rate of $0.10$.

The naive rate is wrong by a factor of nine, and the error is invisible unless the inclusion probabilities are recorded. The correct computation weights each sampled span by the inverse of its inclusion probability: each error counts as $1$, each success counts as $100$, so the corrected error rate is $\frac{100 \times 1}{100 \times 1 + 9 \times 100} = \frac{100}{1000} = 0.10$.

That is the whole correction, and it only works if the sampling rate is known and recorded. **A sampled rate without a known inclusion probability is a rumor.**

Notice the pattern across Sections 6 and 8. Both are the same kind of argument: a small per-span fact, aggregated the wrong way, becomes a structural lie. The response is also the same in both cases: do not just try harder. Change the structure — measure the end-to-end latency directly, merge histograms instead of percentiles, weight samples by their inclusion probabilities. That is what observability engineering is.

<a name="chapter-section-9"></a>

## 9. The cost of watching

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what observability itself costs, and what that cost does to how much you can afford to watch.

A span costs time, money, and attention. Time: recording a span, serializing it, and exporting it adds microseconds to every operation, and a system that emits a span per token will spend more time observing than working. Money: storage is proportional to the number of spans times their size, and a fleet that emits a million spans a day pays for a million spans a day. Attention: a dashboard with fifty charts is a dashboard nobody reads, and an alert on every percentile is an alert everybody ignores.

The cost shapes the sampling. A system that keeps every span can afford it only while the volume is small. A system at scale samples, and sampling is a trade-off between cost and coverage: keep every error and a fraction of successes, and you can still compute error counts exactly while estimating latency from the sample.

But the sample must be random with a known rate, or the estimates are biased in exactly the way Section 8 showed. The cheapest correct sampling is head-based with a fixed rate and a recorded inclusion probability; the most expensive mistake is tail-based sampling that keeps the slow spans and drops the fast ones, because the sample is then selected on the very quantity being measured.

The summary itself has a cost in code, and it is worth stating plainly. Sorting $n$ durations costs $O(n \log n)$ time, where $n$ is the number of spans, and holding them costs $O(n)$ space. That is as cheap as a percentile can be on exact data, and it is cheap because the function sees every span.

Production systems that cannot afford to hold every span use histograms: fixed buckets, constant space, and a percentile known to within a bucket width. The histogram trades exactness for bounded cost, and the trade is explicit, because the bucket width is chosen in advance and stated in the report.

<a name="chapter-section-10"></a>

## 10. Logs, metrics, and traces: three instruments, three jobs

Three kinds of observability sit on the same spectrum, and choosing between them is easier once you have seen the summary working. They differ in one thing: what question they answer.

**Logs** answer "what happened?" They are the raw events, one line each, timestamped, searchable. Their strength is detail: the exact error message, the exact tool argument that failed, the exact sequence of events in one request. Their weakness is volume and structure: a million log lines are not a summary, and finding the slow requests in a log file is a search problem, not a measurement. Use logs to investigate one request after a metric or a trace has told you which one to look at.

**Metrics** answer "how much, and how often?" They are aggregates over time: counts, means, percentiles, rates. Their strength is cheapness and alertability: a metric can be computed continuously, stored compactly, and watched by an alert that fires when the p95 crosses a threshold. Their weakness is that they lose identity: a p95 of $200$ ms does not say which requests were slow, which tool was slow, or whether the slow requests share a cause. Use metrics to notice that something changed, and then switch instruments.

**Traces** answer "in what order, and how long?" They connect spans into a tree for one request, and the tree shows the critical path, the parallel work, and the attribution. Their strength is diagnosis: a trace says which span is on the critical path and which one is not. Their weakness is cost and incompleteness: traces are the most expensive instrument to store, and a trace with a missing span misleads in exactly the way Section 5 warned about. Use traces to diagnose what the metrics noticed.

![Three panels: a gauge with the p95 needle for metrics, a span tree with the critical path highlighted for traces, and a magnifying glass over one log line, chained by arrows: metric notices, trace diagnoses, log explains](../../docs/diagrams/textbook/15-three-instruments.svg)
**Figure 15.4.** Three instruments, one chain: the metric's gauge notices the rising p95, the trace's span tree diagnoses the slow span on the critical path, the log's magnifying glass explains the error in one line. Section 10.

These three compose. A metric alerts on a rising p95, a trace shows the slow span on the critical path, and a log shows the error message inside that span. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Metrics notice, traces diagnose, logs explain. Start with the metric, follow it to the trace, and end with the log line. Never start with the log file, and never stop at the metric.

The common failure is the reverse: staring at a dashboard that says the p95 rose, and guessing which component caused it, without ever opening a trace. A metric cannot answer a diagnostic question, and a guess about the slow span is a guess about where to spend the optimization budget. The trace is the instrument that answers it, and it costs one click to open.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real debugging time.

> **Misunderstanding 1 — "The average latency tells me how slow we are."** No. The mean is dragged by outliers and hides the tail. A system with a mean of $100$ ms and a p95 of $1100$ ms is a system whose worst customers wait eleven times longer than the average suggests. Report the p50 for the typical case and the p95 for the tail, and never quote the mean alone.

> **Misunderstanding 2 — "Adding up the span durations gives the total time."** No. Parallel spans overlap, and their sum is work, not latency. Two spans of $800$ ms inside a $1000$ ms request sum to $1600$ ms of work and $800$ ms of critical path. The end-to-end latency follows the critical path, and only the spans on it matter to the customer.

> **Misunderstanding 3 — "Averaging the p95s across hosts gives the fleet p95."** No. Percentiles are not additive, and Section 8 proved it: hosts with p95s of $100$ ms and $1000$ ms average to $550$ ms while the true pooled p95 is $200$ ms. Merge histogram buckets, never percentiles.

> **Misunderstanding 4 — "Sampling does not change the error rate."** No. Sampling changes every rate unless the inclusion probabilities are known and corrected for. Keeping all $100$ errors and $9$ of $900$ successes gives a naive error rate of about $0.917$ against a true rate of $0.10$. Use unsampled counters for rates, and sampled traces only for diagnosis.

> **Misunderstanding 5 — "More observability is always better."** No. Every span costs storage, every log line costs privacy risk, and every dashboard costs attention. Observability that nobody reads, that leaks secrets, or that biases its own rates is worse than no observability, because it produces confident wrong answers. Observe what the decisions need, redact the rest, and record the coverage.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing a percentile by hand before trusting a dashboard.

### Q1 · Beginner: nearest-rank percentile by hand

**Question.** The span durations are the integers $1$ through $20$ ms, and the span with duration $5$ ms failed. What are the count, the error count, and the p95? Here the p95 is the value at rank $\lceil 0.95 \times n \rceil$, where $n$ is the number of spans.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The count is $n = 20$. Exactly one span failed, so the errors are $1$. The rank is $\lceil 0.95 \times 20 \rceil = \lceil 19 \rceil = 19$, and the 19th smallest of the numbers $1$ through $20$ is $19$.

**Answer.** Count $20$, errors $1$, p95 $19$ ms.

**What this teaches.** A percentile is a rank, not an average: sort, count to the rank, read the value. The error count is a separate measurement, reported alongside the latency, never merged into it.

</details>

### Q2 · Calculation: small samples and the maximum

**Question.** What is the p95 of the integers $1$ through $10$, of $1$ through $5$, and of a single span of $42$ ms? Here the p95 is the value at rank $\lceil 0.95 \times n \rceil$, where $n$ is the number of spans.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** For $n = 10$, the rank is $\lceil 9.5 \rceil = 10$, so the p95 is the maximum, $10$ ms. For $n = 5$, the rank is $\lceil 4.75 \rceil = 5$, so the p95 is the maximum, $5$ ms. For $n = 1$, the rank is $\lceil 0.95 \rceil = 1$, so the p95 is the only value, $42$ ms.

**Answer.** $10$ ms, $5$ ms, $42$ ms — all of them the maximum.

**What this teaches.** On a tiny sample, the 95th percentile is just the maximum wearing a fancier name. A p95 without its sample count attached is not a tail measurement. Report the count, or do not report the percentile.

</details>

### Q3 · Coding: implement and test the summary

**Question.** Implement `summarize(spans)` and add tests for the empty set, an invalid duration, and a small sample.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): sort the durations, validate them before returning anything, and return `p95_ms = None` on the empty set. The tests in [test_lab.py](test_lab.py) check the three acceptance cases: the $1$– $20$ fixture with count $20$, errors $1$, and p95 $19$; `None` on the empty set; and `ValueError` for a duration of $-1$. Add a test of your own for the small-sample case:

```python
def test_small_sample_p95_is_max(self):
    assert summarize([{"duration_ms": i, "ok": True} for i in range(1, 6)])["p95_ms"] == 5
    assert summarize([{"duration_ms": 42, "ok": True}])["p95_ms"] == 42
```

**What this teaches.** The invalid-duration test is a negative test: it proves the summary refuses impossible data instead of silently including it. A test suite that only checks correct values cannot catch a summary that averages a negative duration into its tail, and that is how a broken clock becomes a wrong dashboard.

</details>

### Q4 · Intermediate: parallel spans and the critical path

**Question.** An end-to-end request takes $1$ s and two parallel spans each take $0.8$ s. Why can their durations sum to $1.6$ s? Design the trace that would let you prove it.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** The two spans overlap in wall time, so their durations sum to $1.6$ s of work while the request waits only $0.8$ s for both of them. The sum is work, not latency. To prove it, emit nested spans with a trace identifier and a parent span identifier, record start and end times from a monotonic clock, and draw the waterfall: the two $800$ ms bars overlap, the root span is $1000$ ms, and the critical path runs through one $800$ ms span plus $200$ ms of queueing and overhead.

Then inject a slow tool: lengthen one span to $1500$ ms and verify the end-to-end latency grows with it only when that span is on the critical path, and stays unchanged when it is parallel to a slower span. Distinguish queue time from execution time in the span, because a span that waited $700$ ms and worked $100$ ms needs a bigger worker pool, not a faster function.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that adding trace instrumentation actually helps — that it finds slow causes the summary alone misses — rather than merely adding cost?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a task suite that covers sequential tool chains, parallel calls, retries, a slow provider, and oversized context. For each task, record the expected critical path, the allowed tools, and the budgets. Run the system twice: once with the summary only, once with full nested spans, stable identifiers, and error classes.

For each slow task, record whether each setup identified the correct cause — the span on the critical path — and how long the diagnosis took. The traced setup should identify the parallel-versus-sequential distinction and the queue-versus-execution distinction that the summary cannot see, without failing valid traces that arrive out of order.

Report the diagnosis accuracy, the time to diagnosis, and the storage cost per request, and test privacy redaction: no span may carry a raw prompt, a secret, or an unredacted identifier. Compare tail latency by task and tool, and sample failures at known rates, never by comparing raw sampled fractions.

**Limits.** Simulated spans establish mechanism behavior, not production performance. A trace validator that is perfect on frozen fixtures can still fail on a real service with clock skew, dropped spans, and ambiguous errors. Production requires unsampled counters for service-level objectives, coverage accounting for dropped spans, and online evaluation of alert quality — none of which a frozen suite can provide. State these limits in the report, alongside the results, and do not present fixture numbers as evidence about production.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Logs say what happened, metrics say how much, and traces say in what order and how long: a slow agent is diagnosed from its trace, not from its stopwatch. A span carries an identifier, a parent identifier, a name, a duration, and an outcome, and the 95th percentile is the value at rank $\lceil 0.95 \times n \rceil$ in the sorted durations, where $n$ is the number of spans.

The end-to-end latency follows the critical path, not the sum of the spans: two parallel spans of $800$ ms sum to $1600$ ms of work inside a $1000$ ms request, and only the spans on the critical path matter to the customer. Percentiles are not additive: the true pooled p95 of hosts at $100$ ms and $1000$ ms is $200$ ms, not the $550$ ms average, so merge histogram buckets, never percentiles.

Sampling biases every rate unless the inclusion probabilities are known: keeping all $100$ errors and $9$ of $900$ successes gives a naive rate of about $0.917$ against a true rate of $0.10$. And observability has a cost — storage, privacy risk, attention — so observe what the decisions need, redact the rest, and attach the coverage to every percentile.

**Self-check.** Can you explain the inputs, the state, the outputs, and the failure paths without naming a tracing product? Can you compute a nearest-rank percentile by hand, say why a p95 on five spans is the maximum, and prove that two parallel $800$ ms spans fit inside a $1000$ ms request? Can you write a new test — an empty set, a negative duration, a single span — add it to the tests, and show it failing on an incorrect implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 15-observability --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into trace topology, critical-path reconstruction, and histogram merging. Lesson 16 turns from watching the system to protecting it: security is the set of boundaries that observability can see being crossed, and evaluation can prove were crossed.
