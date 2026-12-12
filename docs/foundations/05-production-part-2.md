# Production foundations: evaluation, reliability and security (Part 2 of 2)

[中文讲义](05-production-part-2.zh-CN.md)

Part 2 of 2. [← Part 1](05-production.md) · [Foundations index](README.md)

## SLOs and incident response

A service-level indicator is a measurement, e.g. successful requests / eligible requests. An SLO sets a target and period, e.g. a hypothetical 99.9% success over 30 days. Define what counts as success and which requests are eligible before reporting. A latency SLO should include a percentile and threshold. Establish baselines before selecting thresholds; synthetic demonstrations do not establish service availability.

### Worked example: error budget for a 99.9% SLO over 30 days

30 days = 43,200 minutes. Allowed failure = 0.1% × 43,200 = **43.2 minutes of downtime** in the month. At 10 requests/second, the month carries 10 × 30 × 24 × 3,600 = **25,920,000 requests**, so the budget allows **25,920 failed requests**. Two implications: (1) a single 45-minute outage exhausts the entire month's budget — after that, the correct response is to freeze risky deploys, not to argue about the definition of downtime; (2) if the service burns errors at twice the budgeted rate, the budget is gone in 15 days, not 30 — track *burn rate*, not just the total. A latency SLO needs the same treatment: "p95 < 2 s over 30 days" means the 95th percentile computed over the whole window, not "p95 was fine on the days we looked".

When an agent fails, isolate model behavior, prompt/context, retrieval, tool schema, permissions, transport and state. Reproduce with a fixed trace fixture, make a minimal change, run a regression suite and stage the rollout. Roll back on predefined guardrail breaches. A useful incident template: what was the first failing span in the trace, what changed recently (prompt, model version, tool schema, index), can you reproduce it from the stored trace without calling the model, and what is the rollback trigger written down *before* the deploy — not decided mid-incident. Release gates that encode this (Lesson [35-release-gates](../../lessons/35-release-gates/README.md)) turn judgment calls into checks.

### Worked example: burn-rate alerting

The monthly budget allows 25,920 errors over 30 days, i.e. 864 per day, 36 per hour on average. Suppose the service records 144 errors in one hour — 4× the budgeted rate. At that rate the monthly budget lasts 30 / 4 = **7.5 days**. A common alerting rule: page a human when the burn rate exceeds 2× for 1 hour (budget gone in 15 days if sustained) and open a ticket at 1× sustained over 6 hours. The point of burn-rate alerts is that they fire on *rate*, days before the monthly total goes red — by the time the budget is exhausted, the chance to act is already gone.
![error budget for a 99.9% SLO over 30 days: 43.2 minutes of downtime, or 25,920 failed requests at 10 requests per second.](../diagrams/mermaid/foundations-05-production-part-2-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["SLO: 99.9% success over 30 days<br/>30 days = 43,200 minutes"] --> B["Allowed failure = 0.1% x 43,200<br/>= 43.2 minutes of downtime"]
    A --> C["At 10 requests per second:<br/>25,920,000 requests per month"]
    C --> D["Budget allows 25,920<br/>failed requests"]
    B --> E["One 45-minute outage exhausts<br/>the whole month's budget"]
    D --> F["Burning errors at 2x rate:<br/>budget gone in 15 days"]
    F --> G["Burn rate 4x: 144 errors per hour<br/>vs 36 budgeted, budget lasts<br/>7.5 days"]
    E --> H["After the budget is gone:<br/>freeze risky deploys<br/>alert on rate, not on the total"]
    G --> H
```
</details>

*Figure 1: error budget for a 99.9% SLO over 30 days: 43.2 minutes of downtime, or 25,920 failed requests at 10 requests per second.*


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
![distinguishing 80% from 90% success: n = 100 gives a +/-7.0 pp interval, and the test needs 196 tasks per variant.](../diagrams/mermaid/foundations-05-production-part-2-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Prompt change: success 80% to 90%<br/>is it real?"] --> B["n = 100 tasks: 95% CI is +/-7.0 pp<br/>intervals overlap: could be noise"]
    A --> C["n = 400 tasks: CI is +/-3.5 pp<br/>the two rates separate"]
    B --> D["Two-proportion test, 95% confidence<br/>80% power: n = 196 per variant<br/>about 400 tasks total"]
    D --> E["Below about 100 tasks, only huge<br/>differences (over 15 pp) are believable"]
    E --> F["Paired evals: same tasks, both variants<br/>removes task-difficulty variance<br/>needs fewer tasks"]
    F --> G["Always report the denominator<br/>and a confidence interval<br/>never a bare percentage"]
```
</details>

*Figure 2: distinguishing 80% from 90% success: n = 100 gives a +/-7.0 pp interval, and the test needs 196 tasks per variant.*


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
![threat model: assets, actors and three trust boundaries — gateway to worker, worker to model, worker to tools.](../diagrams/mermaid/foundations-05-production-part-2-3.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Assets: customer order data<br/>refund capability, model API key"] --> B["Actors: authenticated user<br/>model (untrusted proposer)<br/>tool outputs and documents (untrusted data)"]
    B --> C["Attacker plants text in a document<br/>or a product review"]
    C --> D["Trust boundaries"]
    D --> E["Gateway to worker: authenticated"]
    D --> F["Worker to model: model sees data<br/>but authorizes nothing"]
    D --> G["Worker to tools: scoped credential<br/>per tool, never a master key"]
    E --> H["Controls: allowlisted tools<br/>server-side argument validation<br/>approvals bound to actor, action,<br/>object, amount, expiry"]
    F --> H
    G --> H
```
</details>

*Figure 3: threat model: assets, actors and three trust boundaries — gateway to worker, worker to model, worker to tools.*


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

---

← [Previous: Part 1](05-production.md) · [Foundations index](README.md)
