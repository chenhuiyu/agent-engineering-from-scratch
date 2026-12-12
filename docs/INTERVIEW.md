# Interview and design drills

[English](INTERVIEW.md) · [中文](INTERVIEW.zh-CN.md)

## A. Coding

### 1. Why cursor instead of offset?

- Offset is unstable under concurrent inserts/deletes: rows shift and pages skip or repeat.
- A cursor pins a position in a server-defined order, usually an opaque token over `(sort_key, id)`.
- It lets the server snapshot or version the result set so traversal is repeatable.
- Detect cycles (same cursor twice) and enforce a page limit; never trust a client-supplied offset for writes.
- Lab: Lesson 02 `http-pagination`.

### 2. What does an HTTP timeout mean for a write?

- The outcome is unknown: the request may have executed, failed, or still be running.
- Never blindly retry a non-idempotent write; first reconcile by reading the resource or a status endpoint.
- Retry only with a stable idempotency key so a duplicate submission is a no-op server-side.
- Bound total time with a deadline, not per-attempt timeouts alone, and log the ambiguity for the operator.
- Labs: Lesson 03 `async-resilience`, Lesson 20 `retry`, Lesson 28 `outbox`.

### 3. How is structured output different from authorization?

- Structured output constrains the shape of a response (JSON schema); it says nothing about whether the action is allowed.
- Authorization is a business decision made by a trusted component with a verified identity and policy.
- Never let the model self-authorize: the tool layer checks the caller, the resource, and the action against an external policy.
- Schema validation catches malformed output; policy checks catch permitted-shape but forbidden actions.
- Labs: Lesson 05 `tool-calling`, Lesson 16 `security`.

### 4. How do you stop an agent loop?

- Hard limits: max steps, wall-clock deadline, and token/cost budget, checked before every iteration.
- Explicit terminal states: a `done` tool result, a final answer with no pending tool calls, or a declared failure.
- Detect stagnation: the same tool call with the same arguments repeated N times with no state change is a loop, not progress.
- On termination, return a partial result plus the trace of what was attempted, not a bare error.
- Lab: Lesson 06 `agent-loop`.

### 5. Why RRF rather than sum raw scores?

- BM25 scores and embedding cosine scores live on incompatible scales; adding them lets one retriever dominate arbitrarily.
- Reciprocal rank fusion uses only rank: `sum(1 / (k + rank))`, so each retriever contributes on the same footing.
- The constant `k` (often 60) dampens the advantage of a rank-1 hit versus rank-2.
- Trade-off: rank fusion discards score magnitude, so a large relevance gap inside one retriever is invisible.
- Lab: Lesson 23 `hybrid`.

### 6. How do you evaluate retrieval?

- Build a labeled set: queries with known relevant document IDs, covering the query types you actually serve.
- Report recall@k and nDCG@k, not just precision; retrieval failures are usually recall failures.
- Slice by query type, document age, and language, because aggregate metrics hide the failing slice.
- Separately check the final answer: a good retrieval set can still produce a bad answer, and vice versa.
- Labs: Lesson 09 `rag-retrieval`, Lesson 24 `retrieval-metrics`.

### 7. How do you handle stale memory?

- Every memory carries provenance (source, author), a version, and a timestamp; nothing is trusted without them.
- Expiry is explicit: TTLs per memory type, and re-validation against the source of truth on read for high-stakes facts.
- Conflicts resolve by recency plus authority, with the losing version kept, not deleted, so the merge is auditable.
- Deletion must propagate: remove the fact from the store, the index, and any cached context.
- Labs: Lesson 10 `memory`, Lesson 25 `memory-versioning`.

### 8. What belongs in a checkpoint?

- Task ID, run version, completed steps with their inputs and outputs, and produced artifacts.
- Retry state: attempt counts, the last error, and which external effects already happened.
- Enough context to resume without re-running completed work, but no secrets and no unbounded history.
- On restore, reconcile external effects first: a step marked done must be verified, not assumed.
- Lab: Lesson 27 `checkpoint`.

### 9. Can you guarantee exactly-once?

