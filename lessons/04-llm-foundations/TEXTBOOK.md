# The model predicts the next token; everything else is your code

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Foundation · **Suggested time:** 120–150 minutes with the exercises · **Prerequisites:** Lessons 01–03, especially message contracts (Lesson 01) and bounded clients (Lesson 03)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working model-output validator and a concrete sense of what it can and cannot prove. Second pass: Sections 5–9, then run the temperature experiment from the exercises and change one variable at a time. The mathematics in Sections 8 and 9 is the reason the engineering in Sections 5 and 6 exists. Read them in that order and the formulas will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question, a guess, and a refund that never happened](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the validator](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: does a valid answer prove anything?](#chapter-section-6)
- [7. From code to a probability model](#chapter-section-7)
- [8. The mathematics of logits](#chapter-section-8)
- [9. The cost of context](#chapter-section-9)
- [10. Greedy, sampling, top-k, top-p](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question, a guess, and a refund that never happened

A triage model emits JSON for a router. When can valid JSON still be unusable for the task?

![Three-panel example: Valid intent and score — shipping / 0.8 — Known class and in-range score. / Unknown intent — refund / 0.9 — A high score can't add a new class. / Not a numeric score — billing / true — A boolean isn't a confidence value.](../../docs/diagrams/textbook/04-mobile-example.svg)
**Figure 4.1.** A boolean isn't a confidence value.

Imagine your triage bot reads a customer message: "Where is my refund?" It must decide whether the question is about billing, shipping, or something else, and hand that decision to the runtime as structured data:

```json
{
  "intent": "billing",
  "confidence": 0.91
}
```

That JSON looks authoritative. It has named fields, a number with two decimal places, and the clean shape of a system that knows what it is doing. But nothing in it is authoritative. The model produced it by predicting one token at a time, and the number 0.91 is a statement about the model's own output distribution, not a measurement of whether the classification is right — and certainly not permission to issue the refund.

Here is the same shape carrying a different claim:

```json
{
  "intent": "billing",
  "confidence": 0.99
}
```

The customer asked about shipping. The intent is wrong, the confidence is high, and the JSON parses perfectly. A runtime that trusts the shape will route a shipping question to billing, and a runtime that trusts the confidence will issue a refund nobody approved. **Structured output constrains the syntax, not the truth or the authorization.** That one sentence is the whole chapter, stated in advance.

The rest of this chapter is the engineering that makes it hold: how a model turns text into token probabilities, how those probabilities become a sequence, how temperature reshapes them, what a context window actually costs, and how a validator checks the output without believing it. The validator you build here is thirteen lines long. It is also the first piece of model-facing engineering in the course, and every later chapter — tool calling, grounding, evaluation — reuses the distinction it draws.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the lab will feel like a list of arbitrary rules.

### token

A token is a discrete unit of a tokenizer. It can represent a word, a subword, several characters, or a byte sequence. Different tokenizers encode the same text differently, so a token count is always relative to a specific tokenizer, never absolute.

### logit

A logit is a real-valued score the model assigns to a candidate next token. Logits can be negative and need not sum to one. They are scores, not probabilities, and they become probabilities only after the softmax.

### probability distribution

A probability distribution assigns a number between 0 and 1 to each candidate token, with all the numbers summing to 1. The softmax turns logits into a distribution. A decoding algorithm then chooses a token from it.

### context window

The context window is everything the model can see in one call: the system instructions, the task, the history, the evidence, and the space reserved for the answer. It is a budget, not a memory. What does not fit is not seen.

### structured output

Structured output is model text constrained to a shape, such as JSON with fixed fields. The constraint governs syntax: which characters may appear, in which order. It says nothing about whether the values are true or the action is permitted.

Notice what is missing from these definitions. There is no mention of understanding, knowledge, or reasoning. That is deliberate. A language model, at the level this chapter studies it, is a machine that assigns probabilities to next tokens given a prefix. Everything else — the fluent sentences, the plausible JSON, the confident numbers — is built on top of that one operation. That is exactly what this chapter does: it starts from the operation and earns the rest.

One more distinction, because it prevents a common confusion later: **likelihood is not correctness**. A sequence can have high probability under the model and still be false, because the model assigns probabilities to text, not to facts. A fluent false statement may have higher likelihood than a clumsy true one. Probability measures what the model expects to see next. It does not measure what is true.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch one model output go through the whole pipeline, from text to tokens to probabilities to a validated decision. The input is a customer asking about a refund, and the model must produce the triage JSON. Here is the whole run:

| Stage | What happens | Result |
|---|---|---|
| 1. Tokenize | Text is split into token IDs | `"Where is my order?"` becomes 5 GPT-2 tokens |
| 2. Score | The model assigns a logit to each candidate next token | Logits `[2, 1]` for two candidates |
| 3. Normalize | Softmax turns logits into probabilities | `[0.731, 0.269]` |
| 4. Decode | The decoding algorithm picks a token; repeat until stop | One JSON token at a time, then a stop |
| 5. Validate | The parser checks the JSON against the contract | Accept `{"intent": "billing", "confidence": 0.9}` or reject |

Walk through it slowly, because every later section refers back to this trace. The numbers are measured: the token counts come from the GPT-2 tokenizer, and the probabilities are computed by the softmax code in Section 4.

Tokenization comes first, and it is tokenizer-specific. Measured with GPT-2:

| Text | Tokens | Count |
|---|---|---|
| `"Where is my order?"` | `Where`, ` is`, ` my`, ` order`, `?` | 5 |
| `"Where is my order A100?"` | `Where`, ` is`, ` my`, ` order`, ` A`, `100`, `?` | 7 |
| `"unbelievable!"` | `un`, `bel`, `iev`, `able`, `!` | 5 |
| `{"role":"user","content":"Where is my order?"}` | 13 tokens including the punctuation | 13 |

Three things in this table deserve attention.

First, **tokens are not words**. `"unbelievable!"` becomes five tokens, and `"A100"` becomes two (` A` and `100`). A token can be a word, a piece of a word, or several characters. Counting characters as a proxy for cost is wrong, and the error is largest exactly where you would least expect it.

Second, **the same characters cost different amounts in different languages**. Measured with GPT-2, an English sentence of 66 characters takes 15 tokens, while a Chinese sentence of 33 characters takes 63 tokens — roughly 0.23 tokens per English character against 1.9 tokens per Chinese character. A 14-character Chinese sentence, "你好，请问我的订单到哪里了？", takes 31 tokens. Any budget that counts characters is mispricing Chinese text by nearly an order of magnitude. Count tokens with the actual tokenizer, or do not count at all.

![Scissors cutting "unbelievable!" into five pieces and a Chinese sentence into 31 tiny pieces](../../docs/diagrams/textbook/04-tokenizer-scissors.svg)
**Figure 4.2.** Tokenization cuts text into pieces, and the price is per piece, not per character. "unbelievable!" costs 5 GPT-2 tokens; the 14-character Chinese sentence costs 31, because GPT-2 cuts each Chinese character into about 2–3 byte-level tokens. Counts measured with the GPT-2 tokenizer.

Third, **the JSON wrapper costs tokens too**. The message `{"role":"user","content":"Where is my order?"}` is 13 tokens, of which only 5 are the question itself. The other 8 are structure: braces, quotes, field names, punctuation. Structured output is not free, and its cost grows with the schema.

Now the scoring step, with logits `[2, 1]` for two candidate tokens. The softmax gives `[0.731059, 0.268941]` — measured, not rounded from a table. The first candidate is about 2.7 times as likely as the second, because $e^2 / e^1 = e \approx 2.718$. That ratio is the entire content of the two numbers: softmax converts differences in logits into ratios of probabilities.

The decoding step then picks a token — greedily the highest, or by sampling — appends it to the prefix, and repeats. Each new token is conditioned on everything before it, including the tokens just generated. That is the autoregressive loop, and Section 7 writes it as a formula.

The validation step is where the chapter's lab lives. The parser accepts `{"intent":"billing","confidence":0.9}` and returns it unchanged. It rejects a dozen variations, each for a different reason, and Section 5 walks through them. Notice what the validation step does not do: it does not check whether the intent is right, whether the confidence is honest, or whether a refund is permitted. Those are separate decisions, made by separate code, with separate evidence.

<a name="chapter-section-4"></a>

## 4. Building the validator

Here is the complete validator. It is thirteen lines long, and you should read every one of them, because there is nothing else hiding behind it — no schema library, no generated code, no magic.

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

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`json.loads(text)` decodes the text, exactly as Lesson 01's parser does. The same two failures are caught — a `TypeError` for non-text input, a `json.JSONDecodeError` for malformed JSON — and both are re-raised as `ValueError("invalid JSON")` with the cause preserved. The decode gate has not changed. What changes is what comes after it.

`if not isinstance(obj, dict) or set(obj) != {"intent", "confidence"}` is the schema gate. It is the same exact-keys comparison as Lesson 01, with different keys: the contract here is `intent` and `confidence`, nothing else. An extra field is rejected, a missing field is rejected, and a list is rejected. **A schema is a contract about shape, and exact keys are what make two readers agree.**

`v = obj["confidence"]` binds the value once, so the three checks that follow all read the same value. That is a small thing, and it matters: without the binding, each check would re-read the dictionary, and a reader skimming the code would have to verify that all three reads mean the same thing.

`if obj["intent"] not in ("billing", "shipping", "other") or type(v) not in (int, float) or not 0 <= v <= 1` is the values gate, and it is three checks in a deliberate order. First the intent: it must be one of exactly three strings. `refund` is rejected, `Billing` is rejected, an empty string is rejected.

Then the type: `type(v) not in (int, float)` — and note it is `type(v)`, not `isinstance`. That distinction is the whole point of this line, and Section 5 explains why. Then the range: `0 <= v <= 1`, a chained comparison that rejects 2, rejects -0.1, and — because comparisons with `NaN` are always false — rejects `NaN` and infinity too, without a special case.

`return obj` returns the decoded object unchanged. Compare this with Lesson 01, which built a fresh record. Here the contract allows returning the object as decoded, because the schema gate already guarantees it contains exactly the two accepted fields and nothing else. The two parsers make different choices for different reasons, and Section 10 compares them directly.

### The softmax, in code

The validator checks the output. The softmax produces the probabilities the output came from. Here is the minimal implementation, with the numerical-stability step that matters:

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

Measured output:

```text
0.5 [0.867, 0.117, 0.016]
1.0 [0.665, 0.245, 0.09]
2.0 [0.506, 0.307, 0.186]
```

`m = max(scaled)` is the stability step. Subtracting the largest logit before exponentiating keeps every exponent argument at or below zero, so `math.exp` can never overflow. Without it, `math.exp(1000)` raises `OverflowError: math range error` — measured. With it, the shift cancels exactly in the division, so the probabilities are unchanged: `softmax([2, 1])` and `softmax([1002, 1001])` both return `[0.7310585786300049, 0.2689414213699951]`, identical to the last digit. Section 8 proves why.

### Trying it with the lab tests

The lab tests in [test_lab.py](test_lab.py) state the contract as checks:

```python
assert m.parse_triage('{"intent":"billing","confidence":0.9}')["intent"] == "billing"
for v in ['true','NaN','2','"0.8"']:
    with self.assertRaises(ValueError): m.parse_triage('{"intent":"billing","confidence":'+v+'}')
```

One acceptance, four rejections. The acceptance checks the intent field of a valid output. The rejections cover a boolean, a `NaN`, an out-of-range number, and a string — four different ways a confidence value can be wrong, each caught by a different part of the values gate. Run them with `python scripts/check.py 04-llm-foundations --exercise` for your implementation and `python scripts/check.py 04-llm-foundations` for the reference. Both must pass.

### What this code is not

This is not a model. Nothing here generates text or assigns probabilities. This is not a semantic check: it cannot tell a correct classification from a wrong one. And this is not authorization: it cannot grant a refund, and a confidence of 0.99 does not change that.

That spareness is the point. When you later use a real structured-output system, it will do many things at once: constrain generation, repair malformed output, validate against a schema. Each of those features will be easier to understand because you have already seen the thirteen lines underneath. Systems add convenience. They do not change the three gates.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A validator that only works when the model cooperates is a demo. The interesting part of the design is what it refuses, because a runtime meets far more malformed, misleading, and overconfident output in production than clean output. There are four failure families, and one silent danger that no error message will catch.

**Wrong syntax.** The text is not JSON at all: `not json`, a missing bracket, a truncated stream. The decoder raises, the parser converts it to `invalid JSON`, and nothing else happens. This is the easy family. The failure is loud, the cause is obvious, and no downstream code ever sees the input. A repair loop that tries to fix truncated JSON has a bounded budget — it never executes partially generated JSON, and it never lets the model grant permission while being repaired.

**Wrong schema.** The text is valid JSON, but the value is not a triage record: a missing `confidence`, an extra field, an intent of `refund`. The schema gate rejects all of them with `invalid schema`. The extra-field case is the important one. A model that adds `"reason": "customer is angry"` has added information the contract did not ask for, and a permissive validator that ignored it would accept the record while a different component, reading the same text, might act on the reason. **Exact keys are what keep two readers of the same output from disagreeing about what it meant.**

**Wrong values.** The shape is right but a value is wrong. Each row below is a real run of [solution.py](solution.py), not a prediction.

| Confidence value | Outcome | Which check catches it |
|---|---|---|
| `0` | Accept | In range |
| `1` | Accept | In range |
| `1.0` | Accept | In range |
| `true` | Reject: `invalid values` | `type(v) not in (int, float)` |
| `false` | Reject: `invalid values` | `type(v) not in (int, float)` |
| `"0.8"` | Reject: `invalid values` | `type(v) not in (int, float)` |
| `NaN` | Reject: `invalid values` | `0 <= v <= 1` is false for `NaN` |
| `Infinity` | Reject: `invalid values` | `0 <= v <= 1` is false for infinity |
| `2` | Reject: `invalid values` | `0 <= v <= 1` |
| `-0.1` | Reject: `invalid values` | `0 <= v <= 1` |

Three things in this table deserve attention.

First, **the boolean case is why the check uses `type(v)`, not `isinstance`**. In Python, `bool` is a subclass of `int`: `isinstance(True, int)` is `True`, while `type(True) is int` is `False` — both measured. A check written with `isinstance(v, (int, float))` would accept `true` as the number 1. The exact-type check closes that hole. It is a one-word difference in the code and a real difference in the contract: a boolean is not a number, even though Python's type hierarchy says it is a kind of integer.

Second, **the `NaN` and `Infinity` cases are why the range check is written as a chained comparison**. Python's default `json.loads` accepts the nonstandard constants `NaN` and `Infinity`, so successful decoding is not strict standards compliance — the decoder's acceptance proves nothing about the value. But `0 <= float('nan') <= 1` is `False`, measured, because every comparison with `NaN` is false.

And `0 <= float('inf') <= 1` is `False`, measured. The range check rejects both without a special case, which is exactly the kind of accidental robustness that is worth knowing about — and worth testing, because it is accidental.

Third, **the boundary values 0 and 1 are accepted**. A confidence of exactly 0 means "certainly not this intent" and a confidence of exactly 1 means "certainly this intent", and both are legitimate numbers in the range. A validator that rejected the endpoints would be inventing a narrower contract than the one it claims to enforce. Boundaries are part of the contract. Test them.

**Wrong meaning.** The shape is right, the values are in range, and the answer is still wrong. A shipping question classified as `billing` with confidence 0.99 passes every gate in this chapter — `parse_triage` accepts it, because `billing` is allowed and 0.99 is in range. The classification is incorrect for the task, and no value in the JSON grants refund authority.

This is the most important failure family in the chapter, and it is the one the validator cannot detect. It needs independent evaluation against labeled data, and independent authorization before any effect.

**The silent danger: duplicate keys.** Python's default decoder keeps the last value when a key repeats. Measured: `{"intent":"billing","confidence":0.9,"confidence":0.1}` is accepted with confidence 0.1. One input, two readings — a reader that keeps the first value sees 0.9, this parser sees 0.1. If two services interpret duplicate keys differently, validation and execution can disagree about the same bytes. That is why the strict-input extension from Lesson 01 rejects duplicate keys outright, instead of letting the decoder pick a winner silently.

> **Common mistake.** Treating a high confidence as evidence. A confidence of 0.99 is a number the model produced about its own output. It is not a measurement of correctness, and it is not permission. If 100 predictions carry confidence 0.9 but only 60 are correct, the mean confidence exceeds the observed accuracy by 0.3 — measured as a calibration gap of 0.30000000000000004 on exactly that fixture. Section 8 makes the calibration arithmetic precise. Until calibration is measured on labeled held-out samples, a confidence number is a claim about the model, not about the world.

One more detail deserves a second look: the validator returns `obj` unchanged, while Lesson 01's parser built a fresh record. Both are defensible, for different reasons. Lesson 01's parser sits at an ingress boundary where the input object could carry aliases and extra fields, so it rebuilds. This validator's schema gate already guarantees exactly two fields, so the decoded object is already the record.

The difference is not sloppiness; it is the contract deciding what construction is needed. When the schema is exact, the decoded object is safe to return. When it is not, rebuild.

<a name="chapter-section-6"></a>

## 6. The hard question: does a valid answer prove anything?

So far the failures have been loud: bad syntax raises, bad values raise. But there is a quieter failure, and it is the hardest one in this chapter. What if the output is perfectly valid — correct syntax, correct schema, values in range — and still proves nothing? How do you tell a right answer from a well-formed wrong one?

Consider the four layers of correctness. Each layer asks a different question, and each question needs different evidence.

| Layer | Question | Failure example | What proves it |
|---|---|---|---|
| Syntax | Valid JSON? | Missing bracket | The decoder |
| Schema | Correct fields, types, ranges? | `confidence=2` | The validator |
| Semantics | Correct task interpretation? | Shipping classified as billing | Labeled evaluation |
| Authority | Is the action permitted? | Refund without approval | Authorization, separately |

![Four stacked sieves with a JSON ball caught in the third and a key beside the fourth](../../docs/diagrams/textbook/04-validation-sieves.svg)
**Figure 4.3.** Four layers of correctness, each catching its own failure: syntax and schema are checked by the decoder and the validator, semantics needs labeled evaluation, and authority needs a separate permission check — the key. A ball that passes the first two sieves can still be caught by the third.

Read the last column as a list of evidence. The decoder proves syntax. The validator proves schema. Nothing in this chapter proves semantics — that needs labeled data, an independent judge, and a measured accuracy. And nothing in this chapter proves authority — that needs a permission check against the actor, the action, and the current state. **Each layer's evidence comes from outside the layer.** A validator cannot prove semantics by reading the JSON more carefully, and a confidence number cannot prove authority by being larger.

The calibration gap makes this concrete. Take ten predictions, each carrying confidence 0.9, of which six are correct. The mean confidence is 0.9, the observed accuracy is 0.6, and the gap is $|0.9 - 0.6| = 0.3$ — measured by running the gap function on exactly that fixture, returning 0.30000000000000004.

The same gap appears at larger scale: 100 predictions at 0.9 with 60 correct also give 0.3. The gap is a property of the group, not of any single prediction, and it does not establish a universal property of predictions at 0.9. It establishes one thing: on this group, the model was overconfident by 0.3, and any decision that treated 0.9 as "90% likely correct" would have been wrong by that much.

So when is a valid answer enough? The rule is simple, and it is worth memorizing:

> **Key idea.** A valid answer is enough for the next parsing step, and for nothing else. It qualifies the output to be read by code. It does not qualify the content to be believed, and it does not qualify the action to be taken. Belief needs evaluation; action needs authorization. The validator's job ends at the shape of the text.

That is also why constrained generation — forcing the model to produce valid JSON — improves syntax and schema adherence without proving semantic or business correctness. The constraint shapes the characters. It does not shape the truth. A model that is forced to emit valid JSON can still emit a confidently wrong intent, and the JSON will be beautiful. Beauty is not evidence.

Production needs the layers this chapter separates. A schema validator for syntax and shape. An evaluation suite with labeled cases for semantics, reporting parse rate, schema compliance, and task correctness as separate denominators — because a model can score 100% on parsing and 60% on the task, and the aggregate hides it.

A calibration measurement across labeled held-out samples, with discrimination and error categories, not a single gap number. And an authorization check that never reads its answer from the model output. The exercises design the temperature experiment that measures the first three.

<a name="chapter-section-7"></a>

## 7. From code to a probability model

Up to now we have talked about the model as a black box that produces text. It is useful to step back and describe it as a probability model, because the probability model makes the design's promises explicit — and explicit promises can be tested.

An autoregressive model defines the probability of an answer $y$ given an input $x$ as a product of conditional probabilities, one per token: $P(y|x) = \prod_{t=1}^{T} P(y_t|x, y_{<t})$, where $P(y|x)$ is the probability of the whole answer $y$ given the input $x$, $T$ is the number of tokens in the answer, $y_t$ is the token at position $t$, and $y_{<t}$ is all the tokens before position $t$.

Each factor is the probability of one token given everything before it. Generate a token conditioned on the input, append it to the prefix, then repeat. That is the whole generation loop, stated as a formula.

Work it out for numbers you can feel. A toy model generates three tokens with conditional probabilities 0.8, 0.5, and 0.25. The sequence probability is $P(y|x) = 0.8 \times 0.5 \times 0.25 = 0.1$, measured as exactly 0.1. Add a fourth token with probability 0.5, and the sequence probability halves to 0.05 — not because the answer got worse, but because it got longer. **Every token multiplies the probability by a number below 1, so longer sequences almost always have lower probability.** That is why sequence probability cannot be compared across answers of different lengths without accounting for length, and why the exercises ask you to compute both the product and its logarithm.

The logarithm turns the product into a sum: $\log P(y|x) = \sum_t \log P(y_t|x, y_{<t})$, where $\log P(y|x)$ is the log-probability of the whole answer, and each term $\log P(y_t|x, y_{<t})$ is the log-probability of one token given its prefix. The sum is the reason log-probabilities exist: products of many small numbers underflow, while sums do not.

Measured: $0.9^{1000}$ computed as a product is $1.7478712517226966 \times 10^{-46}$, and computed as $\exp(1000 \times \log 0.9)$ it is $1.7478712517226825 \times 10^{-46}$ — the same to fifteen significant digits, with the log-sum version safe at lengths where the product would vanish. For the three-token example, $\log(0.1) = -2.3025850929940455$, measured, and for the exercise's 0.6, 0.5, 0.2 sequence, the product is 0.06 and its natural logarithm is $-2.8134107167600364$.

A policy $\pi(a|s)$ describes the probability of each action given the state, and the decoding algorithm is a policy over tokens: given the prefix, it assigns a probability to each candidate and chooses one. Greedy decoding picks the highest-probability token at each step. Temperature sampling reshapes the distribution first and then samples.

Top-k keeps the $k$ highest candidates and renormalizes. Top-p keeps the smallest set of highest-probability candidates that reaches a threshold, then renormalizes. Section 10 compares them, because the choice of decoding algorithm is a design decision with measurable consequences, not a default to accept blindly.

> **Common mistake.** Treating sequence probability as the probability that the answer is correct. The product $P(y|x)$ measures how expected the text is under the model. A fluent false statement can have high likelihood, and a clumsy true statement can have low likelihood. Correctness is a property of the answer against the world; likelihood is a property of the text against the model. Confusing the two is how a confident hallucination becomes a trusted fact. Evaluation measures correctness. The probability measures expectedness. They are different numbers, and this chapter keeps them apart.

<a name="chapter-section-8"></a>

## 8. The mathematics of logits

Everything so far has been about one output, a handful of tokens. Now step back and ask what the numbers mean. The answer is three pieces of arithmetic, and together they explain why the validator looks the way it does.

Start with the softmax. A model produces real-valued scores for candidate vocabulary tokens, and the softmax converts scores to probabilities: $p_i = \frac{\exp(z_i)}{\sum_j \exp(z_j)}$, where $p_i$ is the probability of candidate token $i$, $z_i$ is the logit (score) of candidate $i$, $\exp$ is the exponential function, and the sum in the denominator runs over all candidate tokens $j$. The numerator is the weight of one candidate; the denominator is the total weight of all candidates; the ratio is a probability, between 0 and 1, with all candidates summing to 1.

Work it out for logits $[2, 1]$, the editorial question for this lesson. Subtract 2, the largest logit: the weights become $[1, e^{-1}]$, which is $[1, 0.367879]$. Their sum is $1.367879$. The probabilities are $1 / 1.367879 \approx 0.731$ and $0.367879 / 1.367879 \approx 0.269$. Measured exactly: $[0.7310585786300049, 0.2689414213699951]$. The subtraction is the stability step from Section 4, and the reason it works is the shift invariance the next paragraph proves.

**Shift invariance.** Adding the same constant $c$ to every logit leaves the probabilities unchanged. The numerator becomes $\exp(z_i + c) = \exp(z_i) \cdot \exp(c)$, and the denominator becomes $\sum_j \exp(z_j + c) = \exp(c) \cdot \sum_j \exp(z_j)$. The factor $\exp(c)$ appears in both and cancels. Measured: `softmax([2, 1])` and `softmax([1002, 1001])` return identical values to the last digit.

In practice, subtract the largest logit so every exponent argument is nonpositive — that is the `m = max(scaled)` line — and the computation can never overflow, because $\exp$ of a nonpositive number is at most 1. Without the shift, $\exp(1000)$ raises `OverflowError: math range error`, measured. With it, the arithmetic is safe for any finite input.

Second, temperature. Temperature rescales the logits before the softmax: $p_i(T) = \frac{\exp(z_i / T)}{\sum_j \exp(z_j / T)}$, where $p_i(T)$ is the probability of candidate $i$ at temperature $T$, $z_i$ is the logit of candidate $i$, and $T$ is the temperature, a positive number. For $T > 0$, a lower temperature concentrates probability on the highest logits, and a higher temperature flattens the distribution toward uniform.

Measured on logits $[2, 1, 0]$:

| Temperature $T$ | Token A: logit 2 | Token B: logit 1 | Token C: logit 0 |
|---:|---:|---:|---:|
| 0.5 | 0.867 | 0.117 | 0.016 |
| 1.0 | 0.665 | 0.245 | 0.090 |
| 2.0 | 0.506 | 0.307 | 0.186 |

At $T = 0.5$, the top token holds 86.7% of the probability. At $T = 2.0$, it holds 50.6%, and the bottom token has risen from 1.6% to 18.6%. The extremes confirm the shape: at $T = 0.1$, the distribution is $[1.0, 0.0, 0.0]$ to three decimals — nearly deterministic — and at $T = 10$, it is $[0.3672, 0.3322, 0.3006]$ — nearly uniform over three candidates.

Temperature is a knob on concentration, not on correctness. A low temperature does not guarantee factual accuracy; it may consistently reproduce the same mistake.

![Three bar charts for the same three tokens at cold, warm, and hot temperatures, melting flat](../../docs/diagrams/textbook/04-temperature-bars.svg)
**Figure 4.4.** The same three tokens (logits [2, 1, 0]) at T = 0.5, 1.0, 2.0. The top token falls from 86.7% to 66.5% to 50.6% as the bars melt flat. Values computed analytically from the softmax formula in Section 8, not measured from a live model.

For the deep dive's two-logit example, logits $[2, 0]$ give a first-token probability of 0.881 at $T = 1$ and 0.731 at $T = 2$ — measured as $0.8807970779778823$ and $0.7310585786300049$. The same pair of numbers, the same formula, the same direction: hotter means flatter.

Now the assumptions, because they matter as much as the formulas. The softmax derivation assumed the logits are finite — an infinite logit breaks the shift, and the code's `max` would propagate it. The temperature formula assumed $T > 0$; at $T = 0$ the division is undefined, and greedy decoding is the limit, not the value.

And the sequence-probability product assumed each factor is the model's conditional probability given the true prefix — during generation, the prefix contains the model's own earlier tokens, so an early error compounds through every later factor. None of these assumptions is hidden. They are the conditions under which the formulas hold, and Section 12 asks you to state them from memory.

<a name="chapter-section-9"></a>

## 9. The cost of context

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what a context window costs, and what happens when the budget runs out.

Consider an abstract total window of 8,192 tokens, with a teaching allocation:

| Component | Teaching token count |
|---|---:|
| System policy and tool definitions | 1,800 |
| Current question | 200 |
| Relevant history | 1,200 |
| Retrieved evidence | 3,000 |
| Output reserve | 1,000 |
| Unused | 992 |

The parts sum to 7,200 tokens, leaving 992 unused out of 8,192 — measured by arithmetic on the table, not by a model call. Three things in this table deserve attention.

First, **the evidence dominates**. Retrieved evidence at 3,000 tokens is the largest single component, larger than the system prompt, the history, and the question combined. Adding one more document to the evidence is the most expensive decision in the budget, and it is the decision most often made casually. Retrieval quality is a budget decision, not just a relevance decision.

Second, **the output reserve is a cost, not a leftover**. The 1,000 tokens reserved for generation are tokens the model cannot spend on input. A window that is full of input has no room to answer, and a model that runs out of output space truncates its answer mid-JSON — which is how a perfectly good triage decision becomes a syntax error. Reserve generation capacity in advance, or the validator will reject the model's best work for a reason that has nothing to do with the model.

Third, **real APIs may constrain input and output separately**. The table assumes a simplified combined cap; actual serialization and billing follow the model contract. A window of 8,192 tokens on one provider is not the same budget as 8,192 on another, because the counting, the reservation rules, and the billing all differ. Count tokens with the actual tokenizer and the actual request format, or do not count at all.

The tokenizer measurements from Section 3 put prices on the same budget. The GPT-2 vocabulary holds 50,257 tokens. An English sentence of 66 characters costs 15 tokens; a Chinese sentence of 33 characters costs 63. The JSON wrapper around a five-token question costs 8 more tokens. A budget written in characters misprices every language except the one it was written for, and a budget written without the wrapper misprices every structured call. **Token budgets are tokenizer budgets.** The only honest way to state one is to name the tokenizer and show the count.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-token cost, repeated across a window, becomes a structural problem. The response is also the same in both cases: do not just try harder. Change the structure — subtract before exponentiating, reserve output before filling input, retrieve selectively instead of dumping everything into the window. That is what agent engineering is, already, in the fourth chapter.

<a name="chapter-section-10"></a>

## 10. Greedy, sampling, top-k, top-p

Four decoding strategies deserve a fuller treatment now that you have seen the softmax working, because choosing between them is the first generation decision in any agent project, and it is easy to get wrong.

**Greedy** picks the highest-scoring token at each step. It is deterministic, reproducible, and cheap: no sampling, no seed, no variance. Its weakness is the one from Section 7: it can miss a better full sequence. A toy case makes it concrete. At step one, token A has probability 0.6 and token B has 0.4.

Greedy picks A. But A's continuation has probability 0.1, while B's continuation has probability 0.9. The full-sequence probabilities are $0.6 \times 0.1 = 0.06$ for the greedy path and $0.4 \times 0.9 = 0.36$ for the other — the greedy choice leads to a sequence six times less likely overall. Greedy optimizes each step; the sequence is what matters.

**Temperature sampling** samples from the temperature-scaled distribution. It adjusts concentration: lower temperature concentrates, higher temperature flattens, as Section 8 measured. Its weakness is variance: the same prompt can produce different outputs, which makes evaluation noisy and debugging harder. Use it when diversity is the goal, and record the seed and the model version so the comparison measures the algorithm rather than the luck of a particular sample.

**Top-k** retains the $k$ highest candidates and renormalizes. It limits the candidate set to a fixed size, which bounds the weirdness: the model can never sample the 10,000th candidate. Its weakness is rigidity: when the distribution is flat, the top $k$ may include near-junk, and when it is sharp, the top $k$ may include candidates far below the leader.

**Top-p** retains the smallest set of highest-probability candidates that reaches a threshold probability, then renormalizes. The candidate count adapts: sharp distributions keep few candidates, flat distributions keep many. Its weakness is opacity: the number of candidates changes from step to step, which makes the behavior harder to reason about than a fixed $k$.

These four compose. Temperature reshapes the distribution; top-k or top-p truncates it; sampling picks from what remains. Greedy is the limit of temperature approaching zero. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Use greedy when the answer must be reproducible — structured output, classification, evaluation. Use sampling when the answer benefits from diversity — drafting, brainstorming, exploration. Use top-k or top-p to bound the sampling, and record the temperature, the truncation, and the seed, because a decoding choice you cannot reproduce is a result you cannot defend.

The common failure is the reverse: sampling for a classification task and then wondering why the accuracy varies between runs, or using greedy for a creative task and then wondering why every answer reads the same. The decoding algorithm is part of the system, not a default. Choose it for the task, and say so in the report.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "Tokens are words."** No. A token is a unit of a specific tokenizer. `"unbelievable!"` is five GPT-2 tokens, `"A100"` is two, and a 33-character Chinese sentence is 63 tokens. Counting characters as model cost misprices text by nearly an order of magnitude across languages. Count tokens with the actual tokenizer.

> **Misunderstanding 2 — "High probability means true."** No. Probability measures what the model expects to see next, not what is true. A fluent false statement can have high likelihood, and the sequence probability falls with every token added, so longer answers look less probable without being worse. Correctness is measured by evaluation, not by likelihood.

> **Misunderstanding 3 — "Low temperature means accurate."** No. Low temperature means concentrated: the same tokens, more deterministically. It may consistently reproduce the same mistake. Temperature is a knob on concentration, and Section 8 measured the knob turning from 86.7% to 50.6% on the top token. Accuracy is a property of the model and the task, not of the knob.

> **Misunderstanding 4 — "Valid JSON means a correct answer."** No. Valid JSON means the syntax parses. A shipping question classified as `billing` with confidence 0.99 passes every gate in this chapter and is still wrong. Schema compliance, semantic correctness, and authorization are separate denominators, and a model can score 100% on the first while failing the others.

> **Misunderstanding 5 — "Confidence is calibration."** No. Confidence is a number the model produced. Calibration is a measured relationship between that number and observed accuracy, on labeled held-out samples. Ten predictions at 0.9 with six correct have a gap of 0.3 — measured — and until that gap is measured, the number is a claim about the model, not about the world.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing a probability by hand before trusting it.

### Q1 · Beginner: sequence probability

**Question.** Three conditional token probabilities are 0.6, 0.5, and 0.2. Calculate the sequence probability and its natural logarithm.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Multiply the three conditionals: $0.6 \times 0.5 \times 0.2 = 0.06$. The natural logarithm is $\ln(0.06) \approx -2.8134$, measured as $-2.8134107167600364$. Adding another token of probability 0.5 gives $0.03$ — the product halves — but that does not establish a worse answer: length and task matter, and a longer answer is not a worse answer just because its product is smaller.

**Answer.** $0.06$, and $\ln(0.06) \approx -2.8134$.

**What this teaches.** Sequence probability is a product, so it falls with every token, and the logarithm turns the product into a sum that does not underflow. Never compare raw sequence probabilities across answers of different lengths without accounting for length.

</details>

### Q2 · Calculation: softmax and proof

**Question.** Logits $[2, 1]$ give what softmax probabilities? Does a valid JSON answer prove the returned order status?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Subtract 2, the largest logit: the weights are $[1, e^{-1}]$, which is $[1, 0.367879]$. Their sum is $1.367879$. The probabilities are $1 / 1.367879 \approx 0.731$ and $0.367879 / 1.367879 \approx 0.269$. Measured exactly: $[0.7310585786300049, 0.2689414213699951]$. JSON only establishes that the syntax parses; the value may be invented or unauthorized.

**Answer.** Approximately $[0.731, 0.269]$. No: a valid JSON answer proves nothing about the order status. Validate the schema, fetch the authoritative state, and check the evidence separately.

**What this teaches.** The softmax is a ratio of exponentials, and the shift invariance is what makes it computable. And a parseable answer is not a true answer — the validator's job ends at the shape of the text, and the truth lives in the environment.

</details>

### Q3 · Coding: add boundary tests

**Question.** Accept confidence values of zero and one, and reject `false` and `Infinity`. Write the test.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The boundaries 0 and 1 are legitimate numbers in the range, so they must be accepted. `false` is a boolean, caught by the exact-type check. `Infinity` is accepted by Python's default decoder as a nonstandard constant, but fails the chained range comparison. The test:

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

Add this method to `LabTests` in [test_lab.py](test_lab.py). Note what the test does not check: it does not check the error messages, because the message text is a diagnostic aid, not part of the contract. It checks acceptance and rejection, which is the contract.

**What this teaches.** Boundaries are part of the contract, and they are the values most likely to be wrong. A test that names 0, 1, `false`, and `Infinity` pins down four different behaviors: the endpoints are in, the boolean is out by type, and the infinity is out by range. Without it, a future edit could narrow the range or switch to `isinstance` and nothing would catch it.

</details>

### Q4 · Intermediate: single-bin calibration gap

**Question.** Ten predictions carry 0.9 confidence; six are correct. What is the calibration gap for this group?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The mean confidence is 0.9. The observed accuracy is $6 / 10 = 0.6$. The gap is the absolute difference: $|0.9 - 0.6| = 0.3$. In code:

```python
def calibration_gap(probabilities, labels):
    if not probabilities or len(probabilities) != len(labels):
        raise ValueError("invalid samples")
    return abs(sum(probabilities) / len(probabilities)
               - sum(labels) / len(labels))

assert abs(calibration_gap([0.9] * 10, [1] * 6 + [0] * 4) - 0.3) < 1e-9
```

Measured, the function returns 0.30000000000000004, which is 0.3 up to floating-point noise — the assertion's tolerance of $10^{-9}$ absorbs it. The same fixture at 100 predictions, 60 correct, returns the identical 0.30000000000000004.

**What this teaches.** This computes one group's gap, not general multi-bin expected calibration error. Multiple bins require sample-count weighting; see Lesson 85. A single gap number is a diagnostic for one group, not a property of the model. Measure calibration across labeled held-out samples, along with discrimination and error categories.

</details>

### Q5 · Expert: what changes with temperature?

**Question.** How would you establish how temperature changes the triage behavior?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze the classification set, the model version, the prompt, and the output schema. Compare repeated generations at $T = 0.5$, $1$, and $2$. For each temperature, report four metrics as separate denominators: the schema-valid rate, the fraction of outputs meeting the contract; the classification accuracy, the match with independent labels; the calibration, confidence against observed correctness; and the cost, tokens and latency.

Keep the questions and the call counts fixed, use a stable parser, and count invalid outputs as end-to-end failures while separately reporting conditional accuracy on valid outputs. Repeat the sampling and record the model version, the temperature, and the seeds if supported. Use paired comparisons, so the comparison measures the temperature rather than the luck of a particular sample.

**Limits.** This experiment requires a live model and has not been run in this repository. Do not report toy softmax values as measured model performance — the temperature table in Section 8 is analytical, computed from three logits, not a benchmark. A detector tuned on synthetic values can still fail on a live model with variable latency and ambiguous errors. Production requires online evaluation against service-level objectives, which no frozen suite can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A tokenizer converts text to IDs — five GPT-2 tokens for `"Where is my order?"`, sixty-three for a 33-character Chinese sentence — and a model produces logits for the next token conditioned on the prefix. Softmax turns logits into a distribution, $p_i = \frac{\exp(z_i)}{\sum_j \exp(z_j)}$, and the shift invariance is what makes it computable: subtracting the largest logit changes nothing and prevents overflow.

Temperature rescales the logits, moving the top token from 86.7% at $T = 0.5$ to 50.6% at $T = 2.0$, which changes concentration, not correctness. A sequence probability is a product of conditionals, so it falls with every token, and the logarithm turns it into a sum that does not underflow.

Structured output constrains the syntax, not the truth or the authorization: a shipping question classified as `billing` with confidence 0.99 passes every gate and is still wrong. And a confidence of 0.9 against 60% accuracy is a calibration gap of 0.3 — measured — which is why belief needs evaluation and action needs authorization, separately.

**Self-check.** Can you compute a softmax by hand, including the shift, and explain why the shift changes nothing? Can you explain why a valid JSON answer does not prove an order status, and what evidence would? Can you write a boundary test, add it to the suite, and show it failing on a validator that uses `isinstance` instead of `type`?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 04-llm-foundations --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into autoregression, semantic correctness, and the layered experiment. Lesson 05 turns the validated output into a tool call — the point where a probability becomes an action.
