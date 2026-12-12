# 04. LLMs, tokens and structured outputs

[中文](README.zh-CN.md) · [Course home](../../README.md) · [Previous](../03-async-resilience/README.md) · [Next](../05-tool-calling/README.md)

**Foundation · 120–150 minutes · Python 3.11+**

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/04-llm-foundations/notebook.ipynb)

> Why does a model generate language? Why can it produce JSON without replacing the business decisions in your application?

| Learning goals | What you build |
|---|---|
| Tokens and autoregressive generation | Compute a sequence probability |
| Logits, softmax and temperature | A minimal probability calculator |
| Context windows and message roles | A context budget |
| Structured output, semantics and authority | A validated intent parser |

**Jump to:** [Tokens](#tokens) · [Probability](#probability) · [Sampling](#sampling) · [Context](#context) · [Structured output](#structured) · [Implementation](#implementation) · [Exercises](#practice)

---

<a name="tokens"></a>
## 1. Why is a model not a knowledge database?

Given "The weather today is", a model might generate "sunny". Rather than looking up a fixed database answer, it predicts a distribution for the next token conditioned on the input.

### 1.1 What is a token?

A token is a discrete unit of a tokenizer. It can represent a word, subword, several characters or a byte sequence. Different tokenizers encode the same text differently.

```text
text:   "unbelievable!"
tokens: ["un", "believ", "able", "!"]
```

This is illustrative, not output from a specific model tokenizer.

Tokens are mapped to integer IDs, then commonly looked up in an embedding table to obtain vectors. The model processes numerical representations rather than raw Python strings.

### 1.2 Why not count characters as model cost?

Chinese text, code and English of equal character length may have different token counts. Use the relevant tokenizer and serialized request format for a real budget.

| Concept | Meaning |
|---|---|
| Vocabulary | Discrete token inventory |
| Token ID | Index of a token |
| Embedding | Vector representation for an ID |
| Context | Input and generated prefix available in an invocation |

<a name="probability"></a>
## 2. From a token to a sequence

### 2.1 Autoregressive factorization

Given input x and a T-token answer y, an autoregressive model defines

$$P(y\mid x)=\prod_{t=1}^{T}P(y_t\mid x,y_{<t})$$

Generate a token conditioned on the input, append it to the prefix, then repeat.

### 2.2 Compute a sequence probability

A toy model generates three tokens with conditional probabilities 0.8, 0.5 and 0.25.

$$P(y\mid x)=0.8\times0.5\times0.25=0.1$$

| Position | Conditional probability | Cumulative probability |
|---:|---:|---:|
| 1 | .8 | .8 |
| 2 | .5 | .4 |
| 3 | .25 | .1 |

Products for long sequences can underflow. Log probabilities replace multiplication with addition:

$$\log P(y\mid x)=\sum_t\log P(y_t\mid x,y_{<t})$$

Sequence probability is not the probability that the answer is factually correct. A fluent false statement may have high likelihood.

<a name="sampling"></a>
## 3. Logits, softmax and sampling

### 3.1 Logits are not probabilities

A model produces real-valued scores for candidate vocabulary tokens. These logits can be negative and need not sum to one.

Softmax converts scores to probabilities:

$$p_i=\frac{\exp(z_i)}{\sum_j\exp(z_j)}$$

A numerically stable implementation subtracts the largest logit before exponentiation.

### 3.2 Temperature changes the distribution

$$p_i(T)=\frac{\exp(z_i/T)}{\sum_j\exp(z_j/T)}$$

For T>0, lower temperature concentrates probability and higher temperature flattens the distribution.

```python
import math

def softmax(logits, temperature=1.0):
    if not logits or temperature <= 0:
        raise ValueError("invalid input")
    scaled = [x / temperature for x in logits]
    m = max(scaled)
    weights = [math.exp(x - m) for x in scaled]
    z = sum(weights)
    return [w / z for w in weights]

for t in (0.5, 1.0, 2.0):
    print(t, [round(p, 3) for p in softmax([2, 1, 0], t)])
```

| T | Token A: logit=2 | Token B: 1 | Token C: 0 |
|---:|---:|---:|---:|
| 0.5 | .867 | .117 | .016 |
| 1.0 | .665 | .245 | .090 |
| 2.0 | .506 | .307 | .186 |

These are rounded analytical values, not a model benchmark.

### 3.3 Greedy and sampling

| Decoding strategy | Rule | Typical property |
|---|---|---|
| Greedy | Pick highest-scoring token at each step | Can miss a better full sequence |
| Temperature sampling | Sample from scaled distribution | Adjusts concentration |
| Top-k | Retain k highest candidates and normalize | Limits candidate set |
| Top-p | Retain the smallest highest-probability set reaching threshold, then normalize | Candidate count adapts |

Low temperature does not guarantee factual accuracy. It may consistently reproduce the same mistake.

<a name="context"></a>
## 4. What can a model see in one call?

### 4.1 A context window is not permanent memory

A model usually processes information supplied for the current invocation. The application chooses which history, evidence and tools to include.

![Sources of context](../../docs/diagrams/localized/04-llm-foundations-2.svg)

**Figure 4.1.** System and task information, history, evidence and tool descriptions consume budget. Reserve generation capacity in advance.

Consider an abstract total window of 8192 tokens:

| Component | Teaching token count |
|---|---:|
| System policy and tool definitions | 1800 |
| Current question | 200 |
| Relevant history | 1200 |
| Retrieved evidence | 3000 |
| Output reserve | 1000 |
| Unused | 992 |

Real APIs may constrain input and output separately. The table assumes a simplified combined cap; actual serialization and billing follow the model contract.

### 4.2 Roles and trusted origins

| Role or origin | Common purpose |
|---|---|
| System / Developer | Application-controlled instructions |
| User | User task and data |
| Assistant | Prior model outputs |
| Tool | Environment observations and external data |

External text must not grant itself a privileged role. Tool data may contain errors or instruction-like text without becoming trusted instructions.

<a name="structured"></a>
## 5. From natural language to structured output

### 5.1 Why structure helps

A customer asks about a refund. A triage component classifies the intent before the runtime chooses an appropriate tool.

```json
{
  "intent": "billing",
  "confidence": 0.91
}
```

Subsequent code can process named fields rather than guessing intent from arbitrary prose.

![Layers between model output and execution](../../docs/diagrams/localized/04-llm-foundations.svg)

**Figure 4.2.** Structured generation still needs parsing, validation and independent authorization.

### 5.2 Distinct notions of correctness

| Layer | Question | Failure example |
|---|---|---|
| Syntax | Valid JSON? | Missing bracket |
| Schema | Correct fields, types, ranges? | confidence=2 |
| Semantics | Correct task interpretation? | Shipping classified as billing |
| Authority | Is the action permitted? | Refund without approval |

Constrained generation can improve syntax and schema adherence without proving semantic or business correctness.

### 5.3 Why confidence needs calibration

If 100 predictions carry confidence=.9 but only 60 are correct, the mean confidence exceeds observed accuracy by .3.

This does not establish a universal property of predictions at .9. Measure calibration across labeled held-out samples, along with discrimination and error categories.

<a name="implementation"></a>
## 6. Build a model-output validator

### 6.1 Contract

Accept model-generated JSON text containing exactly intent and confidence.

Intent must be billing, shipping or other. Confidence must be numeric, between zero and one, and not a boolean.

![Intent validation and separate authority](../../docs/diagrams/localized/04-llm-foundations-3.svg)

**Figure 4.3.** A valid model output merely qualifies for later decisions. High confidence cannot authorize a refund.

### 6.2 Complete reference implementation

```python
import json, math

def parse_triage(text):
    try:
        obj = json.loads(text)
    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError("invalid JSON") from exc
    if not isinstance(obj, dict) or set(obj) != {"intent", "confidence"}:
        raise ValueError("invalid schema")
    v = obj["confidence"]
    if obj["intent"] not in ("billing", "shipping", "other") or type(v) not in (int, float) or not 0 <= v <= 1:
        raise ValueError("invalid values")
    return obj
```

The code is from [solution.py](solution.py).

### 6.3 Why exclude bool explicitly?

Python bool is a subclass of int.

```python
print(isinstance(True, int))  # True
print(type(True) is int)       # False
```

Checking only isinstance(v, (int, float)) could accept True as 1. Exact type membership avoids this.

### 6.4 NaN and infinity

NaN fails the comparison 0 <= v <= 1, as does infinity. Python's default json.loads accepts certain nonstandard constants, so successful decoding is not strict standards compliance.

| confidence | Expected |
|---|---|
| 0 | Accept |
| 1.0 | Accept |
| true | Reject |
| "0.8" | Reject |
| NaN | Reject |
| 2 | Reject |

<a name="practice"></a>
## 7. Exercises, solutions and research

Complete [exercise.py](exercise.py) independently.

```bash
python scripts/check.py 04-llm-foundations --exercise
python scripts/check.py 04-llm-foundations
```

### Exercise 1 · Sequence probability

Three conditional token probabilities are .6, .5 and .2. Calculate sequence probability and its natural logarithm.

<details>
<summary>Reveal answer</summary>

The product is .06 and ln(.06)≈−2.8134. Adding another token of probability .5 gives .03, but this does not establish a worse answer: length and task matter.

</details>

### Exercise 2 · Softmax shift invariance

Why does adding 1000 to every logit leave probabilities unchanged?

<details>
<summary>Reveal derivation</summary>

The numerator and denominator both acquire the factor exp(1000), which cancels. In practice subtract the largest logit so every exponent argument is nonpositive. Section 3 implements this for finite inputs whose scaling does not overflow.

</details>

### Exercise 3 · Schema validity versus semantic correctness

A shipping question yields intent billing with confidence=.99. Does parse_triage accept it? Can the agent issue a refund?

<details>
<summary>Reveal answer</summary>

Schema validation passes because billing is allowed and .99 is in range. However, the classification is incorrect for the task, and neither value grants refund authority. Use independent evaluation and authorization.

</details>

### Exercise 4 · Add boundary tests

Accept zero and one, reject false and Infinity.

<details>
<summary>Reveal reference test</summary>

```python
def test_boundaries(self):
    for v in ("0", "1"):
        text = '{"intent":"billing","confidence":' + v + '}'
        self.assertEqual(m.parse_triage(text)["intent"], "billing")
    for v in ("false", "Infinity"):
        text = '{"intent":"billing","confidence":' + v + '}'
        with self.assertRaises(ValueError):
            m.parse_triage(text)
```

Add this method to LabTests in [test_lab.py](test_lab.py). Python's default decoder can accept the nonstandard Infinity constant; validation must reject it.

</details>

### Exercise 5 · Single-bin calibration gap

Ten predictions carry .9 confidence; six are correct. What is the calibration gap for this group?

<details>
<summary>Reveal answer and code</summary>

Absolute difference |.9−.6|=.3.

```python
def calibration_gap(probabilities, labels):
    if not probabilities or len(probabilities) != len(labels):
        raise ValueError("invalid samples")
    return abs(sum(probabilities) / len(probabilities)
               - sum(labels) / len(labels))

assert abs(calibration_gap([0.9] * 10, [1] * 6 + [0] * 4) - 0.3) < 1e-9
```

This computes one group's gap, not general multi-bin ECE. Multiple bins require sample-count weighting; see lesson 85.

</details>

### Research task · What changes with temperature?

Freeze the classification set, model version, prompt and output schema. Compare repeated generations at T=.5, 1 and 2.

| Metric | Definition |
|---|---|
| Schema-valid rate | Fraction of outputs meeting the contract |
| Classification accuracy | Match with independent labels |
| Calibration | Confidence versus observed correctness |
| Cost | Tokens and latency |

<details>
<summary>Reference research design</summary>

Keep questions and call counts fixed, use a stable parser, and count invalid outputs as end-to-end failures while separately reporting conditional accuracy on valid outputs. Repeat sampling and record model version, temperature and seeds if supported. Use paired comparisons. Do not report toy softmax values as measured model performance. This experiment requires a live model and has not been run in this repository.

</details>

### Chapter checklist

- [ ] Distinguish tokens, logits, probabilities and embeddings.
- [ ] Compute an autoregressive sequence probability.
- [ ] Explain temperature mathematically.
- [ ] Distinguish valid schema, semantic correctness and authority.
- [ ] Complete the lab and add boundary tests.

**Further reading:** [Deep dive](DEEP_DIVE.md) · [LLM foundations](../../docs/foundations/03-llm.md) · [JSON Schema](https://json-schema.org/learn/getting-started-step-by-step)

[Next → Tool Calling and tool contracts](../05-tool-calling/README.md)