- No, not across a network boundary: a timeout leaves the outcome unknown, so delivery is at-least-once in practice.
- The honest contract is at-least-once delivery plus an idempotent consumer, keyed on a stable request ID.
- Define the transaction boundary explicitly: what is atomic, and what is reconciled afterward.
- External providers may not offer idempotency at all; then you dedupe on your side and accept a reconciliation window.
- Lab: Lesson 28 `outbox`.

### 10. How to prevent prompt injection?

- Treat model output and retrieved data as untrusted input, never as instructions.
- Enforce trust boundaries: tools check authorization independently of what the prompt claims.
- Constrain tool surface: least-privilege credentials, allow-listed actions, and approval gates for irreversible effects.
- Track data provenance so a quote from a web page cannot become a command to exfiltrate or pay.
- No prompt-only defense is sufficient; defense is layered and the guarantee is bounded.
- Lab: Lesson 16 `security`.

### 11. How to evaluate a stochastic agent?

- Fix the task set, the model, the temperature, and the seed where possible, then run each task N times.
- Report pass rate with a confidence interval; a single run of a stochastic system is anecdote, not evidence.
- Check intermediate state and traces, not just the final answer, so you can tell a lucky guess from a correct plan.
- Use paired comparisons (same tasks, two versions) and a held-out task set to avoid tuning to the benchmark.
- Labs: Lesson 14 `evaluation`, Lesson 33 `paired-evals`.

### 12. Write a minimal agent loop from scratch.

- Loop: prompt the model, parse its response, execute any tool calls, append results, repeat until done or a limit hits.
- Tool results must be appended as tool messages, not folded into the user message, or the model loses the call/response pairing.
- Validate the tool call against the schema before executing; a malformed call is an error the model can correct, not a crash.
- Keep a transcript budget: count tokens each iteration and compact or truncate before the context window fills.
- Test the loop with a fake model that returns canned tool calls, so loop logic is testable without an API.
- Lab: Lesson 06 `agent-loop`.

### 13. Implement a minimal MCP client call over JSON-RPC.

- Send a request object with `jsonrpc: "2.0"`, a unique `id`, a `method`, and `params`; the server must echo the same `id` in the response.
- Distinguish a result from an error: an error response carries `code` and `message`, and must never be parsed as a tool result.
- Notifications have no `id` and expect no response; requests must be matched to responses by `id`, not by arrival order.
- Handle the lifecycle: `initialize` handshake, capability negotiation, then `tools/list` and `tools/call`.
- Time out pending requests and fail them explicitly instead of leaving them dangling.
- Lab: Lesson 11 `mcp`.

### 14. How do you set timeouts and concurrency for async tool calls?

- Use a per-call timeout for the individual request and an overall deadline for the whole agent turn; the deadline wins.
- On timeout, cancel the underlying task and release its resources; a timed-out call that keeps running is a leak.
- Bound concurrency with a semaphore, not an unbounded task list, so one slow tool cannot spawn a thousand requests.
- Apply backpressure: when the queue is full, shed load or return a partial result rather than accepting unbounded work.
- Labs: Lesson 03 `async-resilience`, Lesson 38 `backpressure`.

### 15. Design a retry policy for a flaky model API.

- Retry only transient failures: 429, 5xx, network errors. Never retry a 400 or a deterministic content error.
- Use exponential backoff with jitter so a fleet of retrying clients does not synchronize into a thundering herd.
- Cap total attempts and total elapsed time; a retry budget per request prevents one call from consuming the whole deadline.
- Respect `Retry-After` headers, and treat a 429 as a signal to slow down globally, not just for that request.
- Log each attempt with its error class so retry storms are visible in metrics.
- Lab: Lesson 20 `retry`.

### 16. Make a tool call idempotent across retries and crashes.

- Derive the idempotency key from the request itself (task ID + step + arguments hash), not from a random UUID per attempt.
- The server stores the key with the result; a replay returns the stored result instead of re-executing.
- Model execution as a state machine (`pending` → `running` → `done`/`failed`) persisted before the side effect runs.
- On crash recovery, a `running` step is reconciled by querying the external system before deciding to re-run it.
- Keys expire after a defined window; document the window, because replay after expiry is a new execution.
- Lab: Lesson 28 `outbox`.

