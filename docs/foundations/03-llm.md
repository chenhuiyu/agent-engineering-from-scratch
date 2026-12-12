# LLM foundations for application engineers

[中文讲义](03-llm.zh-CN.md)

## In this reading

- [Part 1: What this is and why it matters; Before the jargon: tokens, distributions, sampling; From tokens to outputs](03-llm.md)
- [Part 2: Attention and context; Role hierarchy and tool protocol; Cost and latency example](03-llm-part-2.md)
- [Part 3: Prompting versus context engineering; Common failure modes; Practice](03-llm-part-3.md)

> New to the prerequisites? Start with the plain-language companion page: [LLM basics](../basics/llm-basics.md). It explains tokens, probability distributions, and sampling with no assumed background, then points back here.

## What this is and why it matters

A large language model (LLM) is a program that, given some text, predicts what text is likely to come next — one small piece at a time. That is the whole trick. Everything in agent engineering — tool calls, multi-step loops, retrieval, evaluation — is scaffolding built around that prediction: we shape the input text, constrain the output, check the result, and decide what to do next.

Why this matters for you: as an application engineer you will almost never train a model. You will *use* one, and the difference between a demo that works once and a system that works a thousand times a day is understanding three things: (1) the output is a sample from a probability distribution, so it varies and can be wrong while sounding confident; (2) every token costs money and time, and context grows with every loop turn; (3) the model proposes actions, it does not authorize them — your code does. This chapter gives you the arithmetic for all three.

## Before the jargon: tokens, distributions, sampling

**What is a token?** A token is the unit the model actually reads and writes. It is usually a word fragment, not a whole word. The sentence "I am refactoring the parser" might become `["I", " am", " ref", "actor", "ing", " the", " par", "ser"]` — 8 tokens for 5 words. Rough rule of thumb: 1 token ≈ 4 characters of English text, ≈ 100 tokens per 75 words. Code and non-English text use more tokens per word. Pricing, context limits, and latency are all billed in tokens, so counting them is a core skill, not trivia.

**What is a probability distribution?** After reading your input, the model assigns a probability to *every* possible next token — a list of numbers that sum to 1. If the next token is almost certainly "Paris" (probability 0.9), the distribution is sharp; if "Paris" (0.3), "London" (0.25), "Rome" (0.2) and a long tail share the mass, it is flat. The model never hands you a fact; it hands you this distribution, and the decoding settings decide how a token is picked from it.

**What is sampling?** Sampling is the act of drawing one token from that distribution. *Greedy decoding* always takes the highest-probability token (deterministic, repeatable). *Temperature sampling* reshapes the distribution first (see the worked example below) and then draws at random. Same prompt, same model, different draws — this is why agent outputs are non-deterministic and why evaluation needs repeated trials (Lesson [14-evaluation](../../lessons/14-evaluation/README.md)).

**What is entropy?** Entropy measures how spread out a distribution is, in nats (natural log) or bits (log base 2). Low entropy (≈ 0) means the model is effectively certain; high entropy means it is guessing among many options. Entropy is a property of the *distribution*, not of truth: a model can be confidently wrong (low entropy, wrong answer). Keep that sentence in mind — it explains half the failure modes in this chapter.
![greedy vs temperature sampling: low entropy means the model is certain, not that it is right.](../diagrams/mermaid/foundations-03-llm-3.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["The model hands you a distribution<br/>probabilities sum to 1"] --> B{"How is one token picked?"}
    B -- Greedy --> C["Always the top token<br/>deterministic, repeatable"]
    B -- "Temperature sampling" --> D["Reshape the distribution,<br/>then draw at random<br/>same prompt, different outputs"]
    C --> E["Low entropy, near 0:<br/>the model is effectively certain"]
    D --> F["High entropy:<br/>the model is guessing<br/>among many options"]
    E --> G["Confidently wrong is possible:<br/>low entropy, wrong answer<br/>entropy measures spread, not truth"]
    F --> G
```
</details>

*Figure 3: greedy vs temperature sampling: low entropy means the model is certain, not that it is right.*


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
![temperature on logits [2.0, 1.0, 0.0]: T = 0.7/1.0/1.5 gives p(Paris) 0.771/0.665/0.563 and entropy 0.651/0.832/0.965 nats.](../diagrams/mermaid/foundations-03-llm-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Logits 2.0, 1.0, 0.0<br/>Paris, London, Rome"] --> B["T = 0.7<br/>Paris 0.771, London 0.185, Rome 0.044<br/>entropy 0.651 nats"]
    A --> C["T = 1.0<br/>Paris 0.665, London 0.245, Rome 0.090<br/>entropy 0.832 nats"]
    A --> D["T = 1.5<br/>Paris 0.563, London 0.289, Rome 0.148<br/>entropy 0.965 nats"]
    B --> E["T 0.7 to 1.5 triples the<br/>third-ranked token: 0.044 to 0.148"]
    C --> F["Top-p = 0.9 at T = 1.0:<br/>Paris + London = 0.910<br/>Rome is never sampled"]
    E --> G["Temperature controls spread,<br/>not truth"]
    F --> G
```
</details>

*Figure 2: temperature on logits [2.0, 1.0, 0.0]: T = 0.7/1.0/1.5 gives p(Paris) 0.771/0.665/0.563 and entropy 0.651/0.832/0.965 nats.*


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

![the generation loop. Each step produces one token; the loop is why output length, not input length, dominates wall-clock time.](../diagrams/mermaid/foundations-03-llm.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["Input text"] --> B["Tokenizer: text → token IDs"]
    B --> C["Transformer: IDs → hidden states"]
    C --> D["LM head: logits over vocabulary"]
    D --> E["Softmax ÷ temperature → probabilities"]
    E --> F["Sample / greedy-pick one token"]
    F --> G["Append token, repeat until stop"]
```
</details>

*Figure 1: the generation loop. Each step produces one token; the loop is why output length, not input length, dominates wall-clock time.*

---

[Foundations index](README.md) · [Next: Part 2](03-llm-part-2.md) →
