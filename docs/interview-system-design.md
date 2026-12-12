# Interview drills: B. System design

[中文](interview-system-design.zh-CN.md)

20 questions with answer outlines. [← Interview bank](INTERVIEW.md)

## B. System design

![System design drills map: 20 questions by theme](diagrams/mermaid/interview-system-design-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["System design drills: 20 questions"] --> F["Q21 when to avoid agents"]
    A --> B["Agent products"]
    A --> C["Platform"]
    A --> D["Data and memory"]
    A --> E["Quality, cost and safety"]
    B --> B1["Q22 customer-service agent"]
    B --> B2["Q23 deep-research agent"]
    B --> B3["Q30 voice agent"]
    B --> B4["Q31 coding agent"]
    B --> B5["Q40 personal knowledge agent"]
    C --> C1["Q24 production agent platform"]
    C --> C2["Q25 MCP server"]
    C --> C3["Q29 durable workflow engine"]
    C --> C4["Q39 long-running agent jobs"]
    C --> C5["Q36 release gates"]
    D --> D1["Q26 memory system"]
    D --> D2["Q27 multi-agent research team"]
    D --> D3["Q32 retrieval at scale"]
    D --> D4["Q35 multi-tenant support agent"]
    E --> E1["Q28 eval harness"]
    E --> E2["Q33 guardrails and red-team"]
    E --> E3["Q34 cost without quality loss"]
    E --> E4["Q37 observability pipeline"]
    E --> E5["Q38 human-in-the-loop approval"]
```
</details>

### 21. When should you avoid agents?

- Fixed, predictable paths belong in a deterministic workflow: cheaper, faster, testable, and auditable.
- Compare the agent against the workflow on accuracy, cost, and latency with the same eval set before choosing.
- Use an agent only where the input space is open-ended and the plan cannot be enumerated in advance.
- A hybrid is common: a workflow skeleton with an agent handling one genuinely variable step.
- Lab: Lesson 07 `workflows-planning`.

![Agent vs deterministic workflow: the decision](diagrams/mermaid/interview-system-design-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    Q["Is the input space open-ended?"] -->|No: fixed path| W["Deterministic workflow"]
    Q -->|Yes| A["Can the plan be enumerated in advance?"]
    A -->|Yes| W
    A -->|No| G["Agent"]
    W --> W1["Cheaper, faster, testable, auditable"]
    G --> G1["Hybrid: workflow skeleton plus one agent step"]
    G --> G2["Compare on the same eval set: accuracy, cost, latency"]
```
</details>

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

![The design process, end to end](diagrams/mermaid/interview-system-design-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    S["Requirements and support taxonomy"] --> T["Tools: reads vs writes, approval, audit log"]
    T --> D["Data: grounding, memory, tenancy"]
    D --> G["Guardrails: input, tool calls, output"]
    G --> E["Evals: fixed tasks, trace scoring, slices"]
    E --> R["Rollout: canary, kill switch, rollback"]
    R --> O["Observability: success rate, p95, cost per task"]
```
</details>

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

---

← [A. Coding](interview-coding.md) · [Interview bank](INTERVIEW.md) · [C. Troubleshooting](interview-troubleshooting.md) →