### 17. What do you instrument in a trace, and how do you propagate context?

- One span per model call, tool call, and retrieval step, with attributes: model, token counts, latency, tool name, and arguments hash.
- Propagate a trace ID and span ID through every hop, including async tasks and tool servers, so one request is one trace.
- Record inputs and outputs selectively: full prompts are useful but may contain PII, so sample or redact them.
- Errors attach to the span that failed, with the error class and retry count, so the failing hop is identifiable.
- Traces are for diagnosis; metrics and evals are for judging quality. Do not confuse the two.
- Lab: Lesson 15 `observability`.

### 18. How do chunk size and overlap affect BM25 retrieval?

- BM25 scores a chunk on term frequency and length normalization, so a long chunk dilutes a single matching term.
- Small chunks give precise hits but lose the surrounding context the answer needs; large chunks keep context but add noise.
- Overlap preserves sentences split at boundaries; too much overlap inflates the index and returns near-duplicate chunks.
- Tune chunk size against recall@k on labeled queries, not by intuition, and re-tune after any corpus change.
- Labs: Lesson 21 `chunking`, Lesson 22 `bm25`.

### 19. How do you compact a long conversation without losing what matters?

- Summarize in stages: compress the oldest turns into a structured summary (decisions, facts, open items), keep recent turns verbatim.
- Preserve facts the agent will act on later: user constraints, confirmed values, and pending tool effects, as explicit fields, not prose.
- Version the summary and keep the raw transcript retrievable, so a bad compaction is diagnosable.
- Measure compaction quality: run the same downstream tasks before and after compaction and compare pass rates.
- Lab: Lesson 26 `compaction`.

### 20. How do you stream a model response that includes tool calls?

- Parse the SSE stream incrementally: accumulate text deltas, and accumulate partial tool-call arguments until the call is complete.
- Never execute a tool call from a partial argument JSON; wait for the finish reason that marks the call complete.
- Stream text to the user as it arrives, but hold tool execution until the full call is assembled and schema-validated.
- Report time-to-first-token separately from total latency; a fast first token can mask a slow tool round-trip.
- On stream interruption, discard the partial turn and retry from the last committed state, not from a half-parsed call.
- Lab: Lesson 19 `streaming`.

## B. System design

### 21. When should you avoid agents?

- Fixed, predictable paths belong in a deterministic workflow: cheaper, faster, testable, and auditable.
- Compare the agent against the workflow on accuracy, cost, and latency with the same eval set before choosing.
- Use an agent only where the input space is open-ended and the plan cannot be enumerated in advance.
- A hybrid is common: a workflow skeleton with an agent handling one genuinely variable step.
- Lab: Lesson 07 `workflows-planning`.

### 22. Design a customer-service agent.

- Start from the support taxonomy: which intents are automatable, which need a human, and the policy for each.
- Read tools hit the order/CRM system with the authenticated customer identity; write tools (refund, cancel) require approval and an audit log.
- Ground every answer in retrieved policy and account data; a refusal must cite the policy clause it relies on.
- Escalation is a first-class path: warm handoff with full context, not a dead end.
- Evaluate on resolved-rate, escalation quality, and policy violations, sliced by intent.
- Labs: Lesson 06 `agent-loop`, Lesson 29 `approval`.

### 23. Design a deep-research agent.

- Decompose the question into sub-questions, plan the search order, and track which sub-questions are answered.
- Retrieval is multi-round: search, read, note gaps, search again; each round is budgeted in time and tool calls.
- Synthesize with citations to the sources actually read, and flag claims that rest on a single weak source.
- Guard against drift: the plan is revisited when evidence contradicts the initial framing.
- Evaluate on answer completeness, citation precision, and hallucination rate against a gold set.
- Labs: Lesson 07 `workflows-planning`, Lesson 09 `rag-retrieval`, Lesson 37 `grounding`.

### 24. Design a production agent platform.

