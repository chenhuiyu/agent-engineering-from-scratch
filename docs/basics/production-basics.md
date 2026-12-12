# Production basics: latency, percentiles, SLOs, and evals

[中文版](production-basics.zh-CN.md) · [Back to the full chapter](../foundations/05-production.md)

This page is the on-ramp to [Production foundations](../foundations/05-production.md). No background assumed. Each concept gets one plain explanation and one tiny example.

## What does "production" mean?

The system runs for real users, without you watching, at real volume. A demo works once, for one person, with you in the room. Production works a thousand times a day, for strangers, while models are slow, tools fail, and someone deploys a bug at 5 pm on a Friday. This chapter is about knowing whether it works and bounding the damage when it does not.
![Production in one picture: trace, measure, set an SLO, eval](../diagrams/mermaid/basics-production-basics-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["Real users<br/>1000 requests a day"] --> B["Trace each request<br/>retrieval, model, tools"]
    B --> C["Measure latency<br/>percentiles, not mean"]
    C --> D["SLO and error budget<br/>99.9 percent over 30 days"]
    D --> E["Eval fixed tasks<br/>score the system"]
```
</details>


## What is latency?

How long one request takes, from question to answer. If a user asks a question at 10:00:00 and gets the answer at 10:00:02, latency is 2 seconds. Latency is a property of a single request; a system has as many latencies as it has requests, which is why we summarize them with percentiles instead of one number.

## What is throughput?

How many requests the system completes per second. A system that finishes 50 requests every second has a throughput of 50 requests/second. Latency and throughput are different: one worker taking 2 seconds per request gives 0.5 requests/second; one hundred such workers in parallel still take 2 seconds per request, but complete 50 requests/second. Buying a faster model improves latency; adding workers improves throughput.

## What is a percentile?

Sort all observed latencies from fastest to slowest, then read off a position.

- p50 (the median): half the requests were faster, half slower.
- p95: 95% were faster; only 1 in 20 was slower.
- p99: 99% were faster; only 1 in 100 was slower.

Tiny example with 20 latencies in milliseconds — `120, 135, 140, 150, 160, 175, 180, 190, 200, 210, 220, 235, 250, 270, 290, 310, 340, 380, 450, 1200` — the mean is 280 ms, but p50 is 210 ms, p95 is 450 ms, and p99 is 1,200 ms. The mean says "about 280 ms"; the percentiles say "half your users wait 210 ms and one in a hundred waits 1.2 seconds". Report percentiles, not just the mean.
![The mean hides the slow requests; percentiles show them](../diagrams/mermaid/basics-production-basics-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TB
    subgraph Wrong["Wrong: report the mean"]
        W["Mean 280 ms<br/>hides the slow 1 in 100"]
    end
    subgraph Right["Right: report percentiles"]
        R["p50 210 ms, p95 450 ms<br/>p99 1200 ms"]
    end
```
</details>


## What is Little's Law?

A relationship between three numbers in a stable system: L = λ × W, where L is the average number of requests in the system, λ is the arrival rate, and W is the average time each spends there. Example: 10 requests arrive per second and each spends 2 seconds in the system, so on average 20 requests are in flight. It is how you size workers: 50 requests/second × 0.8 seconds = 40 in flight, so you need at least 40 workers — more, once you leave headroom for spikes.
![Little's Law: arrival rate times time in system tells you how many workers you need](../diagrams/mermaid/basics-production-basics-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["Arrival rate<br/>50 requests per second"] --> B["Time in system<br/>0.8 seconds"]
    B --> C["In flight<br/>50 x 0.8 = 40"]
    C --> D["Need at least<br/>40 workers"]
    D --> E["Add headroom<br/>for spikes"]
```
</details>


## What are SLI, SLO, and error budget?

- An **SLI** (service-level indicator) is a measurement: "fraction of requests that succeeded".
- An **SLO** (service-level objective) is a target on that measurement over a window: "99.9% of requests succeed over 30 days".
- The **error budget** is the gap: 100% − 99.9% = 0.1% of requests may fail. Over 30 days (43,200 minutes) that is 43.2 minutes of downtime. Spend the budget and you stop shipping features until reliability recovers.

## What is an evaluation (eval)?

A fixed set of tasks with known-good answers, run against a fixed version of the system, producing numbers. "Task success rose from 80% to 88%" is an eval result; "it feels better" is not. Two rules: report the denominator (88% of *how many* tasks?), and never trust a small eval — distinguishing 80% from 90% success needs roughly 200 tasks per variant, not 20.

## What is a judge model?

A second model that scores the first model's answers — useful for open-ended tasks where the right answer is not a single string. It is a measurement instrument, not ground truth: it can prefer long answers, prefer the answer shown first, or share the first model's blind spots. Calibrate it against human labels before trusting its scores.

## What is a trace?

A record of one request's journey: the spans for retrieval, each model call, each tool call, each approval, with timings attached. When something goes wrong, the trace tells you *which step* failed instead of leaving you to guess. Traces are also what trace-level evals score — a correct final answer reached by an unauthorized tool call is still a failure.

## What is idempotency?

The property that doing an operation twice has the same effect as doing it once. A refund with an idempotency key can be safely retried: the second attempt sees the key and returns the original result instead of refunding again. Without it, every timeout becomes a potential double-charge. Retries without idempotency are a bug, not resilience.

## What is a threat model?

A short, explicit list: what are the assets (customer data, refund capability, API keys)? Who are the actors (the user, the model, an attacker who can plant text in a document)? Where are the trust boundaries? The single most important line in an agent threat model: the model proposes actions but authorizes nothing — authorization lives in your code, with the caller's identity attached.

## Where to go next

Read [Production foundations](../foundations/05-production.md) for the worked percentile, error-budget, sample-size, and cost-per-task examples, and the failure-mode catalog. Then try Lessons [13-harness](../../lessons/13-harness/README.md), [14-evaluation](../../lessons/14-evaluation/README.md), and [17-production](../../lessons/17-production/README.md).
