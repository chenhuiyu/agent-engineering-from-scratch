# Putting evidence on the same clock: temporal alignment

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Advanced · **Suggested time:** 2–4 hours with the exercises · **Prerequisites:** Lessons 37 and 98, especially grounding (Lesson 37) and stream latency (Lesson 98)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have aligned evidence to a time window by hand and in code, and you will know exactly why a touching boundary does not count. Second pass: Sections 5–9, then rerun the lab with your own windows and watch which evidence appears and disappears when you widen the window by one second.

The mathematics in Sections 7 and 8 is the reason the engineering in Sections 5 and 6 exists. Read them in that order and the formulas will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. Three clocks, one meeting](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the alignment](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: what if the clocks disagree?](#chapter-section-6)
- [7. From code to geometry](#chapter-section-7)
- [8. The mathematics of the overlap](#chapter-section-8)
- [9. The cost of widening the window](#chapter-section-9)
- [10. Nearest timestamp, overlap, tolerance](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. Three clocks, one meeting

A video window spans 10 to 14 s. An event ends exactly at 10 s. Does it overlap enough to be included?

![Three-panel example: Window and clip A — Window (10,14); A (8,12) — A overlaps the window by two seconds. / Clip B just touches — B (7,10) meets the boundary — Zero overlap: leave it out. / Check the premise — Put both on the same clock — High precision doesn't align clocks.](../../docs/diagrams/textbook/99-mobile-example.svg)
**Figure 99.1.** High precision doesn't align clocks.

Imagine you are building an agent that answers questions about a recorded meeting. A user asks: "What did we decide about the launch date?" Your agent has three sources. The audio transcript says the launch was discussed at 12:03. A video frame shows a slide titled "Launch: March" stamped 12:04. The event log records a poll closing at 12:03. Three sources, three timestamps, one question — and the timestamps do not agree with each other.

The problem is not that any of them is wrong. The problem is that they were never on the same clock. The audio recorder started when someone pressed a button. The video camera stamped frames from its own clock. The event log used the server clock. Each timestamp is honest inside its own world, and the worlds are offset from each other by seconds nobody recorded.

This chapter is about putting evidence on the same clock before you trust it. The mechanism is small: a time window, a list of events with start and end times, and one formula for overlap. The consequences are large, because every grounded answer your agent gives — every citation, every "the video shows" — rests on an alignment decision exactly like this one. Get the alignment wrong and the agent cites the wrong minute of the wrong recording with total confidence.

> **Key idea.** Overlap is not relevance, and a timestamp is not a clock. An event can overlap your window completely and still be the wrong evidence, and a timestamp can be precise to the millisecond and still be seconds off. If you remember one sentence from this chapter, remember that one.

This chapter follows Lesson 98, which taught you to measure time, and Lesson 37, which taught you to ground claims in evidence. Alignment is where the two meet: time becomes the key that joins evidence from different modalities, and the join is only as good as the clocks behind it.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every alignment you ever build will silently compare times that were never comparable.

### window

A window, written $W = [s, e)$, is a half-open interval of time from a start $s$ to an end $e$. Here $s$ is the window start, $e$ is the window end, and half-open means the start is included and the end is excluded: a moment exactly at $e$ is outside the window. The window is the question: "what happened during this span?"

### event interval

An event interval, written $[a, b)$, is a half-open interval from an event start $a$ to an event end $b$. Here $a$ is when the event started and $b$ is when it ended. A transcript segment, a video clip, and a log entry are all event intervals. An event that starts at $a$ and ends at $b$ covers the span in between, and nothing else.

### overlap

The overlap of a window $[s, e)$ and an event $[a, b)$ is the length of the time they share: $\text{overlap} = \max(0, \min(e, b) - \max(s, a))$, where $s$ and $e$ are the window bounds and $a$ and $b$ are the event bounds. Here $\min(e, b)$ is the earlier of the two ends, $\max(s, a)$ is the later of the two starts, and $\max(0, \cdot)$ turns a negative shared length into zero. Two intervals that merely touch share nothing.

### shared clock

A shared clock is a single time origin and scale that every timestamp in a system is measured against. Here the origin is the zero point all clocks agree on, and the scale is the length of one second. Alignment presupposes a shared clock: without one, subtracting two timestamps is arithmetic on unrelated numbers.

### tolerance

A tolerance, written $\delta$, is an amount by which a window is widened on both sides before alignment: $[s - \delta, e + \delta)$, where $s$ and $e$ are the window bounds and $\delta$ is the tolerance. Here widening is a deliberate choice to trade precision for recall: more events qualify, and some of them will be the wrong ones. Section 9 prices that trade.

Notice what is missing from these definitions. There is no model, no embedding, no semantic similarity. That is deliberate. Alignment in this chapter is purely temporal: intervals in, overlaps out. Semantic alignment — whether the overlapping evidence actually answers the question — is a separate step, and it comes after the temporal one, not instead of it. A transcript segment that overlaps your window by three seconds and talks about lunch is not evidence about the launch date, and no amount of overlap will make it so.

One more distinction, because it prevents the most common confusion in this chapter: **an interval's endpoints are not its timestamps**. The interval $[a, b)$ has two bounds, and the overlap formula uses both. A system that stores only one timestamp per event — the start, or the middle — cannot compute an overlap at all.

It can only compute a distance, and a distance is not an overlap. Section 10 returns to this, because nearest-timestamp retrieval is the most common substitute for alignment, and it fails in a specific, predictable way.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us align evidence to a window by hand. The window is $[2, 5)$ — from second 2 to second 5 — and three events compete for it: event `a` spans $[1, 3)$, event `b` spans $[5, 7)$, and event `c` spans $[2, 5)$. Here the window is 3 seconds long, and the events are a partial overlap, a touching boundary, and a perfect fit. Take each one slowly, because every later section refers back to these numbers.

![Window 2 to 5 with three candidate bars](../../docs/diagrams/textbook/99-window-edges.svg)

**Figure 99.2.** The window is 2 to 5. A bar from 1 to 3 overlaps its left edge, a bar from 5 to 7 only touches its right edge, and only the bar from 2 to 5 matches exactly.

Event `c` spans $[2, 5)$, exactly the window. Its overlap is $\min(5, 5) - \max(2, 2) = 5 - 2 = 3$ seconds. It covers the whole window. Event `a` spans $[1, 3)$. Its overlap is $\min(5, 3) - \max(2, 1) = 3 - 2 = 1$ second. It covers only the first second of the window.

Event `b` spans $[5, 7)$. Its overlap is $\min(5, 7) - \max(2, 5) = 5 - 5 = 0$ seconds. It starts exactly where the window ends, and the overlap is zero. Touching is not overlapping.

The result is sorted by overlap, largest first, with ties broken by event key in alphabetical order: `[("c", 3), ("a", 1)]`. Event `b` does not appear at all, because an overlap of zero means no shared time, and the function only returns events with positive overlap.

| Event | Interval | Overlap computation | Overlap |
|---|---|---|---|
| `c` | $[2, 5)$ | $\min(5, 5) - \max(2, 2) = 3$ | $3$ s |
| `a` | $[1, 3)$ | $\min(5, 3) - \max(2, 1) = 1$ | $1$ s |
| `b` | $[5, 7)$ | $\min(5, 7) - \max(2, 5) = 0$ | $0$ s, excluded |

Now run the same function on more cases, all computed by the reference code. Each row is a real run of `align`, not a prediction.

| Window and events | Result | What it means |
|---|---|---|
| `align((2, 5), [("a", 1, 3), ("b", 5, 7), ("c", 2, 5)])` | `[("c", 3), ("a", 1)]` | Perfect fit first, partial second, touching boundary excluded |
| `align((0, 10), [("x", -2, 3), ("y", 3, 8), ("z", 8, 12)])` | `[("y", 5), ("x", 3), ("z", 2)]` | Events may start before the window or end after it; only the shared part counts |
| `align((0, 4), [("b", 0, 2), ("a", 2, 4)])` | `[("a", 2), ("b", 2)]` | Equal overlaps sort by key, so `a` comes before `b` |
| `align((5, 9), [("s", 0, 6), ("t", 8, 20)])` | `[("s", 1), ("t", 1)]` | A long event can overlap by little; length is not overlap |
| `align((0, 10), [("a", 0, 4), ("b", 2, 6), ("c", 5, 9)])` | `[("a", 4), ("b", 4), ("c", 4)]` | Three-way tie, all overlap $4$, sorted by key |
| `align((0, 1), [("a", 2, 3)])` | `[]` | No shared time at all: an empty answer, not an error |
| `align((0, 100), [("a", 10, 20), ("b", 90, 110)])` | `[("a", 10), ("b", 10)]` | Two ten-second overlaps in a hundred-second window, tied and sorted by key |

Three things in this table deserve attention.

First, **the window clips the event, never the other way round**. Event `x` spans $[-2, 3)$, five seconds long, but only $3$ of those seconds fall inside the window $[0, 10)$, so its overlap is $3$. Event `z` spans $[8, 12)$, four seconds long, but only $2$ fall inside, so its overlap is $2$. The overlap formula measures shared time, and shared time is always bounded by the window. An event longer than the window can never overlap by more than the window's length.

Second, **equal overlaps are common, and the tie-break is doing real work**. In the three-way tie, `a`, `b`, and `c` all overlap by $4$ seconds, and the sort by key makes the output deterministic: the same input always produces the same order. Without a tie-break, the order would depend on the input order or the sort implementation, and two runs of the same query could return the same evidence in different orders. Deterministic output is a contract, not a convenience: it is what makes alignment testable.

Third, **the empty result is an answer**. `align((0, 1), [("a", 2, 3)])` returns `[]`, and that empty list says something precise: no event shares any time with this window. It does not say the events do not exist, and it does not say the window is invalid. It says the intersection is empty. Section 5 returns to why an empty alignment must be reported as an empty alignment, never silently widened into a non-empty one.

<a name="chapter-section-4"></a>

## 4. Building the alignment

Here is the complete teaching implementation. It is ten lines long, and you should read every one of them, because there is nothing else hiding behind it — no model, no clock synchronization, no hidden state.

```python
def align(window, events):
    import math
    start, end = window
    if not all(math.isfinite(x) for x in (start, end)) or end <= start:
        raise ValueError("invalid window")
    out = []
    for key, a, b in events:
        if not all(math.isfinite(x) for x in (a, b)) or b <= a:
            raise ValueError("invalid event")
        overlap = min(end, b) - max(start, a)
        if overlap > 0:
            out.append((key, overlap))
    return sorted(out, key=lambda x: (-x[1], x[0]))
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`start, end = window` unpacks the window into its two bounds. Here `start` is $s$ and `end` is $e$. The function takes the window as one pair, not two separate arguments, because a window is one thing: a span with two ends that belong together.

The guard clause checks the window before any event is examined. `math.isfinite(x)` rejects infinities and `NaN` for both bounds, because a non-finite bound would silently poison every overlap. `end <= start` rejects an empty or backwards window: a window with `end == start` spans zero seconds, and a window with `end < start` runs backwards. Both raise `ValueError("invalid window")` before a number is ever returned. The guard is the alignment's honesty: it refuses to align evidence to a span that is not a span.

`out = []` creates the result list. It starts empty, and every event that shares time with the window will add one pair to it. Nothing else goes in: the list contains only events with positive overlap, in the order they are found, and the sorting happens at the end.

The loop examines one event at a time. `for key, a, b in events` unpacks each event into its key and its two bounds: here `key` is the event's identifier, `a` is its start, and `b` is its end. Each event gets its own guard: both bounds must be finite, and `b <= a` raises `ValueError("invalid event")`, because an event that ends when it starts, or before it starts, spans no time.

The per-event guard matters: one malformed event must not silently corrupt the alignment of all the others, and it must not be skipped quietly either. It fails loudly, and the caller fixes the trace.

`overlap = min(end, b) - max(start, a)` is the whole formula in one line. Here `min(end, b)` is the earlier of the two ends — the window's end or the event's end, whichever comes first — and `max(start, a)` is the later of the two starts. Their difference is the shared length, or a negative number when the intervals do not meet at all.

There is no special case for "event before window" or "event after window": the same subtraction handles all four arrangements, and the `max(0, ...)` from the definition is replaced by the explicit test on the next line.

`if overlap > 0: out.append((key, overlap))` keeps only positive overlaps. The strict inequality is the half-open interval doing its work: an overlap of exactly zero — two intervals touching at one point — is excluded, exactly as Section 3 showed for event `b`. A `>=` here would be a one-character bug with large consequences: every event that merely touches the window would appear in the result with an overlap of zero, and downstream code that trusts "returned means relevant" would cite evidence that shares no time with the question.

`return sorted(out, key=lambda x: (-x[1], x[0]))` sorts the result by overlap descending, then by key ascending. Here `-x[1]` negates the overlap so that the largest comes first, and `x[0]` is the key, so ties break alphabetically. The sort is the determinism contract from Section 3: the same input always produces the same order, regardless of the order the events arrived in.

### Trying it with the worked cases

Run the cases from Section 3 through the function and check that the answers match your hand computation:

```python
assert align((2, 5), [("a", 1, 3), ("b", 5, 7), ("c", 2, 5)]) == [("c", 3), ("a", 1)]
assert align((0, 1), []) == []
```

These assertions are the contract, written as checks. If your implementation in [exercise.py](exercise.py) passes them, it agrees with the hand computation. Run them with `python scripts/check.py 99-temporal-alignment --exercise`.

### What this code is not

This is not clock synchronization. It assumes the window and the events already share a clock, and it has no way to check that assumption. It is not semantic matching: it ranks by shared seconds, not by whether the evidence answers the question. And it is not a citation system: it returns overlaps, and deciding how much overlap is enough to cite is a policy decision that lives outside this function.

The function is a ruler for shared time. What counts as enough shared time is the subject of the rest of the chapter.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

An alignment that only works when the intervals are clean is a demo. The interesting part of the design is the failure modes, because real traces meet far more confusing intervals than clean ones. There are five failure modes in this chapter, and one silent danger outside the code.

**An empty or backwards window.** A window with `end <= start` raises `ValueError`. A zero-length window spans no time, so nothing can overlap it, and a backwards window is a caller error. The test in [test_lab.py](test_lab.py) checks exactly this: `align((1, 1), [])` must raise `ValueError`. The correct response is to fix the window, not to treat it as a point query: a point query is a different operation with different semantics, and silently converting one into the other hides the caller's mistake.

**An empty or backwards event.** An event with `b <= a` raises `ValueError`, and the whole call fails — the function does not skip the bad event and align the rest. That strictness is deliberate. A trace with one malformed event is a trace whose provenance is suspect, and aligning the rest while ignoring the bad one would produce a result that looks complete but is not. Fail loudly, fix the trace, rerun.

**Non-finite bounds.** An infinity or a `NaN` in any bound raises `ValueError`. A `NaN` bound usually means an upstream computation failed and nobody noticed. The guard exists so that a broken trace fails loudly at the alignment, instead of quietly producing a `NaN` overlap that then sorts unpredictably — `NaN` comparisons are false in both directions, so a `NaN` overlap would land in an arbitrary position in the sorted output.

**Touching boundaries.** An event that starts exactly when the window ends, or ends exactly when the window starts, has overlap zero and is excluded. This is correct for half-open intervals, and it is the easiest rule in this chapter to get wrong by one character: changing `>` to `>=` admits zero-overlap events into the result.

The boundary rule is not a pedantic detail. A poll that closed at the exact second the window opened did not happen during the window, and citing it as window evidence is a factual error, not a rounding choice.

**Empty results.** An empty event list returns `[]`, and a window no event overlaps also returns `[]`. Neither is an error. The danger is downstream: if your agent treats an empty alignment as "no evidence" and then widens the window silently until something appears, it has changed the question without telling the user. An empty alignment is an answer — "nothing happened in this span, according to these sources" — and it must be reported as such. Widening is a deliberate choice with a price, and Section 9 prices it.

> **Common mistake.** Treating the overlap as a relevance score. An event can overlap the window by its full length and still be irrelevant: a transcript segment about lunch that happens to fall inside the launch-discussion window overlaps completely and answers nothing. Overlap ranks by shared time. Relevance is judged afterwards, by content, and a high overlap never excuses skipping that judgment.

**The silent danger: the unshared clock.** The function trusts that the window and the events share a clock, and it cannot check that trust. If the audio clock runs one second behind the video clock, every alignment is off by one second, and the function will return its overlaps with total confidence. Section 6 shows the arithmetic of that failure, because it is the failure that no amount of code inside this function can catch.

<a name="chapter-section-6"></a>

## 6. The hard question: what if the clocks disagree?

So far every alignment has assumed a shared clock. Now remove that assumption and watch the arithmetic break. Take the window $[2, 5)$ and an event that truly spans $[5, 7)$ — the same touching event `b` from Section 3, with a true overlap of zero. Now suppose the event's clock runs one second behind the window's clock, so the event is recorded as $[4, 6)$ instead of $[5, 7)$.

Here the recording is shifted one second earlier, because a clock that runs behind stamps earlier times. Compute the apparent overlap: $\min(5, 6) - \max(2, 4) = 5 - 4 = 1$ second. A true non-overlap has become an apparent overlap of one second, and the function cannot tell the difference. It returns `[("b", 1)]` with the same confidence as a genuine overlap.

![The same event on an audio clock and a video clock, one second apart](../../docs/diagrams/textbook/99-two-clocks.svg)

**Figure 99.3.** The same event sits at different positions on the audio clock and the video clock, one second apart. Align the clocks before aligning the events.

That is the central failure of this chapter, and it is worth stating plainly: **no overlap formula can detect a clock offset**. The formula measures shared time under the assumption that the times are comparable. When they are not, the output is wrong in a way that looks exactly like a right answer. The only defense is outside the function: calibrate the clocks, record the calibration, and carry the uncertainty into the result.

Calibration has a concrete form. If you know the offset — say the audio clock is $1$ second behind the video clock — you shift the recorded times before aligning: a recorded $[4, 6)$ becomes a true $[5, 7)$, and the overlap returns to zero. If you do not know the offset, you must say so: report the alignment as conditional on the calibration assumption, and report the assumption alongside the result. An alignment without a stated clock assumption is an alignment that claims more than it knows.

There is a second, subtler version of the same problem: **drift**. An offset is constant; drift grows with time. Two clocks that agree at the start of a meeting can disagree by seconds at the end, if one runs slightly fast. A fixed shift cannot fix drift, because the correction needed at minute 60 is larger than the correction needed at minute 1.

Drift requires either periodic re-synchronization or a recorded drift rate, and both are measurement work, not alignment work. If your sources drift, no overlap threshold will save you: the early alignments will be right and the late ones wrong, and the failure will look like the evidence getting worse over time.

> **Key idea.** Alignment quality is bounded by clock quality. The overlap formula is exact, and exactly as wrong as the clocks behind it. Spend your skepticism on the timestamps, not on the arithmetic.

<a name="chapter-section-7"></a>

## 7. From code to geometry

The overlap formula is a shape, and the shape is worth seeing, because it explains the one number this chapter has not yet defined: how much of the two intervals is shared relative to how much there is in total.

Take the window $[2, 5)$, three seconds long, and the event $[1, 3)$, two seconds long. Their overlap is $1$ second. Their union — the total span covered by at least one of them — runs from $1$ to $5$, which is $4$ seconds. The ratio of overlap to union is the **Intersection over Union**, written $\text{IoU}$:

$$\text{IoU} = \frac{\text{overlap}}{\text{len}(W) + \text{len}(E) - \text{overlap}}$$

Here $\text{IoU}$ is the Intersection over Union, $\text{overlap}$ is the shared time, $\text{len}(W)$ is the window length, and $\text{len}(E)$ is the event length. The denominator is the union length: the two lengths added, minus the overlap counted twice. For the worked case, that is $1 / (3 + 2 - 1) = 1 / 4 = 0.25$. An IoU of $0.25$ says the two intervals share a quarter of their combined span.

Read the IoU as a story about two different questions. Overlap answers "how much shared time is there?" in seconds. IoU answers "how much of the combined span is shared?" as a fraction. A three-second overlap is large for a three-second window and small for a hundred-second window, and the IoU is what makes that comparison visible.

The worked window $[2, 5)$ and event `c` $[2, 5)$ have overlap $3$ and IoU $3 / (3 + 3 - 3) = 1.0$: a perfect match. The window and event `a` have IoU $0.25$: a partial match. The window and event `b` have IoU $0 / (3 + 2 - 0) = 0$: no match at all.

The geometry also explains a fact from Section 3 that may have looked odd: **the sum of overlaps can exceed the window length**. Take the window $[0, 10)$ and events `a` $[0, 4)$, `b` $[2, 6)$, `c` $[5, 9)$. Each overlaps by $4$ seconds, so the sum is $12$ seconds — more than the window's $10$.

That is not an error. The events overlap each other as well as the window, so the same seconds are counted three times over. The union of the three events covers $[0, 9)$, which is $9$ seconds, so the coverage of the window is $9 / 10 = 0.9$, or 90 percent.

Sum of overlaps, union coverage, and IoU are three different numbers, and they answer three different questions: how much evidence is there in total, how much of the window is covered at all, and how tightly one event matches the window.

![Window 1 to 3 and event 2 to 5: overlap 1, union 4, IoU 1/4](../../docs/diagrams/textbook/99-iou.svg)

**Figure 99.4.** The window is 1 to 3 and the event is 2 to 5: they overlap by 1 and together span 4, so IoU is 1/4.

<a name="chapter-section-8"></a>

## 8. The mathematics of the overlap

Everything so far has been about one window and a few events. Now derive the formula from the beginning, because the derivation shows why it has no special cases — and where its guarantees stop.

Start with two intervals on one line: the window $[s, e)$ and the event $[a, b)$. Their shared part, if any, starts at the later of the two starts and ends at the earlier of the two ends. That is the whole derivation: the shared start is $\max(s, a)$, where $s$ is the window start and $a$ is the event start, and the shared end is $\min(e, b)$, where $e$ is the window end and $b$ is the event end. The shared length is the difference:

$$\text{overlap} = \max(0, \min(e, b) - \max(s, a))$$

Here $\text{overlap}$ is the shared time in seconds, and $\max(0, \cdot)$ turns a negative difference into zero. Walk through the four arrangements and watch the same formula handle all of them. Event entirely before the window: $[0, 1)$ against $[2, 5)$ gives $\min(5, 1) - \max(2, 0) = 1 - 2 = -1$, clamped to $0$.

Event entirely after the window: $[6, 8)$ against $[2, 5)$ gives $\min(5, 8) - \max(2, 6) = 5 - 6 = -1$, clamped to $0$. Event overlapping the left edge: $[1, 3)$ gives $\min(5, 3) - \max(2, 1) = 3 - 2 = 1$. Event containing the window: $[0, 10)$ against $[2, 5)$ gives $\min(5, 10) - \max(2, 0) = 5 - 2 = 3$, the full window length.

One formula, four arrangements, no branches. That branchlessness is why the code is one line: the `max` and `min` are doing the case analysis.

Now the cost. Computing one overlap is $O(1)$: a fixed number of comparisons and one subtraction. Computing all overlaps for $E$ events is $O(E)$. Sorting the result is $O(E \log E)$, where $E$ is the event count and $\log$ is the binary logarithm. The sort dominates, which means alignment is cheap: for a thousand events, the work is a thousand overlap computations and one sort of a thousand items.

The expensive part of a real alignment system is never this function. It is obtaining calibrated timestamps in the first place, and deciding what counts as enough overlap to cite.

What the formula does not guarantee is equally important. It does not guarantee that the highest-overlap event is the most relevant one: a long event that covers the whole window outranks a short event that covers the decisive second. It does not guarantee that the events are independent: overlapping events can repeat the same evidence, and the sum of overlaps double-counts it, as Section 7 showed with $12$ seconds of overlap covering $9$ seconds of window.

And it does not guarantee anything about the clocks. The formula is exact given the inputs, and the inputs are where all the risk lives.

There is one more piece of arithmetic worth deriving, because it decides how results are read: the **coverage** of a window by a set of events. Coverage is the union length divided by the window length: $\text{coverage} = |\bigcup E_i \cap W| / |W|$, where $\bigcup E_i \cap W$ is the union of the events intersected with the window and $|W|$ is the window length.

For the three-event example the coverage is $9 / 10 = 0.9$. Coverage answers "how much of the question's span has any evidence at all?" A coverage of $0.9$ with three events that all say the same thing is a well-covered window with redundant evidence. A coverage of $0.9$ with three events that contradict each other is a well-covered window with a disagreement. Coverage measures presence, not agreement, and the distinction matters the moment you start citing.

<a name="chapter-section-9"></a>

## 9. The cost of widening the window

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what happens when you widen the window to catch more evidence, because widening always catches something — and some of what it catches is wrong.

Take the worked window $[2, 5)$ and widen it by a tolerance of $\delta = 1$ second on both sides, giving $[1, 6)$. Here $\delta = 1$ is the tolerance and the widened window is two seconds longer. Run the same three events through it. Event `c` $[2, 5)$ still overlaps by $3$.

Event `a` $[1, 3)$ now overlaps by $\min(6, 3) - \max(1, 1) = 3 - 1 = 2$ seconds, up from $1$. Event `b` $[5, 7)$ now overlaps by $\min(6, 7) - \max(1, 5) = 6 - 5 = 1$ second, up from $0$ — the touching event that was correctly excluded is now included.

The result changes from `[("c", 3), ("a", 1)]` to `[("c", 3), ("a", 2), ("b", 1)]`, verified by running the code on the widened window.

Widening bought recall: an event that shared no time with the original window now appears. It paid for it with precision: that event is evidence about the seconds just outside the window, not about the window itself. If the question was "what happened between seconds 2 and 5", then `b`'s second of overlap is a second of the answer to a different question.

Tolerance is a bet that the clocks are slightly wrong and the nearby evidence is the right evidence. Sometimes that bet is right — a one-second clock error is exactly what tolerance is for. Sometimes it is wrong, and the widened window cites the neighboring minute as if it were the minute asked about.

The price grows with the tolerance. Widen by $\delta$ on both sides and the window grows by $2\delta$ seconds, so every event within $\delta$ of either edge is newly admitted. For a window of length $L$ and a tolerance $\delta$, the widened window is $L + 2\delta$ seconds long, and the fraction of the widened window that is not the original window is $2\delta / (L + 2\delta)$.

For $L = 3$ and $\delta = 1$, that is $2 / 5 = 0.4$: forty percent of the widened window is outside the question. For $L = 100$ and $\delta = 1$, it is $2 / 102 \approx 0.02$: two percent. Short windows pay far more for tolerance than long ones, which is why a one-second tolerance is cheap on a hundred-second window and expensive on a three-second one.

![An event touches the window edge but lands inside the tolerance band](../../docs/diagrams/textbook/99-tolerance.svg)

**Figure 99.5.** The event touches the window’s edge but lands inside the tolerance band, so it still counts as aligned.

The honest way to use tolerance is to report it. State the original window, the tolerance, and the widened window, and mark which results came from the widened part. An answer that says "event `b` overlaps the widened window by 1 second" is honest. An answer that says "event `b` overlaps the window" without mentioning the widening is not.

And never widen silently in a loop until something appears: that is not alignment, it is searching until you find an answer you like, and it will always succeed, which is exactly the problem.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a mechanism that looks exact — the overlap formula, the widened window — turns out to depend on a choice made outside it, the clock or the tolerance, and the honest response is to report the choice alongside the result. That is what alignment engineering is: not tighter arithmetic, but arithmetic with its assumptions attached.

<a name="chapter-section-10"></a>

## 10. Nearest timestamp, overlap, tolerance

Three alignment strategies sit on the same spectrum, and choosing between them is easier once you have seen the overlap formula working. They differ in one thing: what they compare.

**Nearest timestamp** picks the event whose single timestamp is closest to the query time. It needs only one number per event, which is why systems that store one timestamp per event use it. Its weakness is the one from Section 2: a distance is not an overlap. An event that starts near the query time but spans a different span entirely — a two-hour recording that starts one second before the window — is "nearest" and irrelevant.

Nearest timestamp also has no notion of coverage: it returns one event, and it cannot say whether that event covers the window or merely starts near it.

**Interval overlap**, this chapter's method, compares spans, not points. It needs two numbers per event, and it returns every event that shares time, ranked by how much. Its weakness is the clock: it assumes comparability, and it ranks by seconds, not by relevance. It is the right default whenever events have real durations — transcript segments, video clips, log entries with start and end — and the clocks are calibrated.

**Tolerance-expanded overlap** widens the window before comparing, as Section 9 showed. It trades precision for recall, and it is the right choice when the clocks are known to be slightly off and the cost of missing evidence is higher than the cost of admitting a neighbor. Its weakness is that the tolerance is a guess about the clock error, and a wrong guess admits exactly the wrong events.

These three compose in practice: use overlap as the default, fall back to tolerance when calibration is uncertain, and use nearest timestamp only when events genuinely have no duration — a point event like a button press, not a span. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Compare spans when events have spans, points when events are points, and widened spans only when you can state the clock error you are compensating for. Never let a point method answer a span question.

The common failure is the reverse: storing one timestamp per event because it is simpler, then using nearest timestamp for everything, and wondering why the agent cites the recording that started nearest the question instead of the recording that covers it. The data model decides the alignment method. If you want overlap, store intervals.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real citations.

> **Misunderstanding 1 — "A timestamp is a clock."** No. A timestamp is a reading from a clock. Two readings from two clocks are not comparable until the clocks are calibrated, and Section 6 showed a one-second offset turning a true non-overlap into an apparent overlap of one second.

> **Misunderstanding 2 — "Touching counts as overlapping."** No. Half-open intervals that touch at a point share zero seconds, and the function excludes them. A poll that closed at the exact second the window opened did not happen during the window.

> **Misunderstanding 3 — "Overlap is relevance."** No. Overlap ranks by shared seconds. A transcript segment about lunch inside the launch window overlaps completely and answers nothing. Relevance is judged by content, after alignment, never by overlap alone.

> **Misunderstanding 4 — "Widening the window is harmless."** No. Widening by one second on a three-second window makes forty percent of the widened window outside the question. Tolerance buys recall with precision, and the price must be reported, not hidden.

> **Misunderstanding 5 — "The sum of overlaps is the coverage."** No. Overlapping events double-count shared seconds: three events overlapping by $4$ seconds each sum to $12$ seconds but cover only $9$ seconds of a ten-second window. Sum measures total evidence; coverage measures how much of the window has any evidence at all.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of aligning evidence by hand before trusting a citation.

### Q1 · Beginner: align a full window

**Question.** Align the window $[0, 6)$ against events `p` $[0, 6)$, `q` $[1, 2)$, and `r` $[5, 6)$. Compute each overlap and the sorted result. Here the window is 6 seconds long, and the events are a perfect fit and two partial fits.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Event `p` spans exactly the window: $\min(6, 6) - \max(0, 0) = 6 - 0 = 6$ seconds. Event `q` spans $[1, 2)$: $\min(6, 2) - \max(0, 1) = 2 - 1 = 1$ second. Event `r` spans $[5, 6)$: $\min(6, 6) - \max(0, 5) = 6 - 5 = 1$ second. The overlaps are $6$, $1$, and $1$. Sorted by overlap descending with ties by key, `q` comes before `r`.

**Answer.** `[("p", 6), ("q", 1), ("r", 1)]`.

**What this teaches.** A perfect fit outranks everything, and a tie is decided by the key, not by input order. If your implementation returns `r` before `q`, the sort key is wrong: check that ties break on `x[0]` ascending. Verify with code: `align((0, 6), [("p", 0, 6), ("q", 1, 2), ("r", 5, 6)])` returns exactly this list.

</details>

### Q2 · Calculation: IoU for two events

**Question.** The window is $[0, 10)$, ten seconds long. Event `a` spans $[2, 6)$ and event `b` spans $[8, 14)$. Compute the overlap and the IoU for each. Here IoU is the overlap divided by the union length, and the union length is the window length plus the event length minus the overlap.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Event `a`: the overlap is $\min(10, 6) - \max(0, 2) = 6 - 2 = 4$ seconds. The union is $10 + 4 - 4 = 10$ seconds, so the IoU is $4 / 10 = 0.4$. Event `b`: the overlap is $\min(10, 14) - \max(0, 8) = 10 - 8 = 2$ seconds. The union is $10 + 6 - 2 = 14$ seconds, so the IoU is $2 / 14 \approx 0.143$.

**Answer.** Event `a`: overlap $4$ seconds, IoU $0.4$. Event `b`: overlap $2$ seconds, IoU about $0.143$.

**What this teaches.** Overlap and IoU disagree on purpose: `a` overlaps twice as much as `b` in seconds, but its IoU is nearly three times `b`'s, because `b` also extends further outside the window. Overlap ranks by shared time; IoU ranks by how tightly the event matches the window. Report both when the ranking matters, and say which one you sorted by.

</details>

### Q3 · Coding: implement and test the alignment

**Question.** Implement `align(window, events)` and add tests for the worked case, an empty event list, a touching boundary, and one invalid input.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): validate the window, validate each event, keep overlaps strictly greater than zero, and sort by overlap descending then key ascending. The tests in [test_lab.py](test_lab.py) check the worked case, the empty case, and the invalid window. Add a test of your own for the touching boundary — the case that catches a `>=` bug:

```python
def test_touching_boundary_excluded(self):
    self.assertEqual(align((2, 5), [("b", 5, 7)]), [])
```

**What this teaches.** The boundary test is the most valuable test in this chapter, because it is the only one that distinguishes `>` from `>=`. A test suite without it would pass an implementation that admits zero-overlap events, and the bug would surface later as wrong citations. Write the test that distinguishes the one-character change.

</details>

### Q4 · Intermediate: choose a tolerance and defend it

**Question.** A meeting window is $[10, 20)$, ten seconds long. The audio clock is known to be off by at most half a second, in either direction. Choose a tolerance, compute the widened window, and state what fraction of the widened window lies outside the original question.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The known error bound is $0.5$ seconds, so set the tolerance to $\delta = 0.5$: the widened window is $[9.5, 20.5)$, which is $10 + 2 \times 0.5 = 11$ seconds long. The fraction outside the original window is $2\delta / (L + 2\delta) = 1 / 11 \approx 0.09$, or about 9 percent. Any event overlapping only the widened part must be marked as tolerance evidence, not window evidence, when it is cited.

**Reference design.** Set the tolerance from the measured clock error, never from habit: if the error bound is unknown, the tolerance is zero until calibration exists. Record the original window, the tolerance, and the widened window in the result, and tag each returned event with whether its overlap touches the original window or only the widened margin. Never widen in a loop until something appears. If the widened alignment is still empty, report the empty alignment and the tolerance that was tried.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that interval overlap beats nearest-timestamp retrieval, rather than merely differing from it?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Generate synthetic ground truth: a set of events with known intervals and known relevance to a set of query windows, including events that start near a window but span elsewhere, events that touch a boundary, and events recorded with a known clock offset. Run three methods on the same data: nearest timestamp, interval overlap, and tolerance-expanded overlap with the true offset as the tolerance.

For each method, report event precision and recall against the known relevance, the time error of the top-ranked event, and the number of wrong-source citations. Overlap should beat nearest timestamp on precision, because nearest timestamp admits events that start near the window but do not cover it. Tolerance should recover the offset events that plain overlap misses, at the cost of admitting neighbors.

**Limits.** Synthetic intervals establish mechanism behavior, not production performance. Real traces have drift, not just fixed offsets; real relevance is semantic, not just temporal; and real events have uncertain boundaries, not exact ones. A method that wins on synthetic data can lose when boundaries are uncertain, because overlap is sensitive to boundary errors in a way nearest timestamp is not.

State these limits in the report, alongside the results, and do not present synthetic precision as evidence about live citations. Production requires calibrated clocks and human-judged relevance, not just interval arithmetic.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A window $[s, e)$ is a half-open question about a span of time, and an event $[a, b)$ is evidence with a start and an end, and the overlap $\max(0, \min(e, b) - \max(s, a))$ is the shared time between them, where $s$ and $e$ are the window bounds and $a$ and $b$ are the event bounds.

Touching is not overlapping: an event that starts exactly when the window ends shares zero seconds and is excluded, and changing `>` to `>=` is a one-character bug that admits it. Results sort by overlap descending with ties by key, so the same input always produces the same order, and an empty result is an answer — nothing shares time with this window — never a reason to widen silently.

Overlap is not relevance, and a timestamp is not a clock: a one-second offset can turn a true non-overlap into an apparent overlap of one second, and no formula inside the alignment can detect it. IoU divides overlap by union, so it ranks tight matches above loose ones, while the sum of overlaps double-counts shared seconds and coverage measures how much of the window has any evidence at all.

And tolerance is a priced trade: widening a three-second window by one second makes forty percent of the widened window outside the question, so the tolerance, the original window, and the widened window must all be reported with the result.

**Self-check.** Can you compute the overlap for a partial fit, a perfect fit, and a touching boundary without looking at the table? Can you explain why a one-second clock offset is invisible to the overlap formula, and what you would record instead of trusting it? Can you derive the IoU from the overlap and the two lengths, and use the widening fraction $2\delta / (L + 2\delta)$ to decide whether a tolerance is cheap or expensive for your window?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 99-temporal-alignment --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into interval alignment, uncertainty, and modality clocks. Lesson 100 is the last chapter of the course, and it brings the whole arc together: a voice agent that must decide, from a stream of speech and silence, when the user has finished speaking — and answer before the silence gets awkward.