- Separate the control plane (deployments, configs, routing, quotas) from the data plane (agent runs, tool calls, traces).
- Version everything: prompts, tools, models, and policies, so any run is reproducible from its config.
- Multi-tenancy from the start: identity, quotas, and data isolation are platform concerns, not per-agent hacks.
- Provide shared services once: eval harness, tracing, secrets, rate limiting, and cost accounting.
- Roll out with canary deployments and a kill switch per agent; a bad prompt is a production incident.
- Labs: Lesson 17 `production`, Lesson 30 `tenant-isolation`, Lesson 35 `release-gates`.

### 25. Design an MCP server.

- Expose tools with a strict schema: name, description, input schema, and declared side effects.
- Authenticate every caller and authorize per tool, per resource; the server never trusts the client's claims about identity.
- Validate arguments server-side, return typed errors, and make read tools safe to call repeatedly.
- Keep the server stateless where possible; session state lives in the caller's checkpoint, not in server memory.
- Log every call with caller identity and arguments hash for audit and debugging.
- Lab: Lesson 11 `mcp`.

### 26. Design a memory system for a long-lived agent.

- Split memory by lifetime: working context (this session), episodic memory (past sessions), and semantic memory (stable facts).
- Writes go through extraction and verification: a fact is stored with its source, confidence, and timestamp, not as raw text.
- Reads are retrieval: query by recency, relevance, and importance, then re-rank, so the agent sees the few memories that matter.
- Stale or contradicted memories are superseded, not silently overwritten; the history stays queryable.
- Privacy is built in: per-user isolation, deletion on request, and no cross-user leakage through shared indexes.
- Labs: Lesson 10 `memory`, Lesson 25 `memory-versioning`, Lesson 26 `compaction`.

### 27. Design a multi-agent research team.

- Assign roles with clear contracts: a planner, researchers, a critic, and a synthesizer, each with its own tools and context.
- Communication is structured messages with explicit handoffs, not a shared free-text channel that drifts.
- The critic's job is to challenge claims and check citations; without it the team converges on confident errors.
- Bound the interaction: max rounds, a convergence criterion, and a fallback to a single-agent answer if the team stalls.
- Evaluate the team against a single agent on the same tasks; coordination cost must be paid for by better answers.
- Lab: Lesson 12 `multi-agent`.

### 28. Design an eval harness for agents.

- Tasks are fixed, versioned, and runnable without human intervention; each task has a deterministic checker or a rubric.
- Run the agent end-to-end and score the trace, not just the final answer: did it use the right tools, in the right order, with the right arguments?
- Separate the eval set from the dev set; tuning on the eval set is cheating yourself.
- Store every run: config, trace, score, and cost, so regressions are attributable to a specific change.
- Report with confidence intervals and per-task slices; an aggregate pass rate hides the failing category.
- Labs: Lesson 13 `harness`, Lesson 14 `evaluation`, Lesson 33 `paired-evals`, Lesson 34 `trace-evals`.

### 29. Design a durable workflow engine.

- Steps are persisted before they run; on crash, the engine resumes from the last committed step, not from the start.
- External effects go through an outbox: record the intent, then deliver it, then mark it done, so nothing is lost or double-sent.
- Human approvals are first-class steps with timeouts and escalation, not ad-hoc pauses.
- Long workflows need heartbeats, progress reporting, and a way to cancel or re-run a single step.
- Version workflows: an in-flight run keeps its old definition while new runs use the new one.
- Labs: Lesson 07 `workflows-planning`, Lesson 27 `checkpoint`, Lesson 28 `outbox`, Lesson 29 `approval`.

### 30. Design a voice agent.

- Pipeline: speech-to-text, agent turn, text-to-speech, with streaming at every stage to keep latency under a few seconds.
- Interruptions are normal: barge-in detection stops generation and re-plans from the interrupted turn.
- The agent must handle disfluencies, partial sentences, and corrections without asking the user to repeat everything.
- State is durable across call drops: a reconnect resumes the conversation, not restarts it.
- Evaluate on task completion and latency, not on transcript quality alone; measure in real calls, not in text simulation.
- Lab: Lesson 19 `streaming`.

### 31. Design a coding agent.

