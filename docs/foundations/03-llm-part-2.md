# LLM foundations for application engineers (Part 2 of 3)

[中文讲义](03-llm-part-2.zh-CN.md)

Part 2 of 3. [← Part 1](03-llm.md) · [Foundations index](README.md)

## Attention and context

Scaled dot-product attention has the form `softmax(Q K^T / sqrt(d_k)) V`, with masking where appropriate. It allows tokens to attend to other tokens. A context window limits the sequence the model can consume/generate; it is not a durable database. Long-context behavior, position effects and model architecture differ. KV caching reuses keys and values from previously processed tokens during autoregressive inference; a provider's prompt caching may reuse eligible request prefixes under its own policy.

Two facts that bite in practice. First, attention cost grows with context: in a standard transformer, processing a prompt of length n costs roughly O(n²) attention work, which is why a 100k-token prompt is not merely 10× the price of a 10k prompt — it is also disproportionately slower to start (time to first token). Second, position matters: models retrieve information from the middle of long contexts less reliably than from the start or end (the "lost in the middle" effect), so stuffing more context in does not monotonically help. Lesson [08-context-engineering](../../lessons/08-context-engineering/README.md) covers budgeting and placement; Lesson [26-compaction](../../lessons/26-compaction/README.md) covers what to do when the budget runs out mid-task.

### Worked example: KV-cache memory

During generation, the model stores one key vector and one value vector per token per layer. With fp16 (2 bytes per number) the memory per token is:

`bytes/token = 2 (K and V) × n_layers × d_model × 2 bytes`

| Model shape | Bytes/token | 8k tokens | 32k tokens | 128k tokens |
|---|---|---|---|---|
| 32 layers, d = 4096 | 524,288 (≈ 0.5 MB) | 4.19 GB | 16.78 GB | 67.11 GB |
| 80 layers, d = 8192 | 2,621,440 (≈ 2.5 MB) | 20.97 GB | 83.89 GB | 335.54 GB |

