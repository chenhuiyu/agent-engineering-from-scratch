# LLM foundations for application engineers

[中文讲义](03-llm.zh-CN.md)

> New to the prerequisites? Start with the plain-language companion page: [LLM basics](../basics/llm-basics.md). It explains tokens, probability distributions, and sampling with no assumed background, then points back here.

## What this is and why it matters

A large language model (LLM) is a program that, given some text, predicts what text is likely to come next — one small piece at a time. That is the whole trick. Everything in agent engineering — tool calls, multi-step loops, retrieval, evaluation — is scaffolding built around that prediction: we shape the input text, constrain the output, check the result, and decide what to do next.

Why this matters for you: as an application engineer you will almost never train a model. You will *use* one, and the difference between a demo that works once and a system that works a thousand times a day is understanding three things: (1) the output is a sample from a probability distribution, so it varies and can be wrong while sounding confident; (2) every token costs money and time, and context grows with every loop turn; (3) the model proposes actions, it does not authorize them — your code does. This chapter gives you the arithmetic for all three.

## Before the jargon: tokens, distributions, sampling

**What is a token?** A token is the unit the model actually reads and writes. It is usually a word fragment, not a whole word. The sentence "I am refactoring the parser" might become `["I", " am", " ref", "actor", "ing", " the", " par", "ser"]` — 8 tokens for 5 words. Rough rule of thumb: 1 token ≈ 4 characters of English text, ≈ 100 tokens per 75 words. Code and non-English text use more tokens per word. Pricing, context limits, and latency are all billed in tokens, so counting them is a core skill, not trivia.

**What is a probability distribution?** After reading your input, the model assigns a probability to *every* possible next token — a list of numbers that sum to 1. If the next token is almost certainly "Paris" (probability 0.9), the distribution is sharp; if "Paris" (0.3), "London" (0.25), "Rome" (0.2) and a long tail share the mass, it is flat. The model never hands you a fact; it hands you this distribution, and the decoding settings decide how a token is picked from it.

**What is sampling?** Sampling is the act of drawing one token from that distribution. *Greedy decoding* always takes the highest-probability token (deterministic, repeatable). *Temperature sampling* reshapes the distribution first (see the worked example below) and then draws at random. Same prompt, same model, different draws — this is why agent outputs are non-deterministic and why evaluation needs repeated trials (Lesson [14-evaluation](../../lessons/14-evaluation/README.md)).

**What is entropy?** Entropy measures how spread out a distribution is, in nats (natural log) or bits (log base 2). Low entropy (≈ 0) means the model is effectively certain; high entropy means it is guessing among many options. Entropy is a property of the *distribution*, not of truth: a model can be confidently wrong (low entropy, wrong answer). Keep that sentence in mind — it explains half the failure modes in this chapter.

## From tokens to outputs

A tokenizer maps text into integer token IDs. An embedding layer maps IDs into vectors. Transformer layers transform those vectors using attention and feed-forward networks. A language-model head produces logits over a vocabulary. Softmax converts logits into probabilities:

`p_i = exp(z_i/T) / sum_j exp(z_j/T)` for temperature T > 0.

Use subtraction of the maximum logit for numerical stability. Lower temperature sharpens the distribution; it does not make the answer objectively correct. Greedy decoding chooses the maximum-logit token. Top-p sampling limits sampling to a high-probability subset. Model providers expose different decoding options.

```python
import math

def softmax(logits, temperature=1):
    if temperature <= 0 or not logits:
        raise ValueError("positive temperature and nonempty logits required")
    peak = max(logits)
    weights = [math.exp((x-peak)/temperature) for x in logits]
    total = sum(weights)
    return [w/total for w in weights]

assert abs(sum(softmax([1000,1001,1002]))-1) < 1e-10
```

### Worked example: temperature and entropy on three logits

Take logits `[2.0, 1.0, 0.0]` for three candidate next tokens, say "Paris", "London", "Rome".