- Give it a sandbox: a real repository, a test runner, and a file-editing tool with a diff review step before any write lands.
- The loop is edit → run tests → read failures → edit again, with a bounded number of iterations and a clear stop.
- Context is the bottleneck: retrieve relevant files and symbols instead of dumping the whole repo into the prompt.
- Every change is verifiable: the agent's claim of "fixed" is checked by running the tests, not by reading its summary.
- Safety: no network access by default, no credentials in the sandbox, and a human reviews diffs before merge.
- Lab: Lesson 06 `agent-loop`.

### 32. Design a retrieval system at scale.

- Index in two tiers: a fast approximate index for the full corpus and a precise re-ranker over the top candidates.
- Shard by tenant or domain so one tenant's growth does not degrade another's latency, and so deletion is a shard operation.
- Keep the index fresh with incremental updates; a stale index is a silent recall regression.
- Cache hot queries and precompute embeddings for stable documents, but invalidate on document change.
- Measure recall@k and p99 latency per shard and per query type; scale is a per-slice problem.
- Labs: Lesson 09 `rag-retrieval`, Lesson 22 `bm25`, Lesson 23 `hybrid`, Lesson 24 `retrieval-metrics`.

### 33. Design a guardrail and red-team setup.

- Guardrails run at three points: input (prompt injection, PII), tool calls (authorization, argument validation), and output (policy, hallucination checks).
- Red-teaming is continuous, not a launch gate: a fixed adversarial set plus new attacks discovered from production traffic.
- Every guardrail decision is logged with the rule and the input, so false positives are measurable and fixable.
- Fail closed for irreversible actions and fail open with a warning for read-only ones; the failure mode is a design choice.
- Measure both attack success rate and false-positive rate; a guardrail that blocks legitimate users is a bug.
- Lab: Lesson 16 `security`.

### 34. How do you reduce cost without degrading quality?

- Measure the baseline first: cost per task, token mix, and which steps dominate spend.
- Route by difficulty: a cheap model for easy tasks, a strong model for hard ones, with a calibrated difficulty classifier.
- Cache aggressively: prompt caching for stable prefixes, semantic caching for repeated questions, and result caching for deterministic tools.
- Shrink context: retrieve fewer, better chunks and compact history, since context tokens are the recurring cost.
- Find the Pareto frontier: plot quality against cost per task and pick the point that meets the quality floor at the lowest cost.
- Never trade away a safety check to save money; the cost of a policy violation dwarfs the token saving.
- Labs: Lesson 32 `budget`, Lesson 36 `model-routing`.

### 35. Design a multi-tenant support agent.

- Discovery: tenant identity comes from the authenticated session, never from a model-generated value or a user-supplied string.
- Isolation: every read and write is scoped by tenant ID at the data layer, with tests that prove cross-tenant reads fail.
- Tools enforce ACLs: an agent can only act on resources the tenant owns, and approvals are per-tenant.
- State, traces, and evals are partitioned by tenant, so one tenant's data never leaks into another's evaluation or logs.
- Define SLOs per tenant and a rollback plan per tenant; a bad rollout for one tenant is not a global outage.
- Lab: Lesson 30 `tenant-isolation`.

### 36. Design release gates for an agent.

- Gate on evals: the new version must beat or match the old version on the held-out set, with a significance check, not a raw comparison.
- Gate on safety: the red-team set must pass, and any new failure blocks the release regardless of quality gains.
- Gate on cost and latency: a version that doubles p95 or cost per task needs explicit sign-off.
- Roll out in stages: internal users, a small tenant cohort, then full traffic, with automatic rollback on SLO breach.
- Every release records its config hash so a regression is attributable and reversible.
- Lab: Lesson 35 `release-gates`.

### 37. Design an observability pipeline for agents.

- Three signals, one trace ID: logs (what happened), metrics (how often, how slow), and traces (which hop caused it).
- Metrics that matter: task success rate, tool error rate, token and cost per task, latency percentiles, and guardrail trigger rate.
- Sample traces aggressively but keep all error traces; a 1% sample of successes is enough, a missing error trace is not.
- Alert on user-visible symptoms (success rate, p95), not on raw model errors, and attach the failing traces to the alert.
- Dashboards are per-agent and per-tenant; a global average hides the tenant that is broken.
- Labs: Lesson 15 `observability`, Lesson 34 `trace-evals`.

