# Production foundations: evaluation, reliability and security

[中文讲义](05-production.zh-CN.md)

## In this reading

- [Part 1: What this is and why it matters; Before the jargon: latency, throughput, percentiles, SLOs; Service model; Latency and throughput](05-production.md)
- [Part 2: SLOs and incident response; Evaluating stochastic systems; Threat model; Common failure modes; Practice](05-production-part-2.md)

> New to the prerequisites? Start with the plain-language companion page: [Production basics](../basics/production-basics.md). It explains latency, throughput, percentiles, and SLOs with no assumed background, then points back here.

## What this is and why it matters

"Production" means the system runs for real users, unsupervised, at real volume — and keeps running when models are slow, tools fail, users do something unexpected, or a deploy goes wrong. The first four chapters taught you to build an agent that works; this one teaches you to *know* whether it works, to keep it working, and to bound the damage when it does not.

Why this matters for you: interviews for MLE, Agent Engineer, and FDE roles probe exactly this layer. Anyone can demo an agent; the interview question is always some version of "it worked in your notebook — how do you know it works for a thousand users, what breaks first, and what happens when it breaks?" This chapter gives you the vocabulary and the arithmetic: percentiles instead of averages, error budgets instead of vibes, paired evals instead of "it looks better", and a threat model instead of "the model would never do that".

## Before the jargon: latency, throughput, percentiles, SLOs

**What are latency and throughput?** Latency is how long *one* request takes, e.g. 2 seconds from question to answer. Throughput is how many requests the system completes per second, e.g. 50 requests/second. They are different: a system can be fast per request but handle few at once (one worker, 2 s latency, 0.5 req/s), or slow per request but high-throughput (100 workers in parallel, 2 s latency, 50 req/s). Confusing the two is the most common capacity mistake.

**What is a percentile?** Sort all observed latencies from fastest to slowest. The p50 (median) is the middle value: half the requests were faster. The p95 is the value that 95% of requests were faster than — only 1 in 20 was slower. The p99 is the value only 1 in 100 exceeded. Averages hide the tail: a service with a 200 ms mean can still have a 5-second p99, and the p99 is what your unluckiest users actually experience. The worked example below computes p50/p95/p99 from a real 20-sample list.

**What is an SLO?** A service-level indicator (SLI) is a measurement, e.g. "fraction of requests that succeeded". A service-level objective (SLO) is a target on that measurement over a window, e.g. "99.9% of requests succeed over 30 days". The gap between 100% and the SLO is the *error budget*: how much failure you are allowed before you must stop shipping features and fix reliability. An SLO without a defined denominator ("which requests count?") and without consequences is a slogan, not an objective.

**What is an eval?** An evaluation is a fixed set of tasks with known-good answers (or known-good behavior), run against a fixed version of the system, producing numbers. It is the only thing standing between "I changed the prompt and it feels better" and "I changed the prompt and task success moved from 80% to 88% on 200 held-out tasks". The sample-size arithmetic below shows why small evals cannot support big claims.

## Service model

A request arrives at an API gateway, passes authentication and rate limits, and reaches a worker. The worker builds context, invokes a model, checks tool proposals and executes permitted operations. State, telemetry and audit records live outside the model. Long tasks may need a queue, persisted state and a status endpoint. Keep a single owner for irreversible side effects.

