# LLM foundations for application engineers (Part 3 of 3)

[中文讲义](03-llm-part-3.zh-CN.md)

Part 3 of 3. [← Part 2](03-llm-part-2.md) · [Foundations index](README.md)

## Prompting versus context engineering

Prompting specifies instructions, examples and output constraints. Context engineering also manages retrieval, prior turns, tool schemas, memory, compaction, policy and output reservation. Start with a small explicit prompt and fixed eval cases, then change one variable at a time. Never optimize only on the same cases used to design the prompt.

A useful mental model: the prompt is the *initial* context; context engineering is the *ongoing* job of deciding what belongs in the window at every step. A typical turn budget for a 32k window might be: 2k system instructions, 4k tool schemas, 8k retrieved evidence, 8k conversation history, 2k working notes, 8k reserved for output — and every item competes with every other. When the loop appends a tool result each turn, history grows until something must give: truncate, summarize (compaction, Lesson [26-compaction](../../lessons/26-compaction/README.md)), or checkpoint and restart (Lesson [27-checkpoint](../../lessons/27-checkpoint/README.md)). Few-shot examples belong in the same budget and the same discipline: two good examples beat ten mediocre ones, and examples drawn from your eval set are leakage, not help (Lesson [14-evaluation](../../lessons/14-evaluation/README.md)).
![one turn's 32k budget: 2k system, 4k schemas, 8k evidence, 8k history, 2k notes, 8k reserved for output.](../diagrams/mermaid/foundations-03-llm-part-3-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["32k context window<br/>one turn's budget"] --> B["System instructions: 2k"]
    A --> C["Tool schemas: 4k"]
    A --> D["Retrieved evidence: 8k"]
    A --> E["Conversation history: 8k"]
    A --> F["Working notes: 2k"]
    A --> G["Reserved for output: 8k"]
    E --> H["Every item competes<br/>with every other"]
    G --> H
    H --> I["History grows each turn:<br/>truncate, summarize,<br/>or checkpoint and restart"]
```
</details>

*Figure 1: one turn's 32k budget: 2k system, 4k schemas, 8k evidence, 8k history, 2k notes, 8k reserved for output.*


## Common failure modes

1. **Temperature confusion — "I lowered the temperature and it still hallucinated."**
   Symptom: wrong facts persist at T = 0. Root cause: temperature controls spread, not truth; at T = 0 the model deterministically returns its most likely token, which can still be wrong. Detect: compare greedy output against a trusted source on fixed cases; log entropy alongside answers. Fix: for factual tasks, ground the answer in retrieved evidence and verify it (Lesson [37-grounding](../../lessons/37-grounding/README.md)); use temperature for *style* variety, not accuracy.
2. **JSON valid, factually wrong — the wrong tenant's order ID.**
   Symptom: schema validation passes, but the refund hits another customer's order. Root cause: schema constrains shape, not reference integrity or authorization. Detect: integration tests with two tenants' near-identical IDs; audit logs of executed actions vs authenticated user. Fix: resolve every ID server-side against the caller's scope and re-check authorization in the runtime, never in the prompt (Lessons [05-tool-calling](../../lessons/05-tool-calling/README.md), [30-tenant-isolation](../../lessons/30-tenant-isolation/README.md)).
3. **Prompt-cache staleness — correct prefix, wrong behavior.**
   Symptom: after a config change, the model behaves as if the old instructions still apply. Root cause: the provider cached a prefix (system prompt, tool schemas) and the new request reused it, or your own cache key ignored a changed field. Detect: include a config version in the cache key and in logs; diff behavior before/after deploys on fixed prompts. Fix: version every cached prefix; invalidate on any instruction, schema, or policy change; never cache user-specific content under a shared key.
4. **Context overflow mid-loop — the agent dies on turn six.**
   Symptom: long tasks fail near the end with truncation or context-length errors. Root cause: history + tool results grow linearly while output reservation stays fixed; no compaction policy. Detect: log tokens-per-turn and remaining budget; alert when usage crosses 70% of the window. Fix: reserve output tokens first, compact history on a threshold (Lesson [26-compaction](../../lessons/26-compaction/README.md)), checkpoint progress so a restart resumes instead of redoing work (Lesson [27-checkpoint](../../lessons/27-checkpoint/README.md)).
![context overflow mid-loop: history grows while the output reservation stays fixed; compact at 70% and checkpoint.](../diagrams/mermaid/foundations-03-llm-part-3-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Each turn appends a tool result<br/>history grows linearly"] --> B["Output reservation stays fixed"]
    B --> C["Usage crosses 70% of the window<br/>alert and compact"]
    C --> D["Compact: summarize history<br/>checkpoint progress"]
    D --> E["Restart resumes from the checkpoint<br/>instead of redoing work"]
    A --> F["No compaction policy:<br/>the agent dies on turn six<br/>truncation or context-length error"]
```
</details>

*Figure 2: context overflow mid-loop: history grows while the output reservation stays fixed; compact at 70% and checkpoint.*

5. **Tool-schema drift — the model calls a tool that no longer exists.**
   Symptom: rising "unknown tool" or argument-validation errors after a deploy. Root cause: prompt/tool registry updated in one place (code) but not the other (prompt template, cached prefix, or a second service). Detect: contract tests asserting the prompt's tool list equals the runtime registry; alert on unknown-tool errors. Fix: generate tool schemas from a single source of truth; version schemas; treat schema change as a breaking change with an eval run (Lessons [05-tool-calling](../../lessons/05-tool-calling/README.md), [13-harness](../../lessons/13-harness/README.md)).
6. **Sampling non-determinism breaks tests — "it passed yesterday."**
   Symptom: evals flap between runs with no code change. Root cause: T > 0 or top-p < 1.0 makes outputs random; a single trial measures luck, not quality. Detect: re-run the same eval with a fixed seed and with T = 0; compare variance. Fix: use greedy decoding for regression tests; report pass rates over repeated trials with confidence intervals for sampled settings (Lesson [33-paired-evals](../../lessons/33-paired-evals/README.md)).
![six LLM failure modes, one common thread: the fix lives in the runtime, not in the prompt.](../diagrams/mermaid/foundations-03-llm-part-3-3.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Six LLM failure modes"] --> B["Temperature confusion:<br/>T = 0 still hallucinates"]
    A --> C["JSON valid, factually wrong:<br/>wrong tenant's order ID"]
    A --> D["Prompt-cache staleness:<br/>old instructions still apply"]
    A --> E["Context overflow mid-loop:<br/>dies on turn six"]
    A --> F["Tool-schema drift:<br/>model calls a tool that<br/>no longer exists"]
    A --> G["Sampling non-determinism:<br/>evals flap with no code change"]
    B --> H["Common thread: the fix lives<br/>in the runtime, not in the prompt"]
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
```
</details>

*Figure 3: six LLM failure modes, one common thread: the fix lives in the runtime, not in the prompt.*


## Practice

1. Implement stable softmax and compare temperatures; identify why it does not measure factual accuracy.
2. Build a JSON-output parser and separate validation from authorization.
3. Calculate per-run cost for three model calls using hypothetical usage; compare sequential and parallel latency.
4. Draw the provider-neutral message flow for a tool call.
5. Reproduce the temperature/entropy table above from the logits `[2.0, 1.0, 0.0]` and add a T = 0.3 row; explain in one sentence why entropy falls as T falls.
6. Compute KV-cache memory for a 16k-token conversation on a 32-layer, d = 4096 model, then repeat assuming GQA halves the KV heads; state which assumption your answer depends on.
7. Write a budget function that, given a context window and a per-turn growth rate, predicts the turn on which the loop overflows — then add compaction at 70% and show the new overflow turn (or that it never overflows).
8. Design a two-tenant test: two users with near-identical order IDs. Show that schema validation passes for both and that only a server-side scope check blocks the cross-tenant call.

Read [Stanford CS336](https://stanford-cs336.github.io/spring2025/) for deeper model and inference foundations, and [OpenAI's agent learning track](https://developers.openai.com/tracks/building-agents) for application integration.

---

← [Previous: Part 2](03-llm-part-2.md) · [Foundations index](README.md)