| Temperature | p("Paris") | p("London") | p("Rome") | Entropy (nats) | Entropy (bits) |
|---|---|---|---|---|---|
| T = 0.7 | 0.771 | 0.185 | 0.044 | 0.651 | 0.939 |
| T = 1.0 | 0.665 | 0.245 | 0.090 | 0.832 | 1.201 |
| T = 1.5 | 0.563 | 0.289 | 0.148 | 0.965 | 1.393 |

Check the T = 1.0 row by hand: exp(2.0) = 7.389, exp(1.0) = 2.718, exp(0.0) = 1.000; total = 11.107; 7.389/11.107 = 0.665, 2.718/11.107 = 0.245, 1.000/11.107 = 0.090. Entropy = −(0.665·ln 0.665 + 0.245·ln 0.245 + 0.090·ln 0.090) = 0.832 nats. The maximum possible entropy over 3 outcomes is ln 3 = 1.099 nats (1.585 bits), reached only as T → ∞ (uniform distribution).

Three lessons from the table: (1) raising T from 0.7 to 1.5 more than triples the chance of the third-ranked token (0.044 → 0.148) — that is where "creative" outputs and hallucinations both come from; (2) even at T = 0.7 the top token is picked only 77% of the time, so sampling is never deterministic; (3) entropy rises with T, but nothing in the table says which token is *correct* — temperature controls spread, not truth. Top-p (nucleus) sampling is a second control: with p = 0.9 at T = 1.0, the smallest set of tokens whose probabilities sum to ≥ 0.9 is {"Paris", "London"} (0.665 + 0.245 = 0.910), so "Rome" is never sampled. See Lesson [18-sampling](../../lessons/18-sampling/README.md) for the full treatment.

```python
import math

def entropy(probs):
    return -sum(p * math.log(p) for p in probs if p > 0)

def softmax_here(logits, temperature=1):
    peak = max(logits)
    weights = [math.exp((x - peak) / temperature) for x in logits]
    return [w / sum(weights) for w in weights]

for temp in (0.7, 1.0, 1.5):
    probs = softmax_here([2.0, 1.0, 0.0], temperature=temp)
    print(temp, [round(p, 3) for p in probs], round(entropy(probs), 3))
# 0.7 [0.771, 0.185, 0.044] 0.651
# 1.0 [0.665, 0.245, 0.09] 0.832
# 1.5 [0.563, 0.289, 0.148] 0.965
```

```mermaid
flowchart LR
    A["Input text"] --> B["Tokenizer: text → token IDs"]
    B --> C["Transformer: IDs → hidden states"]
    C --> D["LM head: logits over vocabulary"]
    D --> E["Softmax ÷ temperature → probabilities"]
    E --> F["Sample / greedy-pick one token"]
    F --> G["Append token, repeat until stop"]
```

*Figure 1: the generation loop. Each step produces one token; the loop is why output length, not input length, dominates wall-clock time.*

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

```python
def run_cost(input_tokens, output_tokens, price_in_per_m, price_out_per_m):
    return input_tokens * price_in_per_m / 1e6 + output_tokens * price_out_per_m / 1e6

def latency_seconds(ttft, output_tokens, tokens_per_sec):
    return ttft + output_tokens / tokens_per_sec

print(round(run_cost(6000, 500, 15, 75), 4))       # 0.1275
print(round(latency_seconds(0.4, 500, 40), 2))     # 12.9
```

## Prompting versus context engineering

Prompting specifies instructions, examples and output constraints. Context engineering also manages retrieval, prior turns, tool schemas, memory, compaction, policy and output reservation. Start with a small explicit prompt and fixed eval cases, then change one variable at a time. Never optimize only on the same cases used to design the prompt.