![the request path. The model proposes; the worker validates, authorizes, and executes. Telemetry is emitted by the worker, not by the model.](../diagrams/mermaid/foundations-05-production.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["Client request"] --> B["API gateway: auth + rate limit"]
    B --> C["Worker: build context"]
    C --> D["Model: propose next step"]
    D --> E{"Tool call?"}
    E -->|Yes| F["Validate + authorize + execute"]
    E -->|No| G["Final answer"]
    F --> C
    C --> H["Telemetry + audit log"]
    D --> H
    F --> H
```
</details>

*Figure 1: the request path. The model proposes; the worker validates, authorizes, and executes. Telemetry is emitted by the worker, not by the model.*

Three design rules follow from the diagram. First, *state lives outside the model*: the worker owns conversation state, checkpoints, and the outbox, so a crashed worker resumes instead of losing the task (Lessons [27-checkpoint](../../lessons/27-checkpoint/README.md), [28-outbox](../../lessons/28-outbox/README.md)). Second, *irreversible side effects have a single owner*: one code path executes a refund, with an idempotency key, so a retry cannot double-apply it. Third, *the gateway is the trust boundary*: authentication and rate limiting happen before any model call, because model calls are the expensive resource and unauthenticated callers must never be able to spend them (Lesson [31-rate-limit](../../lessons/31-rate-limit/README.md)).

![Production topology](../diagrams/production-topology.svg)
*Figure: production topology — one owner per irreversible side effect; telemetry and evals live outside the model.*

## Latency and throughput

Latency is elapsed time per request; throughput is completed requests per unit time. Percentiles describe the distribution rather than only its mean. A service can have acceptable mean latency but bad p95/p99 due to retries, queue buildup or slow dependencies. In a stable system, Little's Law `L = λ W` relates average in-system jobs L, arrival rate λ and average time W. If 10 requests/s spend 2 seconds in the system, about 20 requests are in flight on average (under the law's stability assumptions).

End-to-end latency for sequential spans approximately adds; parallel spans overlap, so summing them overstates wall-clock time. Track errors, duration, tool counts, token counts and queue time separately. Do not log raw secrets or sensitive conversations by default.

### Worked example: p50/p95/p99 from 20 latency samples

Twenty observed end-to-end latencies in milliseconds, already sorted:

`120, 135, 140, 150, 160, 175, 180, 190, 200, 210, 220, 235, 250, 270, 290, 310, 340, 380, 450, 1200`

Using the nearest-rank method (p-th percentile = the value at rank ceil(p/100 × n)):

- **Mean** = 5,605 / 20 = **280.25 ms**. The single 1,200 ms outlier pulls the mean well above the typical experience.
- **p50** = rank ceil(0.50 × 20) = 10th value = **210 ms**.
- **p95** = rank ceil(0.95 × 20) = 19th value = **450 ms**.
- **p99** = rank ceil(0.99 × 20) = 20th value = **1,200 ms**.

The story the mean hides: half of users wait ~210 ms, but 1 in 20 waits 450 ms and 1 in 100 waits 1,200 ms — nearly 6× the median. If you report only the mean (280 ms), you will conclude the service is fine while your slowest users experience a different product. Two cautions: with n = 20, p99 is just the maximum — a single sample — so never quote p99 from a small sample; and different tools define percentiles differently (nearest-rank vs linear interpolation), so state the method alongside the number.
![percentiles on 20 samples: mean 280.25 ms, p50 210 ms, p95 450 ms, p99 1,200 ms — the mean hides the tail.](../diagrams/mermaid/foundations-05-production-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["20 sorted latencies (ms)<br/>120 ... 450, 1200"] --> B["Mean = 5,605 / 20 = 280.25 ms<br/>one 1,200 ms outlier pulls it up"]
    A --> C["p50 = 10th value = 210 ms<br/>half of users wait about 210 ms"]
    A --> D["p95 = 19th value = 450 ms<br/>1 in 20 waits 450 ms"]
    A --> E["p99 = 20th value = 1,200 ms<br/>1 in 100 waits about 6x the median"]
    B --> F["Report only the mean and you<br/>conclude the service is fine<br/>while the slowest users get<br/>a different product"]
    E --> G["With n = 20, p99 is just the<br/>maximum: never quote p99<br/>from a small sample"]
    F --> G
```
</details>

*Figure 3: percentiles on 20 samples: mean 280.25 ms, p50 210 ms, p95 450 ms, p99 1,200 ms — the mean hides the tail.*


```python
import math

def percentile_nearest_rank(samples, p):
    ordered = sorted(samples)
    rank = math.ceil(p / 100 * len(ordered))
    return ordered[max(rank, 1) - 1]

lat = [120, 135, 140, 150, 160, 175, 180, 190, 200, 210,
       220, 235, 250, 270, 290, 310, 340, 380, 450, 1200]
print(sum(lat) / len(lat))              # 280.25 mean
print(percentile_nearest_rank(lat, 50))  # 210
print(percentile_nearest_rank(lat, 95))  # 450
print(percentile_nearest_rank(lat, 99))  # 1200
```

### Worked example: Little's Law and capacity

Little's Law: L = λ × W. Suppose requests arrive at λ = 50 requests/second and each spends on average W = 0.8 s in the system. Then L = 50 × 0.8 = **40 requests in flight on average**. If each worker handles one request at a time, you need at least 40 workers — and running at 100% utilization means any spike queues, so target ~70% utilization: 40 / 0.7 ≈ **58 workers**. The law assumes a stable system (arrivals ≈ completions over the window); during a traffic spike or a downstream outage, the queue grows without bound and the law's "average" stops describing reality — that is what backpressure, load shedding, and circuit breakers are for (Lesson [38-backpressure](../../lessons/38-backpressure/README.md)).

A second use: queue time is usually the hidden term. If model latency is 2 s but users experience 8 s end-to-end, the missing 6 s is queueing, retries, or a slow tool — find it with per-stage spans in traces (Lesson [15-observability](../../lessons/15-observability/README.md)) before buying a faster model.

### Worked example: reading a trace timeline

One request, spans in milliseconds (sequential unless marked parallel):

| Span | Duration | Notes |
|---|---|---|
| Gateway auth + rate limit | 8 ms | |
| Retrieval (BM25 + dense + rerank) | 241 ms | from Chapter 04's budget |
| Model TTFT | 400 ms | |
| Model generation, 500 tokens at 40 tok/s | 12,500 ms | dominates the total |
| Tool execution (parallel with nothing) | 320 ms | a second model call waits on it |
| **End-to-end** | **13,469 ms** | sum, because the spans are sequential |

Two readings: first, generation is 93% of the total — shaving 50 ms off retrieval is invisible to the user, while cutting output tokens or raising output speed is not. Second, if the tool call and a second retrieval had run in parallel instead of sequentially, the total would be the *maximum* of the two spans, not their sum — summing parallel spans overstates wall-clock time, which is why traces record parent/child relationships instead of flat durations.

---

[Foundations index](README.md) · [Next: Part 2](05-production-part-2.md) →