### 38. Design human-in-the-loop approval.

- Approval is requested with the full context: the proposed action, its arguments, the evidence, and the risk.
- The approver sees a diff, not a summary: exactly what will change, in which system, for whom.
- Timeouts are explicit: if nobody approves, the run pauses or escalates, it does not silently proceed or silently die.
- Every decision is recorded with who approved, when, and what they saw, so it is auditable.
- Keep the approval queue small: approve by risk class, and auto-approve low-risk actions that have a clean eval record.
- Lab: Lesson 29 `approval`.

### 39. Design a system for long-running agent jobs.

- The job is a durable record: status, progress, partial results, and a resume point, visible to the user at any time.
- Work runs asynchronously; the user gets a notification on completion, not a blocked connection.
- Progress is reported in meaningful units (sub-tasks done, documents read), not in raw step counts.
- Cancellation and timeout are first-class: a cancelled job stops its tool calls and releases its resources.
- On failure, the job is retryable from its last checkpoint, and the failure reason is surfaced with the trace.
- Labs: Lesson 27 `checkpoint`, Lesson 29 `approval`.

### 40. Design a knowledge agent personalized to one user.

- Personalization comes from the user's own documents and history, retrieved at query time, not from fine-tuning on their data.
- The agent must know what it does not know about the user and ask, rather than inventing a preference.
- Preferences change: store them versioned with timestamps, and let the user inspect and delete them.
- Separate the user's private context from shared knowledge; private facts never enter a shared index or a training set.
- Evaluate with the user's own questions, judged by the user, not by a generic benchmark.
- Labs: Lesson 10 `memory`, Lesson 25 `memory-versioning`.

## C. Troubleshooting

### 41. p95 doubled after a prompt change. What broke, and how do you find it?

- Compare traces before and after the change: which span grew, model latency, token count, or tool round-trips?
- A longer prompt increases time-to-first-token and per-token cost; a vaguer prompt can cause extra tool calls or retries.
- Check the cohort: did the change affect all requests or only a slice (long conversations, one tenant, one model)?
- Check the deployment: was the prompt change the only change, or did a model version or config ship with it?
- Reproduce with the old prompt on the same inputs; if p95 recovers, the prompt is the cause, not the infrastructure.

### 42. The agent loops calling the same tool 40 times. What broke, and how do you find it?

- Read the trace: are the arguments identical each time, or is the model slightly varying them?
- Identical arguments with identical results means the loop has no progress signal: the agent cannot tell the call succeeded.
- Check the tool result format: an ambiguous or empty result gives the model nothing to act on, so it retries.
- Check the stop condition: max steps, repeated-call detection, and stagnation detection should have fired earlier.
- Fix by making the tool result explicit (what changed, what is still missing) and by enforcing a repeated-call limit.

### 43. Retrieval recall dropped after a re-chunk. What broke, and how do you find it?

- Run the labeled retrieval set before and after: which queries lost their relevant documents?
- Check chunk boundaries: a key passage may now be split across two chunks, so neither chunk scores well.
- Check chunk size: smaller chunks dilute BM25 term frequency; larger chunks bury the answer in noise.
- Check the index: was the old index fully replaced, or are stale and new chunks mixed?
- Re-tune chunk size and overlap against recall@k, and keep the old index until the new one beats it on the eval set.

### 44. A user saw another tenant's order. What broke, and how do you find it?

- Stop and contain first: this is a data-leak incident, not a debugging exercise.
- Trace the exact request: which tenant ID was in the session, and which tenant ID was used in the query?
- Check whether the tenant filter was applied at the data layer or only in the prompt; a prompt-level filter is not a control.
- Check the tool: did it accept a tenant or order ID from the model instead of from the authenticated session?
- Add a regression test that attempts a cross-tenant read and proves it fails, and audit logs for other occurrences.

### 45. Evals pass locally but fail in CI. What broke, and how do you find it?

