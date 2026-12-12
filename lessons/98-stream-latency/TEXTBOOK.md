# The first token is a promise: stream latency

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Advanced · **Suggested time:** 2–4 hours with the exercises · **Prerequisites:** Lessons 19 and 58, especially streaming (Lesson 19) and continuous batching (Lesson 58)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have measured time to first token, mean inter-token latency, and throughput by hand and in code. Second pass: Sections 5–9, then rerun the lab with your own traces and watch which number moves when you change one thing.

The mathematics in Sections 7 and 8 is the reason the engineering in Sections 5 and 6 exists. Read them in that order and the formulas will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A blank screen, then words](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the measurement](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: what does the mean hide?](#chapter-section-6)
- [7. From code to a timeline](#chapter-section-7)
- [8. The mathematics of weighting](#chapter-section-8)
- [9. The cost of batching](#chapter-section-9)
- [10. Batch, stream, buffer](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A blank screen, then words

Two replies emit their first token at 200 ms, but one feels stuck. Which timing metric distinguishes them?

![Three-panel example: Stream A token times — 200, 350, 500 ms — First: 200 ms; mean gap: 150 ms. / Stream B token times — 200, 210, 500 ms — Same first-token time and mean gap. / Inspect the longest gap — A: 150 ms; B: 290 ms — The mean hides a long stall.](../../docs/diagrams/textbook/98-mobile-example.svg)
**Figure 98.1.** The mean hides a long stall.

Imagine you ask two chatbots the same question. The first one thinks for eight seconds, then dumps a whole paragraph on your screen at once. The second one shows its first word after half a second, then the rest flows in, word by word. Both took the same eight seconds to finish. Which one felt faster?

The second one, and it is not close. The user does not experience "total time". The user experiences the wait before anything appears, and then the rhythm of the words arriving. A streaming agent lives or dies by those two experiences, and this chapter is about measuring them honestly.

The measurement has three numbers, and they answer three different questions. **Time to first token** answers: how long did the user stare at a blank screen? **Inter-token latency** answers: once the words started, how steadily did they arrive? **Throughput** answers: how much text did the system produce per second of wall-clock time?

Confuse them and you will optimize the wrong one. A system with a fast first token and a four-second stall in the middle feels broken, and a system with a slow first token and a smooth stream feels sluggish, and the three numbers are what let you tell those two failures apart.

> **Key idea.** The first token is a promise. It tells the user the system heard them and is working. Everything after that is the system keeping the promise, one gap at a time. If you remember one sentence from this chapter, remember that one.

This chapter is the last stretch of the course's measurement arc. Lesson 19 taught you to stream. Lesson 58 taught you to batch. This chapter teaches you to measure what both of those do to a real user, with three numbers you can compute from a list of timestamps and nothing else.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every latency number you ever read will blur into every other one.

### request start

The request start, written $t_0$, is the timestamp when the request begins, measured on a monotonic clock. Here $t_0$ is the start time and a monotonic clock is a clock that never goes backwards, unlike a wall clock that can jump when the system time is corrected. Every latency in this chapter is a difference from $t_0$, never an absolute clock reading.

### time to first token (TTFT)

Time to first token, written $F$, is the first token's timestamp minus the request start: $F = t_1 - t_0$, where $t_1$ is the timestamp of the first token and $t_0$ is the request start. Here $F$ is the blank-screen wait. A TTFT of $0.5$ seconds means the user waited half a second before seeing anything.

### inter-token latency (ITL)

Inter-token latency is the sequence of gaps between successive tokens: $g_i = t_{i+1} - t_i$, where $t_i$ and $t_{i+1}$ are the timestamps of two consecutive tokens and $g_i$ is the gap between them. Here $i$ counts tokens from the first. The mean gap, written $\bar{g}$, is the average of these gaps. One gap is a stall; the mean gap is the rhythm.

### elapsed time

Elapsed time, written $T$, is the last token's timestamp minus the request start: $T = t_n - t_0$, where $t_n$ is the timestamp of the last of $n$ tokens and $t_0$ is the request start. Here $T$ is the whole run, blank wait included. Elapsed time is the denominator of throughput, and it is the only time span that includes everything the user waited for.

### throughput

Throughput, written $R$, is the number of tokens divided by the elapsed time: $R = n / T$, where $n$ is the number of tokens and $T$ is the elapsed time. Here $R$ is measured in tokens per second. A throughput of $3$ tokens per second means the system produced three tokens for every second the user waited, first-token wait included.

Notice what is missing from these definitions. There is no model, no GPU, no batch size, no queue. That is deliberate. These five ideas are pure measurement: timestamps in, three numbers out. They apply to a local model, a remote API, or a toy list of numbers in a test, and they mean the same thing in all three cases.

One more distinction, because it prevents the most common confusion in this chapter: **TTFT is not elapsed time, and elapsed time is not TTFT**. TTFT is the wait before the first word. Elapsed time is the wait before the last word. Throughput divides by elapsed time, never by TTFT. Section 5 shows the arithmetic error that follows from mixing them up.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us measure one run by hand. The request starts at $t_0 = 0$ seconds, and three tokens arrive at $0.5$, $0.7$, and $1.0$ seconds. Here $t_0 = 0$ is the request start, and $0.5$, $0.7$, $1.0$ are the token timestamps. Take it slowly, because every later section refers back to these numbers.

![A horizontal timeline with a start flag at 0, three word bubbles at 0.5, 0.7 and 1.0 seconds, a TTFT bracket from 0 to 0.5, and gap brackets 0.2 and 0.3](../../docs/diagrams/textbook/98-timeline.svg)
**Figure 98.2.** Three tokens at 0.5, 0.7 and 1.0 s: TTFT is 0.5 s, the gaps are 0.2 and 0.3 s, the elapsed time is 1.0 s.

The first token arrives at $0.5$, so the time to first token is $F = 0.5 - 0 = 0.5$ seconds. The user stared at a blank screen for half a second. The gaps are $g_1 = 0.7 - 0.5 = 0.2$ seconds and $g_2 = 1.0 - 0.7 = 0.3$ seconds.

The mean gap is $\bar{g} = (0.2 + 0.3) / 2 = 0.25$ seconds. The elapsed time is $T = 1.0 - 0 = 1.0$ second. The throughput is $R = 3 / 1.0 = 3$ tokens per second.

| Quantity | Symbol | Computation | Value |
|---|---|---|---|
| Time to first token | $F$ | $0.5 - 0$ | $0.5$ s |
| First gap | $g_1$ | $0.7 - 0.5$ | $0.2$ s |
| Second gap | $g_2$ | $1.0 - 0.7$ | $0.3$ s |
| Mean gap | $\bar{g}$ | $(0.2 + 0.3) / 2$ | $0.25$ s |
| Elapsed time | $T$ | $1.0 - 0$ | $1.0$ s |
| Throughput | $R$ | $3 / 1.0$ | $3$ tokens/s |

Now run the same function on more cases, all computed by the reference code. Each row is a real run of `latency`, not a prediction.

| Start and tokens | Result | What it means |
|---|---|---|
| `latency(0, [0.5, 0.7, 1.0])` | $(0.5, 0.25, 3.0)$ | Half a second of blank screen, then a steady stream |
| `latency(0, [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0])` | $(0.1, 0.1, 10.0)$ | Ten even tokens: fast start, fast rhythm, 10 tokens per second |
| `latency(2, [2.5, 3.0, 4.0])` | $(0.5, 0.75, 1.5)$ | Same shape as the first case, shifted to start at 2 seconds |
| `latency(0, [0.3])` | $(0.3, \text{None}, 3.33)$ | One token: a TTFT exists, but there is no gap to average |
| `latency(0, [2.0, 2.0])` | $(2.0, 0.0, 1.0)$ | Two tokens at the same instant: a two-second wait, then a zero gap |
| `latency(0, [0])` | $(0, \text{None}, \text{None})$ | A token at the start instant: zero TTFT, and no elapsed time to divide by |
| `latency(0, [])` | $(\text{None}, \text{None}, \text{None})$ | No tokens at all: there is nothing to measure |

Three things in this table deserve attention.

First, **the single-token row is the one people get wrong**. With one token there is no gap, so the mean gap is `None`, not zero. A zero would claim the tokens arrived with no delay between them, which is false: there was only one token, so "between them" has no meaning.

But throughput is still defined: one token in $0.3$ seconds is about $3.33$ tokens per second. `None` means "undefined", and it means something different in each column. Read each `None` as a sentence: no gap exists, or no elapsed time exists, or no tokens exist.

Second, **the shifted case proves the measurement is translation-invariant**. Moving the start from $0$ to $2$ and every token by the same $2$ seconds leaves the TTFT at $0.5$ and changes only the numbers that depend on the gaps. Latency is about differences, never about absolute clock readings. That is why the definition insists on a monotonic clock: what matters is that differences are honest, not that the clock agrees with the wall.

Third, **the two-tokens-at-once row shows that throughput can be low even when the gaps are zero**. The tokens arrived together at $2.0$ seconds, so the mean gap is $0.0$ — a perfect rhythm, if you only look at gaps. But the user waited two seconds for anything to appear, so the throughput is $2 / 2.0 = 1$ token per second. Gaps measure the stream. Throughput measures the whole wait. You need both, and Section 6 shows a case where the mean gap actively misleads you.

<a name="chapter-section-4"></a>

## 4. Building the measurement

Here is the complete teaching implementation, formatted for reading from the reference in [solution.py](solution.py). It is short, and you should read every line of it, because there is nothing else hiding behind it — no model, no server, no hidden state.

```python
def latency(start, times):
    import math
    times = list(times)
    if not all(math.isfinite(x) for x in [start, *times]) or times and (times[0] < start or any(b < a for a, b in zip(times, times[1:]))):
        raise ValueError("invalid timestamps")
    if not times:
        return None, None, None
    elapsed = times[-1] - start
    return times[0] - start, (times[-1] - times[0]) / (len(times) - 1) if len(times) > 1 else None, len(times) / elapsed if elapsed > 0 else None
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`times = list(times)` copies the input into a list. The copy matters for one reason: the function indexes `times[0]` and `times[-1]` and zips the list with itself, and all of that is simpler and safer on a real list than on an arbitrary iterable that might be consumed once. It also freezes the input: if the caller keeps appending timestamps while the function runs, the measurement still describes one fixed snapshot.

The guard clause checks the inputs before any arithmetic happens. `math.isfinite(x)` rejects infinities and `NaN` for the start and every timestamp, because a single non-finite number would silently poison every difference. Then two ordering checks: `times[0] < start` rejects a first token that arrived before the request started, which means the clocks are inconsistent or the timestamps come from different runs; `any(b < a for a, b in zip(times, times[1:]))` rejects any timestamp that goes backwards, which means the list is not in arrival order.

Anything failing these checks raises `ValueError("invalid timestamps")` before a number is ever returned. The guard is the measurement's honesty: it refuses to compute a latency from timestamps that cannot describe a real run.

`if not times: return None, None, None` handles the empty run. No tokens means no first token, no gaps, and no throughput. Returning three `None` values is a deliberate choice: it says "nothing was measured" instead of inventing a zero. A zero TTFT would claim the first token arrived instantly, which is false — there was no first token at all. Section 5 returns to why this distinction matters for SLO accounting.

`elapsed = times[-1] - start` is the whole run in one subtraction: the last token's timestamp minus the request start. Here `times[-1]` is the last token and `start` is the request start. Every other number in the return value is built from this and the first timestamp.

The return line computes all three numbers at once. `times[0] - start` is the TTFT, the first token minus the start. The mean gap is `(times[-1] - times[0]) / (len(times) - 1)`: here `times[-1] - times[0]` is the span from the first token to the last, and `len(times) - 1` is the number of gaps between $n$ tokens.

That division is a shortcut worth understanding: the sum of all the gaps telescopes to the span from first to last token, so the mean gap is the span divided by the gap count, with no need to build the gap list. The `if len(times) > 1 else None` protects the single-token case, where `len(times) - 1` is zero and the division would fail.

The throughput is `len(times) / elapsed if elapsed > 0 else None`: here `len(times)` is the token count $n$ and `elapsed` is $T$, and the `else None` protects the zero-elapsed case, where the last token arrived at the very start instant and there is no time to divide by.

### Trying it with the worked cases

Run the cases from Section 3 through the function and check that the answers match your hand computation:

```python
assert latency(0, [0.5, 0.7, 1.0]) == (0.5, 0.25, 3.0)
assert latency(0, [0]) == (0, None, None)
assert latency(0, []) == (None, None, None)
```

These assertions are the contract, written as checks. If your implementation in [exercise.py](exercise.py) passes them, it agrees with the hand computation. Run them with `python scripts/check.py 98-stream-latency --exercise`.

### What this code is not

This is not a benchmark. It measures one run from a list of timestamps, and it says nothing about what the next run will do. It is not a server: it does not generate tokens, batch requests, or manage a queue. And it is not a percentile computation — the mean gap is one summary, and Section 6 shows why one summary is never enough. The function is a ruler. What you measure with it, and how many runs you measure, is the subject of the rest of the chapter.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A measurement that only works when the timestamps are clean is a demo. The interesting part of the design is the failure modes, because a production trace meets far more confusing timestamps than clean ones. There are five failure modes in this chapter, and one silent danger outside the code.

**Timestamps out of order.** A list like `[2, 1]` — a token at 2 seconds followed by a token at 1 second — raises `ValueError`. Time does not run backwards inside one run, so a backwards timestamp means the list is mis-sorted, the clocks disagree, or two runs were concatenated. The test in [test_lab.py](test_lab.py) checks exactly this: `latency(0, [2, 1])` must raise `ValueError`. The correct response is to fix the trace, not to sort the list silently: sorting would hide the evidence that something upstream is wrong.

**First token before the start.** A first token earlier than `start` raises `ValueError`. This happens when the start timestamp and the token timestamps come from different clocks — for example, the start was recorded on a wall clock and the tokens on a monotonic clock, or the start belongs to a different request. The guard catches it because the alternative is a negative TTFT, and a negative wait is nonsense dressed as a number.

**Non-finite timestamps.** An infinity or a `NaN` anywhere raises `ValueError`. A `NaN` timestamp usually means an upstream computation failed and nobody noticed. The guard exists so that a broken trace fails loudly at the measurement, instead of quietly producing a `NaN` throughput that then averages into a dashboard as if it were data.

**Empty and single-token runs.** These are not errors, and that is a deliberate design decision. An empty run returns `(None, None, None)` and a single-token run returns a real TTFT with a `None` mean gap. The danger is downstream: if your SLO accounting counts a `None` TTFT as zero, empty runs will look like instant successes. Count them separately. An empty response is a failure of a different kind — the system produced nothing — and averaging it in as a fast response is how dashboards lie.

**Zero elapsed time.** A token stamped exactly at the start instant gives `elapsed = 0`, and the throughput is `None`, not infinity. Dividing by zero would produce an infinite throughput, which would then dominate any average it touched. `None` is the honest answer: no time passed, so "tokens per second" has no meaning for this run.

> **Common mistake.** Computing throughput as tokens divided by TTFT. For the worked case, $3 / 0.5 = 6$ tokens per second looks impressive and is wrong: the user waited a full second, not half a second, so the true throughput is $3 / 1.0 = 3$ tokens per second. TTFT is the wait before the first word; throughput divides by the whole wait. Every time you see a throughput number that looks too good, check the denominator first.

**The silent danger: the wall clock.** The function trusts that the timestamps share one clock, and it cannot check that trust. If the start was recorded with a wall clock that jumped backwards by a daylight-saving correction mid-run, the differences are garbage and the function will happily return them. In production, record all timestamps on a monotonic clock, and record the wall-clock time separately if you need it for display. The measurement is only as honest as the clock behind it.

<a name="chapter-section-6"></a>

## 6. The hard question: what does the mean hide?

So far the mean gap has looked like a good summary. Now watch it lie. Take four tokens at $0.1$, $0.11$, $0.12$, and $5.0$ seconds, with the request starting at $0$. Here the first three tokens arrive almost instantly, and the fourth arrives nearly five seconds later. Run the function:

```python
latency(0, [0.1, 0.11, 0.12, 5.0])
# (0.1, 1.6333333333333335, 0.8)
```

The TTFT is $0.1$ seconds — an excellent first impression. The mean gap is about $1.63$ seconds. The throughput is $0.8$ tokens per second. Now look at the actual gaps: $0.01$, $0.01$, and $4.88$ seconds. The mean gap of $1.63$ seconds describes none of them. The median gap is $0.01$ seconds, which describes the typical gap but hides the stall completely. The user experience was three instant words, then a $4.88$-second freeze. Neither the mean nor the median says that. Only the list of gaps says that.

![Three word bubbles bunched at the left of a timeline, a long empty stretch with an orange THE STALL starburst, and one lonely bubble at the far right](../../docs/diagrams/textbook/98-the-stall.svg)
**Figure 98.3.** Three tokens arrive almost at once, then a 4.88 s freeze. The mean gap of 1.63 s describes none of the three real gaps (0.01, 0.01, 4.88 s).

The same trap appears across runs, not just inside one run. Take ten requests with TTFTs, in seconds, of $0.3$, $0.4$, $0.5$, $0.5$, $0.6$, $0.7$, $0.9$, $1.2$, $1.5$, and $2.0$. The mean is $0.86$ seconds. The median, by the nearest-rank method, is the 5th value in sorted order, $0.6$ seconds.

The 95th percentile, by the same method, is the 10th value, $2.0$ seconds. The maximum is $2.0$ seconds. Now ask which number describes the user experience. The mean says $0.86$ seconds, which no user actually waited: half the users waited $0.6$ seconds or less, and one user waited $2.0$ seconds.

The p50 of $0.6$ seconds describes the typical user. The p95 of $2.0$ seconds describes the unlucky user. An SLO written on the mean is an SLO that the unlucky user never sees enforced.

> **Key idea.** A mean is a summary, not a measurement. It compresses a distribution into one number, and the compression destroys exactly the information you need: how bad the bad cases are. Report the distribution — p50, p95, maximum — or report nothing and say so.

This is why the deep dive for this lesson asks for p50 and p95 TTFT, the ITL distribution, throughput, and SLO goodput as separate numbers. Goodput is the count that ties them together: the number of requests that met their SLOs per unit of time. With an SLO of TTFT at most $1$ second, seven of the ten requests above meet it — $0.3$, $0.4$, $0.5$, $0.5$, $0.6$, $0.7$, and $0.9$ — so the goodput is $7$ out of $10$, or 70 percent.

A system can raise its throughput while its goodput falls, if the extra requests are the ones that miss the SLO. Throughput counts work. Goodput counts work that was good enough.

<a name="chapter-section-7"></a>

## 7. From code to a timeline

The three numbers are not independent. They are tied together by one identity, and the identity is worth deriving, because it shows exactly which lever moves which number.

Start from the definitions. The elapsed time is the last token minus the start: $T = t_n - t_0$, where $t_n$ is the last token's timestamp, $t_0$ is the request start, and $n$ is the token count. Split that span into two pieces: from the start to the first token, and from the first token to the last.

The first piece is the TTFT: $F = t_1 - t_0$, where $t_1$ is the first token's timestamp. The second piece is the sum of the gaps: $\sum_{i=1}^{n-1} g_i = t_n - t_1$, where $g_i$ is the gap between token $i$ and token $i+1$ and the sum telescopes — every intermediate timestamp cancels. Adding the pieces:

$$T = F + \sum_{i=1}^{n-1} g_i$$

Here $T$ is the elapsed time, $F$ is the time to first token, $g_i$ is the $i$-th gap, and $n$ is the token count. The sum has $n - 1$ terms, and the mean gap is the sum divided by that count: $\bar{g} = \frac{1}{n-1} \sum_{i=1}^{n-1} g_i$, where $\bar{g}$ is the mean gap. Substituting gives the compact form:

$$T = F + (n - 1)\bar{g}$$

Here $T$ is the elapsed time, $F$ is the time to first token, $n$ is the token count, and $\bar{g}$ is the mean gap. Check it against the worked case: $F = 0.5$, $n = 3$, $\bar{g} = 0.25$, so $T = 0.5 + 2 \times 0.25 = 1.0$ seconds, which matches.

And throughput follows directly: $R = n / T$, where $R$ is the throughput, $n$ is the token count, and $T$ is the elapsed time. So $R = 3 / 1.0 = 3$ tokens per second, which also matches.

Read the identity as a story about levers. For a long response, $n$ is large, so the $(n-1)\bar{g}$ term dominates and the TTFT barely matters: a ten-token response at $\bar{g} = 0.1$ spends $0.9$ seconds in gaps against $0.1$ seconds of TTFT. For a short response, the TTFT dominates: a one-token response spends everything on $F$ and nothing on gaps. That is why short answers feel sensitive to TTFT and long answers feel sensitive to gap rhythm, and why a single latency number can never describe both.

The identity also shows what halving the TTFT buys. Take the worked case and cut $F$ from $0.5$ to $0.25$: $T = 0.25 + 0.5 = 0.75$ seconds, and $R = 3 / 0.75 = 4$ tokens per second. The throughput rose from $3$ to $4$, not to $6$, because the gaps did not change.

Anyone promising that a faster first token doubles throughput has forgotten the second term. And anyone promising that smoother gaps fix a slow first token has forgotten the first term. Both terms are always there, and the identity keeps them honest.

![A bar split into a short orange TTFT segment and a longer black gaps segment, the whole bar labeled elapsed time T, with T = F + (n - 1) x mean gap underneath](../../docs/diagrams/textbook/98-elapsed-bar.svg)
**Figure 98.4.** Elapsed time splits into TTFT plus the gaps: T = F + (n − 1) × mean gap. For the worked case, 1.0 = 0.5 + 2 × 0.25.

<a name="chapter-section-8"></a>

## 8. The mathematics of weighting

Everything so far has been about one request. Now step back and ask what happens when you average across requests, because the average across requests hides a weighting choice, and the choice changes the answer.

Take two requests. Request A produces 2 tokens with one gap of $0.1$ seconds. Request B produces 100 tokens with 99 gaps of $0.2$ seconds each. Here the gap values are $0.1$ for A and $0.2$ for B, and the gap counts are $1$ and $99$. There are two honest ways to average them, and they answer different questions.

The **token-weighted mean** pools every gap from every request and averages: $\bar{g}_{\text{tok}} = \frac{\sum g}{N}$, where $\sum g$ is the sum of all gaps and $N$ is the total gap count. Here that is $(0.1 + 99 \times 0.2) / 100 = (0.1 + 19.8) / 100 = 0.199$ seconds. Request B contributes 99 of the 100 gaps, so the answer is nearly B's gap. The token-weighted mean answers: "how long is the gap before a typical token?"

The **request mean** averages each request's mean gap, giving each request one vote: $\bar{g}_{\text{req}} = \frac{1}{M} \sum_{j=1}^{M} \bar{g}_j$, where $M$ is the number of requests and $\bar{g}_j$ is request $j$'s mean gap. Here that is $(0.1 + 0.2) / 2 = 0.15$ seconds. The request mean answers: "how long is the gap in a typical request?"

The two answers differ — $0.199$ against $0.15$ — and neither is wrong. They measure different things. A long response dominates the token-weighted mean, which is correct if you care about tokens, and invisible in the request mean, which is correct if you care about users. Report which one you computed, because a reader who assumes the other will conclude your numbers are wrong when they are merely different.

The same split applies to TTFT: a per-token average of TTFT is meaningless, because TTFT is a per-request quantity, but a per-request average of TTFT is exactly the right summary of blank-screen waits.

There is a second piece of standard queueing arithmetic that belongs here, because it connects latency to capacity. **Little's law** says $L = \lambda W$, where $L$ is the average number of requests in the system, $\lambda$ is the arrival rate in requests per second, and $W$ is the average time a request spends in the system in seconds.

This is a standard result from queueing theory, not a measurement from this chapter's code. Work it for numbers you can feel: if requests arrive at $\lambda = 2$ per second and each spends $W = 5$ seconds in the system, then on average $L = 2 \times 5 = 10$ requests are in flight at once.

If the system can only hold $10$ requests, it is exactly full at that arrival rate, and any faster arrivals must queue — which raises $W$, which raises TTFT. Little's law is the reason a latency problem and a capacity problem are often the same problem seen from two sides.

The capacity form is just as useful. With $C$ concurrent slots and a mean service time of $W$ seconds, the maximum sustainable throughput is $\lambda_{\max} = C / W$, where $C$ is the concurrency and $W$ is the mean service time. With $C = 10$ slots and $W = 5$ seconds, that is $10 / 5 = 2$ requests per second.

Push arrivals past that rate and the queue grows without bound, TTFT grows with it, and no amount of gap-smoothing will help. When TTFT rises with load, check the queue first and the model second.

<a name="chapter-section-9"></a>

## 9. The cost of batching

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what batching does to the two terms of the elapsed-time identity, because batching pulls them in opposite directions.

A bigger batch raises throughput: the system produces more tokens per second of wall-clock time, because the fixed costs of one forward pass are shared across more requests. But a bigger batch also raises TTFT: a request waits for the batch to fill, waits for the prefill of the requests ahead of it, and waits for its own prefill while the batch computes. The TTFT term grows while the gap term shrinks, and whether the user experience improves depends on which term dominates for that response length.

Consider a teaching example, with numbers chosen to illustrate the trade-off rather than measured from any server: a single request alone has TTFT $0.5$ seconds and mean gap $0.25$ seconds. Batched with seven others, suppose the TTFT rises to $1.2$ seconds while the mean gap falls to $0.1$ seconds, because the hardware is now shared efficiently.

For a 3-token response, the batched elapsed time is $1.2 + 2 \times 0.1 = 1.4$ seconds, worse than the unbatched $1.0$ seconds. For a 100-token response, the batched elapsed time is $1.2 + 99 \times 0.1 = 11.1$ seconds, better than the unbatched $0.5 + 99 \times 0.25 = 25.25$ seconds.

The same batching decision helps the long response and hurts the short one. There is no universally right batch size; there is only the response-length mix your users actually send, and the identity from Section 7 is how you decide.

Continuous batching, from Lesson 58, softens the trade-off by admitting new requests as soon as a slot frees, instead of waiting for a whole batch to finish. It does not remove the trade-off: admission still waits for a slot, and prefill still competes with decode. What it removes is the worst case, the request that waits for a full batch to drain before it even starts.

The measurement itself has a cost, and it is small but not zero. Storing one timestamp per token costs $O(n)$ memory for $n$ tokens, and computing the three numbers costs $O(n)$ time. For a million-token trace that is a million timestamps, which is why production systems aggregate per request — TTFT, mean gap, token count — and keep the raw timestamps only for sampled traces. Aggregate early, keep the raw data for a sample, and never let the measurement cost more than the thing it measures.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: one number that looks like a complete description — a mean gap, a throughput — turns out to hide a weighting choice or a trade-off, and the honest response is to report the split rather than the single number. That is what latency engineering is: not faster numbers, but numbers that say what they mean.

<a name="chapter-section-10"></a>

## 10. Batch, stream, buffer

Three delivery strategies sit on the same spectrum, and choosing between them is easier once you have seen the three numbers working. They differ in one thing: when the user sees anything.

**Full batch** waits for the whole response, then delivers it at once. Its TTFT equals its elapsed time, because the first token and the last token arrive together. It is simple, it is easy to test, and it wastes the user's waiting time: the user stares at a blank screen for the whole run. Use it when the response is short, when the client cannot render a stream, or when the answer must be validated as a whole before anyone sees it.

**Token streaming** delivers each token the moment it is produced. Its TTFT is the time to the first token, and its gaps are the true decode rhythm. It is the best user experience for long responses, and it is the hardest to get right: a stall mid-stream is visible, a malformed partial token is visible, and cancellation must stop the stream rather than leaving it running. Use it when the response is long and the user reads as it arrives.

**Sentence-buffered streaming** delivers text in sentence-sized chunks: it buffers tokens until a sentence boundary, then flushes. Its TTFT is the time to the first complete sentence, which is longer than token streaming's TTFT, but its visible rhythm is smoother, because intra-sentence stalls are hidden inside the buffer. It is the compromise most chat products actually ship: the user sees text quickly, but never sees a half-word or a mid-sentence freeze.

These three compose in practice: a system can stream tokens to its own client and buffer sentences for a downstream consumer, or batch short answers and stream long ones. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Stream when the user waits, batch when the user does not, and buffer when the user reads sentences rather than tokens. Measure all three numbers for each choice, on the same traces, before deciding.

The common failure is the reverse: streaming everything because streaming feels modern, including the two-second answers where the TTFT dominates and the stream buys nothing. A two-token answer delivered by token streaming has the same TTFT as the same answer delivered as a batch, and the extra machinery bought nothing but failure modes.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real users.

> **Misunderstanding 1 — "Throughput is tokens divided by TTFT."** No. Throughput divides by elapsed time, which includes the gaps. Dividing by TTFT inflates the number and hides the stalls. For the worked case, $3 / 0.5 = 6$ is the inflated number; $3 / 1.0 = 3$ is the true one.

> **Misunderstanding 2 — "The mean gap describes the experience."** No. The mean gap of $1.63$ seconds in Section 6 describes none of the three real gaps, and the median of $0.01$ seconds hides the four-second stall. Report the distribution: p50, p95, maximum.

> **Misunderstanding 3 — "A fast first token means a fast system."** No. A fast first token means a fast start. The rest of the response can still stall, and the user will remember the stall, not the start. TTFT is a promise; the gaps are whether it was kept.

> **Misunderstanding 4 — "Bigger batches are always better."** No. Bigger batches raise throughput and raise TTFT at the same time. For short responses the TTFT cost dominates, and the user experience gets worse. Batch size is a trade-off against the response-length mix, not a knob that only turns one way.

> **Misunderstanding 5 — "One latency number is enough."** No. TTFT, mean gap, and throughput answer different questions, and p50 and p95 answer different questions again. A dashboard with one latency number is a dashboard that cannot tell a slow start from a mid-stream stall from an overloaded queue.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of measuring a trace by hand before trusting a dashboard.

### Q1 · Beginner: measure an even stream

**Question.** A request starts at $0$ and five tokens arrive at $0.2$, $0.4$, $0.6$, $0.8$, and $1.0$ seconds. Compute the TTFT, the mean gap, and the throughput. Here the TTFT is the first token minus the start, the mean gap is the average of the gaps between successive tokens, and the throughput is the token count divided by the elapsed time.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The TTFT is $0.2 - 0 = 0.2$ seconds. The gaps are $0.2$, $0.2$, $0.2$, and $0.2$ seconds — four gaps of $0.2$ each — so the mean gap is $0.2$ seconds. The elapsed time is $1.0 - 0 = 1.0$ second, so the throughput is $5 / 1.0 = 5$ tokens per second. Check with the identity: $T = F + (n-1)\bar{g} = 0.2 + 4 \times 0.2 = 1.0$ seconds, which matches.

**Answer.** $(0.2, 0.2, 5.0)$.

**What this teaches.** An even stream is the easy case: every summary agrees, because there is no stall to hide. It is the baseline you compare ragged streams against. If your implementation returns anything else for this input, the implementation is wrong, not the arithmetic.

</details>

### Q2 · Calculation: the mean that lies

**Question.** Tokens arrive at $0.1$, $0.11$, $0.12$, and $5.0$ seconds, with the request starting at $0$. Compute the mean gap, the median gap, and the throughput. Which summary describes the user experience, and why?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The gaps are $0.11 - 0.1 = 0.01$, $0.12 - 0.11 = 0.01$, and $5.0 - 0.12 = 4.88$ seconds. The mean gap is $(0.01 + 0.01 + 4.88) / 3 = 4.9 / 3 \approx 1.63$ seconds. The median gap is the middle value of the sorted gaps, $0.01$ seconds. The elapsed time is $5.0$ seconds, so the throughput is $4 / 5.0 = 0.8$ tokens per second. Verify with code: `latency(0, [0.1, 0.11, 0.12, 5.0])` returns `(0.1, 1.6333333333333335, 0.8)`.

**Answer.** Mean gap about $1.63$ seconds, median gap $0.01$ seconds, throughput $0.8$ tokens per second. Neither summary describes the experience: the mean invents a gap nobody waited, and the median hides the $4.88$-second stall. The experience was three instant tokens, then a freeze, and only the gap list says that.

**What this teaches.** A single summary of a skewed distribution is a fiction. When the gaps vary by orders of magnitude, report the distribution — or at least the maximum gap alongside the mean — because the maximum is the stall the user remembers.

</details>

### Q3 · Coding: implement and test the measurement

**Question.** Implement `latency(start, times)` and add tests for the worked case, an empty run, a single token, and one invalid input.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): validate that all timestamps are finite and non-decreasing with the first not before the start, return `(None, None, None)` for an empty list, and otherwise return the TTFT, the mean gap or `None` for one token, and the throughput or `None` for zero elapsed time. The tests in [test_lab.py](test_lab.py) check the worked case, the single-token case, the empty case, and the out-of-order case. Add a test of your own for a first token before the start:

```python
def test_first_token_before_start(self):
    with self.assertRaises(ValueError):
        latency(1.0, [0.5, 0.7])
```

**What this teaches.** The guard clause is part of the contract, not decoration. A test that only checks correct values cannot catch an implementation that silently accepts impossible timestamps. Negative tests — tests that something *must* fail — are how you prove the guard works. And the `None` cases are tests too: asserting `latency(0, [0.3])[1] is None` proves the implementation distinguishes "undefined" from "zero".

</details>

### Q4 · Intermediate: design an SLO and its goodput

**Question.** Design a latency SLO for a chat product and the measurement that enforces it. Use the ten TTFT values $0.3$, $0.4$, $0.5$, $0.5$, $0.6$, $0.7$, $0.9$, $1.2$, $1.5$, and $2.0$ seconds. Here the TTFT values are one per request, in seconds.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Pick an SLO the user can feel: TTFT at most $1$ second, and p95 TTFT at most $1.5$ seconds. Count the requests meeting the TTFT bound: $0.3$, $0.4$, $0.5$, $0.5$, $0.6$, $0.7$, and $0.9$ — seven of ten, so the goodput is 70 percent. The p95 by the nearest-rank method is the 10th value, $2.0$ seconds, which breaches the $1.5$-second bound.

The mean is $0.86$ seconds, which passes everything and tells you nothing: it hides the three requests that missed. Report all three numbers — goodput, p95, mean — and let the SLO fail loudly on the p95.

**Reference design.** Measure per request, on a monotonic clock: TTFT, token count, mean gap, and maximum gap. Aggregate per minute: p50 and p95 TTFT, p95 maximum gap, and goodput, the fraction of requests meeting every bound. Alert on p95 and goodput, never on the mean alone. Keep raw timestamp traces for a sampled 1 percent of requests, so a breached SLO can be investigated gap by gap. Exclude empty runs from the latency aggregates and count them as failures in a separate counter, so they never look like instant successes.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that one batching mode is better than another, rather than merely different?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a set of traces: short, medium, and long responses, with TTFTs and gap sequences recorded from the same prompts. Run the same traces through two batching modes — for example, fixed batches of 8 against continuous batching — on identical hardware and identical prompts. For each mode and each trace, record TTFT, mean gap, maximum gap, elapsed time, throughput, and goodput against a fixed SLO.

Compare per trace length: the mode that wins on long responses may lose on short ones, and the identity $T = F + (n-1)\bar{g}$ predicts exactly where the crossover falls. Report the crossover response length alongside the aggregate numbers.

**Limits.** Frozen traces establish mechanism behavior, not production performance. Real traffic has variable arrival rates, variable prompt lengths, and queueing that frozen traces cannot reproduce. A mode that wins on frozen traces can lose under bursty arrivals, because queueing dominates TTFT when the system saturates. State these limits in the report, alongside the results, and do not present trace numbers as evidence about live traffic. Production requires load testing against service-level objectives, not just replay.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

The first token is a promise: TTFT measures the blank-screen wait, the gaps measure how the promise is kept, and throughput divides the token count by the whole elapsed time, never by the TTFT alone. The three numbers are tied by one identity, $T = F + (n-1)\bar{g}$, where $T$ is the elapsed time, $F$ is the time to first token, $n$ is the token count, and $\bar{g}$ is the mean gap, so a faster first token and smoother gaps are different levers with different payoffs.

A mean is a summary, not a measurement: the mean gap can invent a gap nobody waited, and only the distribution — p50, p95, maximum — shows the stall the user remembers. Averaging across requests hides a weighting choice, with the token-weighted mean at $0.199$ seconds against the request mean at $0.15$ seconds for the same two requests, so always say which one you computed.

Batching pulls the two terms of the identity in opposite directions, raising TTFT while shrinking gaps, which is why the same batch size helps long responses and hurts short ones. And a measurement is only as honest as its clock and its guard clause: non-decreasing timestamps on a monotonic clock, `None` for undefined quantities, and empty runs counted as failures, never as instant successes.

**Self-check.** Can you compute TTFT, mean gap, and throughput for a five-token trace without looking at the table? Can you explain why the mean gap of $1.63$ seconds describes none of the gaps in the burst example, and what you would report instead? Can you derive $T = F + (n-1)\bar{g}$ from the definitions, and use it to predict whether a batching change helps a 3-token response or a 100-token one?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 98-stream-latency --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into latency distributions, throughput, and SLO goodput. Lesson 99 turns timestamps into aligned evidence: when the audio, the video, and the event log disagree about when something happened, which one do you trust?
