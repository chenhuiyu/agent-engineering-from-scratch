# LLM foundations for application engineers

[中文讲义](03-llm.zh-CN.md)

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

## Attention and context

Scaled dot-product attention has the form `softmax(Q K^T / sqrt(d_k)) V`, with masking where appropriate. It allows tokens to attend to other tokens. A context window limits the sequence the model can consume/generate; it is not a durable database. Long-context behavior, position effects and model architecture differ. KV caching reuses keys and values from previously processed tokens during autoregressive inference; a provider's prompt caching may reuse eligible request prefixes under its own policy.

Application engineering concerns: input/output tokens, time to first token, output speed, total latency, quota and cost. A large model is not always necessary for a routing task. Establish a quality baseline, then test smaller models on the same held-out tasks.

## Role hierarchy and tool protocol

Application-controlled instructions define behavior. User requests specify a task. Retrieved material and tool outputs supply evidence; they are not trusted policy updates. A tool call is a proposed structured action. The runtime validates, authorizes and executes the action, then returns an observation to the model. This distinction persists across providers even when message schemas differ.

A JSON Schema may constrain an output's shape, but not the truth of its contents. For example, a generated `order_id` can be syntactically valid but belong to a different tenant. Business authorization lives outside the model.

## Cost and latency example

Suppose (purely illustrative) a model costs $2 per million input tokens and $8 per million output tokens. A request uses 6,000 input and 500 output tokens. Cost is `6000*2/1e6 + 500*8/1e6 = $0.016`. If an agent repeats that request five times, the total is $0.08 under constant usage; growing context makes it larger. Real provider pricing and caching vary. Log observed usage before making optimization claims.

## Prompting versus context engineering

Prompting specifies instructions, examples and output constraints. Context engineering also manages retrieval, prior turns, tool schemas, memory, compaction, policy and output reservation. Start with a small explicit prompt and fixed eval cases, then change one variable at a time. Never optimize only on the same cases used to design the prompt.

## Practice

1. Implement stable softmax and compare temperatures; identify why it does not measure factual accuracy.
2. Build a JSON-output parser and separate validation from authorization.
3. Calculate per-run cost for three model calls using hypothetical usage; compare sequential and parallel latency.
4. Draw the provider-neutral message flow for a tool call.

Read [Stanford CS336](https://stanford-cs336.github.io/spring2025/) for deeper model and inference foundations, and [OpenAI's agent learning track](https://developers.openai.com/tracks/building-agents) for application integration.