- Diff the environments: model version, temperature, prompt files, tool versions, and environment variables.
- Check for nondeterminism: a stochastic agent can pass locally by luck and fail in CI by luck; run N times in both places.
- Check for hidden state: a local cache, a warm index, or a seeded database that CI does not have.
- Check for time and network differences: CI may hit rate limits or slower endpoints that change timeout behavior.
- Pin every dependency and seed, and make CI the source of truth; a local-only pass is not a pass.

### 46. The agent's answers got worse after compaction. What broke, and how do you find it?

- Compare the summary against the raw transcript: which facts the agent later needed were dropped or distorted?
- Check whether the summary preserved actionable state (constraints, confirmed values, pending effects) or only narrative.
- Check the compaction trigger: did it fire too early, compressing turns the agent still needed verbatim?
- Run the same downstream tasks on the uncompacted and compacted transcripts and compare pass rates.
- Fix by structuring the summary (decisions, facts, open items) and by keeping recent turns verbatim longer.

### 47. Tool calls succeed but state never advances. What broke, and how do you find it?

- Check whether the tool result is actually being appended to the transcript, and in the right message role.
- Check the write path: the tool may return success while the database write failed or was rolled back silently.
- Check idempotency: a replayed key may be returning a cached success without re-executing the effect.
- Check the state machine: the step may be marked done before the side effect commits, so a crash loses it.
- Add an end-to-end check: after each write tool, read the state back and confirm it changed before continuing.

### 48. Cost tripled with no traffic change. What broke, and how do you find it?

- Break down cost per task by model, token type, and step; the spike is usually in one place.
- Check for a context blow-up: longer histories, more retrieved chunks, or a prompt that grew in a recent change.
- Check for retries and loops: a higher error rate or a looping agent multiplies calls per task.
- Check for a routing change: traffic may have shifted from the cheap model to the strong model.
- Check for a cache regression: a cache key change or a disabled cache turns hits into full-price calls.

### 49. The model keeps calling a deprecated tool. What broke, and how do you find it?

- Check the tool list the model actually receives: the deprecated tool may still be registered or described in the system prompt.
- Check the description: if the old tool's description matches the task better than the new one's, the model will prefer it.
- Check for cached prompts or stale tool definitions in a deployed config.
- Remove the tool from the registry, not just from the docs; a tool the model can see is a tool the model can call.
- If a migration window is needed, make the old tool return an error directing to the new one.

### 50. Intermittent 500s only on long conversations. What broke, and how do you find it?

- Correlate failures with context size: long conversations approach token limits, timeouts, or payload size caps.
- Check the failing hop in the trace: is it the model call, a tool call, or the response serialization?
- Check for unbounded growth: history appended without compaction, tool results accumulated without truncation.
- Check for a timeout that only long turns exceed: total turn latency grows with context, so a fixed timeout starts failing.
- Reproduce with a synthetic long transcript and bisect the length at which failures start.

## D. FDE-style scenarios

### 51. A client wants the agent to "just handle refunds" with no policy doc. How do you scope it?

- Do not build on a verbal policy: extract the rules from past refund decisions, tickets, and the support team before writing code.
- Define the boundary in writing: which refunds are auto-approved, which need a human, and the maximum amount.
- Start with a read-only pilot: the agent drafts the decision and a human approves it, so the policy is learned from real cases.
- Make the missing policy a deliverable: a one-page decision table the client signs off on is part of the engagement.
- If the client will not define the policy, the scope is a policy-discovery phase, not a build.

### 52. A client insists on 100% accuracy. How do you respond?

- State plainly that no agent, human or model, achieves 100% on open-ended work; the honest target is a measured error rate.
- Reframe the requirement: which errors are unacceptable (wrong refund, wrong data disclosed) and which are tolerable (a clumsy sentence)?
- Propose a design that matches the risk: human approval for irreversible actions, verification steps, and evals that measure the error rate.
- Put the number in the contract as an SLO with a measurement method, not as a guarantee.
- If the client cannot accept any error, the scope is a human-in-the-loop tool, not an autonomous agent.

### 53. A client wants the agent to act on email instructions. What do you do?

