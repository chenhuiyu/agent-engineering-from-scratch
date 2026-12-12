# Interview drills: C. Troubleshooting

[中文](interview-troubleshooting.zh-CN.md)

10 questions with answer outlines. [← Interview bank](INTERVIEW.md)

## C. Troubleshooting

![Troubleshooting drills map: 10 incidents by symptom](diagrams/mermaid/interview-troubleshooting-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Troubleshooting drills: 10 incidents"] --> L["Latency"]
    A --> P["Loops and state"]
    A --> R["Retrieval"]
    A --> S["Safety and isolation"]
    A --> E["Environment and cost"]
    L --> L1["Q41 p95 doubled after a prompt change"]
    L --> L2["Q50 intermittent 500s on long conversations"]
    P --> P1["Q42 same tool called 40 times"]
    P --> P2["Q47 state never advances"]
    R --> R1["Q43 recall dropped after a re-chunk"]
    R --> R2["Q46 answers worse after compaction"]
    S --> S1["Q44 user saw another tenant's order"]
    S --> S2["Q49 model keeps calling a deprecated tool"]
    E --> E1["Q45 evals pass locally, fail in CI"]
    E --> E2["Q48 cost tripled with no traffic change"]
```
</details>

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

![Debugging decision tree](diagrams/mermaid/interview-troubleshooting-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    S["Symptom reported"] --> C["Contain first if data leak or outage"]
    C --> R["Reproduce on the same inputs"]
    R --> B["Compare before vs after: what changed?"]
    B --> I["Isolate the span or slice in traces"]
    I --> L["Which layer? prompt, tool, data, infra"]
    L --> F["Fix plus a regression test that proves it"]
    F --> V["Verify on the eval set before closing"]
    R -->|cannot reproduce| N["Check hidden state: cache, seed, environment"]
    N --> B
```
</details>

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

![Strong vs weak incident answers](diagrams/mermaid/interview-troubleshooting-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    subgraph Good["Strong answer"]
        G1["Contain first if leak"]
        G2["Trace evidence: span and slice"]
        G3["Root cause by layer"]
        G4["Regression test and audit"]
    end
    subgraph Weak["Weak answer"]
        W1["Guesses a cause"]
        W2["No trace or slice"]
        W3["Fixes the symptom only"]
        W4["No test to prevent recurrence"]
    end
    G1 --> G2 --> G3 --> G4
    W1 --> W2 --> W3 --> W4
```
</details>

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

---

← [B. System design](interview-system-design.md) · [Interview bank](INTERVIEW.md) · [D. FDE-style scenarios](interview-fde.md) →
