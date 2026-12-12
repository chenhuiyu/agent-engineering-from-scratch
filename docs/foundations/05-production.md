# Production foundations: evaluation, reliability and security

[中文讲义](05-production.zh-CN.md)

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

```mermaid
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

## SLOs and incident response

A service-level indicator is a measurement, e.g. successful requests / eligible requests. An SLO sets a target and period, e.g. a hypothetical 99.9% success over 30 days. Define what counts as success and which requests are eligible before reporting. A latency SLO should include a percentile and threshold. Establish baselines before selecting thresholds; synthetic demonstrations do not establish service availability.

### Worked example: error budget for a 99.9% SLO over 30 days

30 days = 43,200 minutes. Allowed failure = 0.1% × 43,200 = **43.2 minutes of downtime** in the month. At 10 requests/second, the month carries 10 × 30 × 24 × 3,600 = **25,920,000 requests**, so the budget allows **25,920 failed requests**. Two implications: (1) a single 45-minute outage exhausts the entire month's budget — after that, the correct response is to freeze risky deploys, not to argue about the definition of downtime; (2) if the service burns errors at twice the budgeted rate, the budget is gone in 15 days, not 30 — track *burn rate*, not just the total. A latency SLO needs the same treatment: "p95 < 2 s over 30 days" means the 95th percentile computed over the whole window, not "p95 was fine on the days we looked".

When an agent fails, isolate model behavior, prompt/context, retrieval, tool schema, permissions, transport and state. Reproduce with a fixed trace fixture, make a minimal change, run a regression suite and stage the rollout. Roll back on predefined guardrail breaches. A useful incident template: what was the first failing span in the trace, what changed recently (prompt, model version, tool schema, index), can you reproduce it from the stored trace without calling the model, and what is the rollback trigger written down *before* the deploy — not decided mid-incident. Release gates that encode this (Lesson [35-release-gates](../../lessons/35-release-gates/README.md)) turn judgment calls into checks.

### Worked example: burn-rate alerting

The monthly budget allows 25,920 errors over 30 days, i.e. 864 per day, 36 per hour on average. Suppose the service records 144 errors in one hour — 4× the budgeted rate. At that rate the monthly budget lasts 30 / 4 = **7.5 days**. A common alerting rule: page a human when the burn rate exceeds 2× for 1 hour (budget gone in 15 days if sustained) and open a ticket at 1× sustained over 6 hours. The point of burn-rate alerts is that they fire on *rate*, days before the monthly total goes red — by the time the budget is exhausted, the chance to act is already gone.

## Evaluating stochastic systems

Use deterministic tests for runtime contracts. For real-model quality, use representative labeled tasks, version prompts/models/data, record tool outcomes and repeat where needed. Report denominator, slices and uncertainty. A judge model can help assess open-ended answers, but calibrate against human labels and watch for position/style bias. Never infer safety from average task success.

| Check | Example |
|---|---|
| Task success | Correct order status for an authorized user |
| Tool correctness | Correct tool and validated arguments |
| Security | Cross-tenant access denied even if proposed by model |
| Reliability | A retry cannot double-apply a mutation |
| Latency | p95 end-to-end duration on a defined workload |
| Cost | Observed token usage times applicable rates |

### Worked example: how many trials to distinguish 80% from 90% success

You change the prompt; task success moves from 80% to 90% on your eval. Is that real? The standard error of a proportion near p = 0.85 is √(0.85 × 0.15 / n): at n = 100 tasks it is 0.0357, so a 95% confidence interval is ±7.0 percentage points — the intervals for 80% and 90% overlap almost completely, and the "improvement" could be noise. At n = 400 the interval is ±3.5 points, and the two rates separate. Formally, a two-proportion test with 95% confidence and 80% power needs n ≈ (1.96 + 0.84)² × (0.8×0.2 + 0.9×0.1) / (0.1)² = 7.84 × 0.25 / 0.01 ≈ **196 tasks per variant** — about 400 tasks total — to reliably detect a 10-point difference. Practical rules: (1) below ~100 tasks, only huge differences (>15 points) are believable; (2) use *paired* evals — run both variants on the same tasks — which removes task-difficulty variance and needs fewer tasks for the same power (Lesson [33-paired-evals](../../lessons/33-paired-evals/README.md)); (3) always report the denominator and a confidence interval, never a bare percentage.

```python
import math

