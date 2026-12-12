# Production foundations: evaluation, reliability and security

[中文讲义](05-production.zh-CN.md)

## Service model

A request arrives at an API gateway, passes authentication and rate limits, and reaches a worker. The worker builds context, invokes a model, checks tool proposals and executes permitted operations. State, telemetry and audit records live outside the model. Long tasks may need a queue, persisted state and a status endpoint. Keep a single owner for irreversible side effects.

## Latency and throughput

Latency is elapsed time per request; throughput is completed requests per unit time. Percentiles describe the distribution rather than only its mean. A service can have acceptable mean latency but bad p95/p99 due to retries, queue buildup or slow dependencies. In a stable system, Little's Law `L = λ W` relates average in-system jobs L, arrival rate λ and average time W. If 10 requests/s spend 2 seconds in the system, about 20 requests are in flight on average (under the law's stability assumptions).

End-to-end latency for sequential spans approximately adds; parallel spans overlap, so summing them overstates wall-clock time. Track errors, duration, tool counts, token counts and queue time separately. Do not log raw secrets or sensitive conversations by default.

## SLOs and incident response

A service-level indicator is a measurement, e.g. successful requests / eligible requests. An SLO sets a target and period, e.g. a hypothetical 99.9% success over 30 days. Define what counts as success and which requests are eligible before reporting. A latency SLO should include a percentile and threshold. Establish baselines before selecting thresholds; synthetic demonstrations do not establish service availability.

When an agent fails, isolate model behavior, prompt/context, retrieval, tool schema, permissions, transport and state. Reproduce with a fixed trace fixture, make a minimal change, run a regression suite and stage the rollout. Roll back on predefined guardrail breaches.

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

## Threat model

Identify assets (credentials, customer data, side effects), actors and trust boundaries. The model is not a trusted authorization component. Treat remote documents, tool results and memory as untrusted data. Use allowlisted tools, argument validation, scoped credentials, output redaction, network restrictions and action-specific approvals. Exact approval binding alone is not a full solution; also require actor authentication, expiration and replay prevention. Fail closed when identity or policy is missing.

## Practice

Draw a support-agent architecture and mark every trust boundary. Add a synthetic cross-tenant test, unknown tool test, budget exhaustion test and duplicate operation test. Define a rollout gate using a held-out task-success metric and a security regression suite. Build a table of what the toy capstone cannot guarantee before real deployment.

Read [OWASP AI Agent Security](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html), [OpenTelemetry GenAI](https://github.com/open-telemetry/semantic-conventions-genai) and [Google SRE](https://sre.google/sre-book/table-of-contents/).