A useful mental model: the prompt is the *initial* context; context engineering is the *ongoing* job of deciding what belongs in the window at every step. A typical turn budget for a 32k window might be: 2k system instructions, 4k tool schemas, 8k retrieved evidence, 8k conversation history, 2k working notes, 8k reserved for output — and every item competes with every other. When the loop appends a tool result each turn, history grows until something must give: truncate, summarize (compaction, Lesson [26-compaction](../../lessons/26-compaction/README.md)), or checkpoint and restart (Lesson [27-checkpoint](../../lessons/27-checkpoint/README.md)). Few-shot examples belong in the same budget and the same discipline: two good examples beat ten mediocre ones, and examples drawn from your eval set are leakage, not help (Lesson [14-evaluation](../../lessons/14-evaluation/README.md)).

## Common failure modes

1. **Temperature confusion — "I lowered the temperature and it still hallucinated."**
   Symptom: wrong facts persist at T = 0. Root cause: temperature controls spread, not truth; at T = 0 the model deterministically returns its most likely token, which can still be wrong. Detect: compare greedy output against a trusted source on fixed cases; log entropy alongside answers. Fix: for factual tasks, ground the answer in retrieved evidence and verify it (Lesson [37-grounding](../../lessons/37-grounding/README.md)); use temperature for *style* variety, not accuracy.
2. **JSON valid, factually wrong — the wrong tenant's order ID.**
   Symptom: schema validation passes, but the refund hits another customer's order. Root cause: schema constrains shape, not reference integrity or authorization. Detect: integration tests with two tenants' near-identical IDs; audit logs of executed actions vs authenticated user. Fix: resolve every ID server-side against the caller's scope and re-check authorization in the runtime, never in the prompt (Lessons [05-tool-calling](../../lessons/05-tool-calling/README.md), [30-tenant-isolation](../../lessons/30-tenant-isolation/README.md)).
3. **Prompt-cache staleness — correct prefix, wrong behavior.**
   Symptom: after a config change, the model behaves as if the old instructions still apply. Root cause: the provider cached a prefix (system prompt, tool schemas) and the new request reused it, or your own cache key ignored a changed field. Detect: include a config version in the cache key and in logs; diff behavior before/after deploys on fixed prompts. Fix: version every cached prefix; invalidate on any instruction, schema, or policy change; never cache user-specific content under a shared key.
4. **Context overflow mid-loop — the agent dies on turn six.**
   Symptom: long tasks fail near the end with truncation or context-length errors. Root cause: history + tool results grow linearly while output reservation stays fixed; no compaction policy. Detect: log tokens-per-turn and remaining budget; alert when usage crosses 70% of the window. Fix: reserve output tokens first, compact history on a threshold (Lesson [26-compaction](../../lessons/26-compaction/README.md)), checkpoint progress so a restart resumes instead of redoing work (Lesson [27-checkpoint](../../lessons/27-checkpoint/README.md)).
5. **Tool-schema drift — the model calls a tool that no longer exists.**
   Symptom: rising "unknown tool" or argument-validation errors after a deploy. Root cause: prompt/tool registry updated in one place (code) but not the other (prompt template, cached prefix, or a second service). Detect: contract tests asserting the prompt's tool list equals the runtime registry; alert on unknown-tool errors. Fix: generate tool schemas from a single source of truth; version schemas; treat schema change as a breaking change with an eval run (Lessons [05-tool-calling](../../lessons/05-tool-calling/README.md), [13-harness](../../lessons/13-harness/README.md)).
6. **Sampling non-determinism breaks tests — "it passed yesterday."**
   Symptom: evals flap between runs with no code change. Root cause: T > 0 or top-p < 1.0 makes outputs random; a single trial measures luck, not quality. Detect: re-run the same eval with a fixed seed and with T = 0; compare variance. Fix: use greedy decoding for regression tests; report pass rates over repeated trials with confidence intervals for sampled settings (Lesson [33-paired-evals](../../lessons/33-paired-evals/README.md)).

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