def se_proportion(p, n):
    return math.sqrt(p * (1 - p) / n)

for n in (100, 200, 400):
    print(n, round(1.96 * se_proportion(0.85, n) * 100, 1), "pp half-width")

def sample_size_two_proportions(p1, p2, z_alpha=1.96, z_beta=0.84):
    return (z_alpha + z_beta) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2)) / (p1 - p2) ** 2

print(round(sample_size_two_proportions(0.8, 0.9)))  # 196 per variant
```

Judge models deserve the same skepticism as any other measurement: calibrate the judge against human labels on a sample (agreement rate, confusion by category), check for position bias (does it prefer the first answer?) and style bias (does it prefer longer, more confident answers?), and never let the judge be the same model that produced the answer without an independent check. Trace-level evals (Lesson [34-trace-evals](../../lessons/34-trace-evals/README.md)) score the intermediate steps — which tool was chosen, whether the approval was sought — not just the final text, because a correct final answer reached by an unauthorized tool call is still a failure.

### Worked example: cost per task

Three agent configurations answering the same support task (illustrative prices from Chapter 03: small $0.15/$0.60, medium $2/$8 per million tokens):

| Config | Model calls | Tokens in/out per task | Cost per task | 10,000 tasks/month |
|---|---|---|---|---|
| Small, 2 calls | 2 | 8,000 / 600 | $0.0016 | $16 |
| Medium, 4 calls | 4 | 24,000 / 2,000 | 4 × $0.0160 = $0.0640 | $640 |
| Medium + reranker + large final | 5 | 30,000 / 2,500 | $0.0640 + $0.1275 = $0.1915 | $1,915 |

Check the small row: 8,000 × 0.15/10⁶ = $0.0012 input plus 600 × 0.60/10⁶ = $0.00036 output, total $0.00156 ≈ $0.0016 per task. Check the last row: the large final call alone is 6,000 × 15/10⁶ + 500 × 75/10⁶ = $0.1275, on top of the four medium calls at $0.0640. The lesson is that *calls multiply cost*: the medium configuration costs 40× the small one per task ($0.0640 vs $0.0016) — far more than the ~13× per-token price ratio — because it also makes twice as many calls on 3× the tokens. A cost budget is therefore a budget on calls and context, not just on model choice (Lesson [32-budget](../../lessons/32-budget/README.md)). Report cost per *task*, not per call, and track it on the same dashboard as quality — a quality gain that triples cost per task is a product decision, not a free win.

## Threat model

Identify assets (credentials, customer data, side effects), actors and trust boundaries. The model is not a trusted authorization component. Treat remote documents, tool results and memory as untrusted data. Use allowlisted tools, argument validation, scoped credentials, output redaction, network restrictions and action-specific approvals. Exact approval binding alone is not a full solution; also require actor authentication, expiration and replay prevention. Fail closed when identity or policy is missing.

Work through the model concretely for a support agent. Assets: customer order data, refund capability, the model's API key. Actors: the authenticated user, the model (untrusted proposer), tool outputs and retrieved documents (untrusted data), an attacker who can plant text in a document or a product review. Trust boundaries: gateway ↔ worker (authenticated), worker ↔ model (the model sees data but authorizes nothing), worker ↔ tools (each tool gets a scoped credential, not a master key). The controls follow from the boundaries: allowlist the tools, validate every argument server-side, bind approvals to (actor, action, object, amount, expiry) so a captured approval cannot be replayed for a different refund, and redact secrets from logs. Lesson [16-security](../../lessons/16-security/README.md) builds the full model; Lesson [29-approval](../../lessons/29-approval/README.md) covers approval binding; Lesson [30-tenant-isolation](../../lessons/30-tenant-isolation/README.md) covers the cross-tenant case.

## Common failure modes

1. **p95 regression with no owner — "latency got worse, nobody knows why."**
   Symptom: p95 rises from 2 s to 6 s over a week; the mean barely moves. Root cause: a slow dependency (reranker, a tool) got slower, or retries multiplied calls; averages hid it. Detect: per-stage percentile dashboards, not just global means; annotate deploys on the latency chart. Fix: attribute the regression to a span before changing anything; set a per-stage latency budget with an alert; roll back the offending change (Lessons [15-observability](../../lessons/15-observability/README.md), [35-release-gates](../../lessons/35-release-gates/README.md)).
2. **Silent eval drift — the eval says 88%, production says 70%.**
   Symptom: evals stay green while user complaints rise. Root cause: the eval set froze months ago while real traffic shifted (new products, new phrasing), or the index changed without re-running evals. Detect: compare eval task distribution against live traffic; track a "production sample" eval scored weekly. Fix: refresh evals from recent anonymized traffic, version evals with prompts/models/data, and gate releases on the fresh set (Lessons [13-harness](../../lessons/13-harness/README.md), [14-evaluation](../../lessons/14-evaluation/README.md)).
3. **Judge-model bias — the judge loves the new prompt because it is longer.**
   Symptom: a verbosity increase "improves" judge scores while human ratings fall. Root cause: the judge rewards style (length, confidence, formatting) over correctness; position bias favors whichever answer is shown first. Detect: calibrate against human labels; swap answer order and check the verdict flips less than ~5% of the time; measure score vs answer length correlation. Fix: rubric-based judging with extracted claims checked against sources, human calibration sets, and paired presentation (Lesson [34-trace-evals](../../lessons/34-trace-evals/README.md)).
4. **Retry double-charge — one user request, two refunds.**
   Symptom: duplicate side effects after timeouts. Root cause: the client retried a timed-out request and the worker executed the mutation twice; no idempotency key. Detect: audit logs grouped by user intent showing duplicate mutations; reconciliation jobs. Fix: idempotency keys on every mutating tool, persisted before execution; outbox pattern so the intent is recorded exactly once (Lesson [28-outbox](../../lessons/28-outbox/README.md)); reconcile unknown outcomes instead of blindly retrying.
5. **Approval bypass via tool chaining — "the user approved step one, not step three."**
   Symptom: a low-risk approved action (read an order) chains into a high-risk one (refund it) without a second approval. Root cause: approval bound to the first tool call, not to each side effect; the model composed the chain. Detect: trace evals that score whether each mutation had its own approval (Lesson [34-trace-evals](../../lessons/34-trace-evals/README.md)); audit approvals vs executed actions. Fix: approve each irreversible action separately with its own binding (actor, action, object, amount, expiry); never let one approval cover a plan (Lesson [29-approval](../../lessons/29-approval/README.md)).
6. **Error-budget blindness — shipping features while the budget is already spent.**
   Symptom: the SLO is breached two weeks into the month, again. Root cause: nobody watches burn rate; deploys continue during an ongoing breach. Detect: burn-rate alerts (e.g. 2× budget consumption over 1 hour pages, 1× over 6 hours tickets). Fix: freeze non-essential deploys when the budget is exhausted; spend the freeze on reliability work; review the budget monthly (Lesson [17-production](../../lessons/17-production/README.md)).

## Practice

Draw a support-agent architecture and mark every trust boundary. Add a synthetic cross-tenant test, unknown tool test, budget exhaustion test and duplicate operation test. Define a rollout gate using a held-out task-success metric and a security regression suite. Build a table of what the toy capstone cannot guarantee before real deployment.

1. Reproduce the p50/p95/p99 example from the 20-sample list, then add five samples of 3,000 ms and report how the mean, p50, and p95 each move.
2. A service receives 120 requests/second with average in-system time 0.5 s. Use Little's Law to find in-flight requests, then size workers for 70% utilization.
3. For a 99.95% SLO over 30 days, compute the allowed downtime in minutes and the allowed failed requests at 20 requests/second.
4. You observe 82% success on 60 tasks vs 90% on 60 tasks. Use the sample-size arithmetic to explain why you cannot claim an improvement, and state how many tasks per variant you would need.
5. Build the cost-per-task table for your own agent: count calls, tokens, and dollars per task, then find the single biggest cost driver and one way to cut it.
6. Write a duplicate-operation test: time out a refund call, retry it, and prove the ledger shows exactly one refund.
7. Design a judge-calibration experiment: 50 answers, human labels, judge labels. Report agreement rate and check for length bias.
8. Draft a release gate: held-out task-success threshold, security regression suite, p95 latency ceiling, and error-budget condition — each with a rollback trigger.

Read [OWASP AI Agent Security](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html), [OpenTelemetry GenAI](https://github.com/open-telemetry/semantic-conventions-genai) and [Google SRE](https://sre.google/sre-book/table-of-contents/).
