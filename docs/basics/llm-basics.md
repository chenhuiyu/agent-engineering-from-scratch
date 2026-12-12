# LLM basics: tokens, probabilities, and sampling

[中文版](llm-basics.zh-CN.md) · [Back to the full chapter](../foundations/03-llm.md)

This page is the on-ramp to [LLM foundations](../foundations/03-llm.md). No background assumed. Each concept gets one plain explanation and one tiny example.

## What is a large language model?

A program that reads text and predicts the next piece of text, one piece at a time. You give it "The capital of France is", it predicts " Paris". Then it reads "The capital of France is Paris" and predicts the next piece, and so on. It does not look up facts in a database; it predicts from patterns learned during training. That is why it can be fluent and wrong at the same time.
![How a language model writes: predict one token, append it, repeat](../diagrams/mermaid/basics-llm-basics-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["Text in<br/>The capital of France is"] --> B["Split into tokens"]
    B --> C["Model predicts<br/>the next token"]
    C --> D["Pick one token<br/>Paris"]
    D --> E["Append it<br/>and repeat"]
    E --> B
```
</details>


## What is a token?

The unit the model reads and writes. Usually a word fragment, not a whole word.

- "Hello world" is 2 tokens: `["Hello", " world"]`.
- "I am refactoring the parser" is about 8 tokens: `["I", " am", " ref", "actor", "ing", " the", " par", "ser"]`.
- Rule of thumb: 1 token ≈ 4 characters of English, ≈ 100 tokens per 75 words.

Why you care: pricing, context limits, and speed are all counted in tokens. A 6,000-token prompt costs roughly 12× a 500-token prompt at the same price per token.

## What is a probability distribution?

After reading your input, the model assigns a probability to every possible next token. The numbers sum to 1.

Example: after "The capital of France is", the model might assign " Paris" 0.90, " Lyon" 0.05, " Marseille" 0.03, and everything else 0.02 combined. That list *is* the model's output. Decoding settings decide how one token is picked from it. The distribution says what is *likely*, not what is *true* — a model can assign 0.95 to a wrong answer.

## What is a logit?

The raw score behind a probability, before softmax. Higher logit means higher probability. Logits can be any real number, even negative; softmax turns them into probabilities that sum to 1. You rarely need logits directly — but temperature acts on logits, so understanding them helps you understand temperature.

## What is temperature?

A knob that sharpens or flattens the distribution before sampling.

- Temperature 0 (greedy): always pick the highest-probability token. Deterministic, repeatable.
- Temperature 1: sample from the distribution as-is.
- Temperature above 1: flatten the distribution; unlikely tokens get picked more often. More variety, more errors.

Tiny example with logits `[2.0, 1.0, 0.0]`: at T = 0.7 the top token has probability 0.771; at T = 1.5 it drops to 0.563 while the third token rises from 0.044 to 0.148. Temperature controls spread, not correctness.

## What is entropy?

A number measuring how spread out a distribution is. Low entropy means the model is effectively certain (e.g. probabilities `[0.97, 0.02, 0.01]`); high entropy means it is guessing among many options (e.g. `[0.34, 0.33, 0.33]`). Entropy is measured in nats or bits. Warning: low entropy does not mean correct. A confidently wrong answer has low entropy.

## What is top-p (nucleus) sampling?

A second control: keep only the smallest set of tokens whose probabilities sum to at least p, then sample within that set. With probabilities `[0.665, 0.245, 0.090]` and p = 0.9, the kept set is the first two tokens (0.665 + 0.245 = 0.910); the third is never sampled. Top-p cuts off the long tail of unlikely tokens that high temperature would otherwise reach.
![From a probability distribution to one sampled token: temperature, then top-p](../diagrams/mermaid/basics-llm-basics-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["Distribution<br/>Paris 0.90, Lyon 0.05<br/>Marseille 0.03"] --> B["Temperature<br/>sharpens or flattens"]
    B --> C["Top-p 0.9<br/>keep 0.665 + 0.245"]
    C --> D["Sample<br/>one token"]
```
</details>


## What is the context window?

The maximum number of tokens the model can consider in one request — input plus output combined. A 32,000-token window holding a 30,000-token conversation leaves only 2,000 tokens for the answer. The window is working memory, not storage: when the conversation ends, it is gone unless your code saved it somewhere.

## What is a KV cache?

During generation, the model stores intermediate results (keys and values) for tokens it has already processed, so it does not recompute them for each new token. Roughly 0.5 MB per token for a 32-layer model — so an 8,000-token conversation needs about 4 GB of cache. This is why long contexts are expensive in memory, not just in money.

## What is a tool call?

The model does not execute actions; it *proposes* one in a structured format, e.g. `{"tool": "refund", "order_id": "ORD-1042"}`. Your code validates the proposal, checks authorization, executes it, and returns the result as text for the model to read. If the proposal is wrong — wrong tool, wrong ID, wrong tenant — your code must catch it, because the model cannot.

## What is a hallucination?

A confident, fluent output that is false or unsupported: an invented citation, a made-up order ID, a plausible but wrong fact. It happens because the model predicts likely text, not verified text. The fix is grounding — giving the model evidence to quote and checking the answer against it — not turning the temperature down.
![Fixing a hallucination: turning the temperature down does not help; grounding does](../diagrams/mermaid/basics-llm-basics-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TB
    subgraph Wrong["Wrong fix for hallucination"]
        W["Turn temperature down<br/>still predicts, still wrong"]
    end
    subgraph Right["Right fix"]
        R["Ground it: give evidence<br/>and check the answer"]
    end
```
</details>


## Where to go next

Read [LLM foundations](../foundations/03-llm.md) for the worked temperature/entropy example, KV-cache math, cost tables, and failure modes. Then try Lesson [04-llm-foundations](../../lessons/04-llm-foundations/README.md) and Lesson [18-sampling](../../lessons/18-sampling/README.md).
