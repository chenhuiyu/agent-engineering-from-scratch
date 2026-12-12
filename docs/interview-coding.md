# Interview drills: A. Coding

[中文](interview-coding.zh-CN.md)

20 questions with answer outlines. [← Interview bank](INTERVIEW.md)

## A. Coding

![Coding drills map: correctness under failure (6 questions)](diagrams/mermaid/interview-coding-map-correctness.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    B["Correctness under failure"] --> B1["Q1 cursor pagination"]
    B --> B2["Q2 HTTP timeout on a write"]
    B --> B3["Q9 exactly-once"]
    B --> B4["Q15 retry policy"]
    B --> B5["Q16 idempotent tools"]
    B --> B6["Q8 checkpoints"]
```
</details>

![Coding drills map: retrieval and ranking (3 questions)](diagrams/mermaid/interview-coding-map-retrieval.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    C["Retrieval and ranking"] --> C1["Q5 RRF rank fusion"]
    C --> C2["Q6 retrieval evaluation"]
    C --> C3["Q18 chunk size and BM25"]
```
</details>

![Coding drills map: agent runtime — loop and context (4 questions)](diagrams/mermaid/interview-coding-map-runtime-loop.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    D["Agent runtime: loop and context"] --> D1["Q4 stop the agent loop"]
    D --> D2["Q12 minimal agent loop"]
    D --> D3["Q19 compaction"]
    D --> D4["Q7 stale memory"]
```
</details>

![Coding drills map: agent runtime — tools and streaming (3 questions)](diagrams/mermaid/interview-coding-map-runtime-tools.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    D["Agent runtime: tools and streaming"] --> D1["Q13 MCP client over JSON-RPC"]
    D --> D2["Q14 timeouts and concurrency"]
    D --> D3["Q20 streaming with tool calls"]
```
</details>

![Coding drills map: evaluation and observability (4 questions)](diagrams/mermaid/interview-coding-map-eval.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    E["Evaluation and observability"] --> E1["Q11 stochastic agent evaluation"]
    E --> E2["Q17 tracing and context"]
    E --> E3["Q3 structured output vs authorization"]
    E --> E4["Q10 prompt injection"]
```
</details>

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

![How to approach a coding question](diagrams/mermaid/interview-coding-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    S["Read the question: which invariant is tested?"] --> I["Name the concept and the lab"]
    I --> M["State the mechanism in one sentence"]
    M --> E["Edge cases: timeout, crash, stale data, adversarial input"]
    E --> T["How to test it: fake model, labeled set, replay"]
    T --> A["Answer: invariant, mechanism, trade-off, lab"]
    E -->|stuck| R["Re-read the answer outline"]
    R --> M
```
</details>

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

![Strong vs weak coding answers](diagrams/mermaid/interview-coding-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    subgraph Good["Strong answer"]
        G1["Invariant first"]
        G2["Mechanism and why it works"]
        G3["Trade-off named"]
        G4["Edge case and a test"]
    end
    subgraph Weak["Weak answer"]
        W1["Restates the question"]
        W2["Vague: handle it carefully"]
        W3["No trade-off"]
        W4["No test or lab"]
    end
    G1 --> G2 --> G3 --> G4
    W1 --> W2 --> W3 --> W4
```
</details>

### 20. How do you stream a model response that includes tool calls?

- Parse the SSE stream incrementally: accumulate text deltas, and accumulate partial tool-call arguments until the call is complete.
- Never execute a tool call from a partial argument JSON; wait for the finish reason that marks the call complete.
- Stream text to the user as it arrives, but hold tool execution until the full call is assembled and schema-validated.
- Report time-to-first-token separately from total latency; a fast first token can mask a slow tool round-trip.
- On stream interruption, discard the partial turn and retry from the last committed state, not from a half-parsed call.
- Lab: Lesson 19 `streaming`.

---

[Interview bank](INTERVIEW.md) · [B. System design](interview-system-design.md) →