- Treat email as untrusted input: anyone can send an email, and forwarding chains make the author ambiguous.
- Require authentication: the instruction must come from a verified sender, through a channel tied to the client's identity.
- Scope the actions: read-only operations first, and irreversible actions only with an explicit approval step.
- Log the source email, the sender, and the exact instruction for every action taken, so any dispute is traceable.
- Offer the safer alternative: an approved instruction queue or a dashboard where the client reviews and confirms.

### 54. Scope a 2-week pilot with unclear success criteria.

- Refuse to start without a written definition of done, even if it is one paragraph: what the pilot must prove and how it is measured.
- Pick one narrow workflow and one user group; a pilot that tries to prove everything proves nothing.
- Define the baseline: how the work is done today, and what improvement would justify continuing.
- Agree on the decision point: who decides go/no-go, on which date, using which numbers.
- Instrument from day one so the decision is made from data, not from impressions at the final meeting.

### 55. Explain to a non-technical stakeholder why the agent refused a request.

- Lead with the outcome, not the mechanism: what the user asked for, what the agent did, and why that was the right call.
- Name the rule in plain language: "company policy allows refunds within 30 days; this order is 45 days old."
- Show the evidence: the policy clause and the order details the agent relied on.
- Offer the next step: who can override it, and how the user reaches them.
- Never blame the model or hide behind "the AI decided"; the refusal is a product decision with an owner.

### 56. A client asks to connect the agent to a legacy system with no API. How do you proceed?

- First map what actually exists: database access, file exports, a UI, or batch jobs, and who owns each.
- Prefer the least fragile integration: a read replica or scheduled export over screen-scraping or RPA.
- For writes, require a sanctioned path: a stored procedure, a queue, or a human confirmation step, not direct table writes.
- Price the risk honestly: undocumented integrations break silently, so the quote includes monitoring and a fallback.
- If no reliable path exists, say so and scope the pilot to the systems that do have one.

### 57. Data-privacy constraints block the obvious design. How do you adapt?

- Restate the constraint precisely: which data cannot leave which boundary, and under which regulation or policy.
- Redesign around it: process sensitive data in-region, redact before sending to the model, or use a smaller model on-prem.
- Separate identifiers from content: the agent can reason over de-identified records and re-identify only at the final step.
- Document the residual risk and the controls, and get the client's data owner to sign off, not just the project sponsor.
- If the constraint makes the use case infeasible, say so early rather than building a design that cannot ship.

### 58. The client wants real-time answers on a 30-second-latency pipeline. How do you handle it?

- Show the latency budget honestly: where the 30 seconds go, and which stages are reducible.
- Split the answer: return a fast acknowledgement with partial results, then stream the full answer as it arrives.
- Reduce the critical path: cache common answers, parallelize independent retrieval, and cut the model call count.
- Reset the expectation: define what "real-time" means for this use case, and agree on an SLO the pipeline can meet.
- If the latency is inherent to the data source, the answer is a redesign of the source, not a faster prompt.

### 59. Prioritize 5 feature requests with one engineer.

- Score each request on user impact, revenue or risk, effort, and reversibility; do the scoring with the client, not for them.
- Kill one request outright: with one engineer, saying no to the weakest request is what makes the other four feasible.
- Sequence for learning: build the request that answers the biggest open question first, so later work is better informed.
- Make the trade-off visible: a one-page roadmap showing what ships when, and what is deferred and why.
- Revisit the priority weekly; a two-week-old ranking is stale the moment new information arrives.

### 60. Handle a production incident on a client call.

- Stay calm and state what you know, what you do not know, and what you are doing next; never guess in front of a client.
- Triage live: is it a full outage or a degraded slice, and who is affected?
- Offer the immediate mitigation: roll back, disable the agent, or route to humans while you investigate.
- Commit to a timeline for the next update, not to a root cause; "we will update you in 30 minutes" is a promise you can keep.
- After the call, write the incident down: timeline, impact, root cause, and the fix, and share it with the client.

Coding: choose three labs for 60 minutes without solutions. Design: 45 minutes covering requirements, contracts, architecture, failure, security, evaluation and trade-offs. With 60 questions, run a 90-minute mock: 20 minutes coding (2 questions), 30 minutes design (1 question), 20 minutes troubleshooting (2 scenarios), 20 minutes FDE discussion (1 question).