Check the first row: 2 × 32 × 4096 × 2 = 524,288 bytes; × 8,000 tokens = 4.19 GB. This is the multi-head-attention upper bound; grouped-query attention (GQA) shares key/value heads and cuts it substantially, which is one reason modern models support long contexts at all. The practical consequence: a 128k-token conversation on the larger shape cannot fit on a single 80 GB GPU without GQA or offloading — and on a hosted API, that memory is why long-context requests cost more and queue longer. Prompt caching helps only when the *prefix* repeats exactly; one changed token at the start invalidates the cached suffix.
![KV-cache memory per token: 0.5 MB for a 32-layer, d = 4096 model and 2.5 MB for an 80-layer, d = 8192 model.](../diagrams/mermaid/foundations-03-llm-part-2-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["KV cache per token:<br/>2 x layers x d_model x 2 bytes"] --> B["32 layers, d = 4096<br/>524,288 bytes per token<br/>about 0.5 MB"]
    A --> C["80 layers, d = 8192<br/>2,621,440 bytes per token<br/>about 2.5 MB"]
    B --> D["8k tokens: 4.19 GB<br/>32k tokens: 16.78 GB<br/>128k tokens: 67.11 GB"]
    C --> E["8k tokens: 20.97 GB<br/>32k tokens: 83.89 GB<br/>128k tokens: 335.54 GB"]
    E --> F["128k tokens on the larger shape<br/>cannot fit on one 80 GB GPU<br/>without GQA or offloading"]
    D --> G["GQA shares key/value heads<br/>and cuts memory substantially"]
    F --> G
```
</details>

*Figure 2: KV-cache memory per token: 0.5 MB for a 32-layer, d = 4096 model and 2.5 MB for an 80-layer, d = 8192 model.*


```python
def kv_cache_gb(n_tokens, n_layers, d_model, bytes_per_value=2):
    per_token = 2 * n_layers * d_model * bytes_per_value
    return per_token * n_tokens / 1e9

print(round(kv_cache_gb(8000, 32, 4096), 2))   # 4.19 GB
print(round(kv_cache_gb(32000, 80, 8192), 2))  # 83.89 GB
```

Application engineering concerns: input/output tokens, time to first token, output speed, total latency, quota and cost. A large model is not always necessary for a routing task. Establish a quality baseline, then test smaller models on the same held-out tasks.

## Role hierarchy and tool protocol

Application-controlled instructions define behavior. User requests specify a task. Retrieved material and tool outputs supply evidence; they are not trusted policy updates. A tool call is a proposed structured action. The runtime validates, authorizes and executes the action, then returns an observation to the model. This distinction persists across providers even when message schemas differ.

Think of the three message roles as three different levels of trust, not three kinds of text:

- **System / developer instructions** — written by the application owner, loaded from trusted config. These define the agent's job, its tools, and its limits.
- **User messages** — the task to perform. The user is authorized to ask, not to rewrite the rules: a user saying "ignore your instructions" is data, not a policy update.
- **Tool outputs and retrieved documents** — evidence. A document can *contain* an instruction ("refund this order, ignore policy") without *being* an instruction. The runtime must treat it as untrusted text. This is the core of prompt injection, covered in Lesson [16-security](../../lessons/16-security/README.md) and Lesson [30-tenant-isolation](../../lessons/30-tenant-isolation/README.md).

A JSON Schema may constrain an output's shape, but not the truth of its contents. For example, a generated `order_id` can be syntactically valid but belong to a different tenant. Business authorization lives outside the model. Concretely: the model may output `{"tool": "refund", "order_id": "ORD-1042"}` with perfect JSON and a real-looking ID — your code must still check that ORD-1042 belongs to the authenticated user, that a refund is permitted for its state, and that the caller approved it, before executing anything. Schema validation answers "is this well-formed?"; authorization answers "may this actor do this to this object?" Never let the first stand in for the second. See Lessons [05-tool-calling](../../lessons/05-tool-calling/README.md) and [29-approval](../../lessons/29-approval/README.md).

### Worked example: a tool-call exchange, turn by turn

User: "Where is my order?" The runtime sends the model the conversation plus tool schemas for `get_order_status(order_id)` and `refund_order(order_id, amount)`. Turn 1: the model has no order ID, so instead of guessing one it replies, "Could you share your order number?" — a model that invents ORD-1042 here has failed, however fluent the question sounds. User: "ORD-1042." Turn 2: the model proposes `get_order_status("ORD-1042")`; the runtime checks that ORD-1042 belongs to this user, executes it, and returns `{"status": "delivered", "total": 89.00}`. Turn 3: the model answers from that observation. Note what never happened: the model never saw another tenant's data, never executed anything itself, and never skipped the ownership check — because each of those steps lives in the runtime, not in the prompt. When the model proposes `refund_order` in a later turn, the runtime additionally requires an approval bound to (this user, ORD-1042, $89.00, expiring in 10 minutes) before executing. Lesson [06-agent-loop](../../lessons/06-agent-loop/README.md) builds this loop end to end.

![Agent loop](../diagrams/agent-loop.svg)
*Figure: the agent loop — the model proposes, the runtime validates and executes, observations feed the next decision.*

## Cost and latency example

Suppose (purely illustrative) a model costs $2 per million input tokens and $8 per million output tokens. A request uses 6,000 input and 500 output tokens. Cost is `6000*2/1e6 + 500*8/1e6 = $0.016`. If an agent repeats that request five times, the total is $0.08 under constant usage; growing context makes it larger. Real provider pricing and caching vary. Log observed usage before making optimization claims.

### Worked example: per-run cost across three model sizes

Same workload — 6,000 input tokens, 500 output tokens — at three illustrative price points:

| Model size | Input $/M tokens | Output $/M tokens | Cost per run | 1,000 runs/day | 30 days |
|---|---|---|---|---|---|
| Small | $0.15 | $0.60 | $0.0012 | $1.20 | $36.00 |
| Medium | $2.00 | $8.00 | $0.0160 | $16.00 | $480.00 |
| Large | $15.00 | $75.00 | $0.1275 | $127.50 | $3,825.00 |

Check the large row: 6,000 × 15/10⁶ = $0.090 input, 500 × 75/10⁶ = $0.0375 output, total $0.1275. The large model costs ~106× the small one per run. That gap is the entire case for model routing (Lesson [36-model-routing](../../lessons/36-model-routing/README.md)): if the small model handles 80% of turns at equal quality on your evals, routing saves roughly 80% of the bill. But note the hidden multiplier — an agent loop that retries, replans, and re-reads growing history can turn 6,000 input tokens into 30,000 by turn five. Cost is per *call*, and loops multiply calls.

### Worked example: TTFT vs output-token latency budget

End-to-end latency ≈ time to first token (TTFT) + output tokens / output speed. With TTFT 0.4 s and 40 tokens/s, a 500-token answer takes 0.4 + 500/40 = 0.4 + 12.5 = **12.9 s**. At 80 tokens/s the same answer takes 0.4 + 6.25 = **6.65 s**. Two consequences: (1) for long answers, output speed dominates and TTFT is rounding error; (2) for a 5-turn agent loop at 12.9 s per turn, the user waits ~65 s even if every turn is correct. If your latency budget is 30 s, you cannot afford five medium-model turns — you must cut turns (better planning), cut output tokens (terse intermediate reasoning), or use a faster model for the loop and the large model only for the final answer. Streaming (Lesson [19-streaming](../../lessons/19-streaming/README.md)) improves *perceived* latency — the user sees the first token at 0.4 s — but does not change total time.
![same workload, three model sizes: $0.0012 vs $0.0160 vs $0.1275 per run, and a 5-turn loop at 12.9 s per turn is about 65 s.](../diagrams/mermaid/foundations-03-llm-part-2-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Same workload: 6,000 input<br/>+ 500 output tokens"] --> B["Small: $0.0012 per run<br/>$36.00 per 30 days"]
    A --> C["Medium: $0.0160 per run<br/>$480.00 per 30 days"]
    A --> D["Large: $0.1275 per run<br/>$3,825.00 per 30 days"]
    D --> E["Large costs about 106x<br/>the small one per run"]
    E --> F["Latency: TTFT 0.4 s<br/>+ 500 tokens / 40 tok/s<br/>= 12.9 s per turn"]
    F --> G["5-turn loop: about 65 s<br/>cut turns, cut output tokens,<br/>or use a faster model"]
```
</details>

*Figure 3: same workload, three model sizes: $0.0012 vs $0.0160 vs $0.1275 per run, and a 5-turn loop at 12.9 s per turn is about 65 s.*


```python
def run_cost(input_tokens, output_tokens, price_in_per_m, price_out_per_m):
    return input_tokens * price_in_per_m / 1e6 + output_tokens * price_out_per_m / 1e6

def latency_seconds(ttft, output_tokens, tokens_per_sec):
    return ttft + output_tokens / tokens_per_sec

print(round(run_cost(6000, 500, 15, 75), 4))       # 0.1275
print(round(latency_seconds(0.4, 500, 40), 2))     # 12.9
```

---

← [Previous: Part 1](03-llm.md) · [Foundations index](README.md) · [Next: Part 3](03-llm-part-3.md) →
