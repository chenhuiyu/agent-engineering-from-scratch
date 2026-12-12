# LLMs, tokens and structured outputs

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/04-llm-foundations/notebook.ipynb)

[中文讲义](README.zh-CN.md) · [Previous lesson](../03-async-resilience/) · [Course home](../../README.md) · [Next lesson](../05-tool-calling/)

**Level:** Foundation · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/03-llm.md)

## 1. Learn the foundations

An autoregressive language model predicts a distribution for the next token given preceding tokens. Sampling selects a token; generation repeats until a stop condition. Tokens are not words. Context length includes instructions, history, tools and generated output. Temperature changes the sampling distribution but does not guarantee factuality. A chat interface encodes roles and content; structured generation can constrain shape but cannot guarantee semantics. Separate parsing, validation and business authorization.

Figure: the model proposes structured output, but parsing, validation and authorization are separate steps the app owns.

![LLMs, tokens and structured outputs — diagram](../../docs/diagrams/mermaid/04-llm-foundations.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Prompt"] --> B["Model"]
    B --> C["Structured output"]
    C --> D["Parse"]
    D --> E["Validate schema"]
    E --> F["Authorize action"]
    F -->|"allowed"| G["Execute"]
    F -->|"denied"| H["Refuse"]
```
</details>

## 2. Walk through a concrete example

A triage model returns JSON with intent and confidence. The runtime must validate allowed intent values and finite confidence in [0,1]. Even valid high-confidence output is not evidence that a refund is permitted. Use an injected fake model in offline tests, then compare real model outputs with a fixed eval set.

Figure: instructions, history, retrieved facts and tool schemas all share one budget, and output space must be reserved up front.

![What counts toward the context budget — diagram](../../docs/diagrams/mermaid/04-llm-foundations-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Context budget"] --> B["System instructions"]
    A --> C["Conversation history"]
    A --> D["Retrieved facts"]
    A --> E["Tool schemas"]
    A --> F["Reserved output space"]
    B --> G["One model call"]
    C --> G
    D --> G
    E --> G
    F --> G
```
</details>

## 3. Read and run the example

The reference implementation is in [solution.py](solution.py). Read it line by line and predict the output for the examples in [test_lab.py](test_lab.py) before running them.

```bash
# From the repository root
python -m unittest discover -s lessons/04-llm-foundations -p 'test_lab.py' -v
```

## 4. Hands-on lab

Implement parse_triage(text), requiring exactly intent and confidence, with intent in billing, shipping, other and a finite number from zero to one (not bool).

1. Open [exercise.py](exercise.py). Implement the contract without copying the reference solution.
2. Run the same acceptance tests against your work:

```bash
python scripts/check.py 04-llm-foundations --exercise
```

3. Add at least two negative or boundary cases to the tests. Compare your approach with the reference only after attempting the lab.

## 5. Stretch assignment

Compare three temperatures and track schema-valid rate and classification accuracy separately. Do not use confidence as a calibrated probability without testing.

Figure: intent must be billing, shipping or other and confidence a finite number in [0,1], not a bool; even valid high-confidence output is not permission to refund.

![Validating triage output, then authorizing separately — diagram](../../docs/diagrams/mermaid/04-llm-foundations-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Model JSON: intent, confidence"] --> B["Parse"]
    B --> C["intent in billing, shipping, other?"]
    C -->|"no"| D["Reject"]
    C -->|"yes"| E["confidence finite in 0 to 1, not bool?"]
    E -->|"no"| D
    E -->|"yes"| F["Valid output"]
    F --> G["Authorization is separate"]
    G --> H["High confidence is NOT permission"]
    F --> I["Refund needs business approval"]
```
</details>

## 6. Check your understanding

- Explain the core mechanism without using a framework name. Draw the input, state, output and failure path.
- Which assumption does this toy implementation make that would break at production scale?
- How would you measure correctness, latency and failure recovery? Give one concrete test case for each.

## 7. Further study (primary references where possible)

- [OpenAI building agents](https://developers.openai.com/tracks/building-agents)
- [JSON Schema](https://json-schema.org/learn/getting-started-step-by-step)
- [Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/)

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Advanced engineering analysis

Separate syntactic validity, task correctness, and authorization. If 98% of outputs are valid and 80% of valid outputs are correct, the unconditional correct rate is at most 78.4% under that simplified accounting. Invalid cases belong in the denominator.

## Run it

Two ways to run this lesson: locally with `python scripts/check.py 04-llm-foundations` from the repository root, or click the **Open in Colab** badge at the top to run the interactive notebook in your browser — no setup needed. The notebook plots softmax probabilities at temperatures 0.7, 1.0 and 1.5 for one logit set, and the cost of 1,000 triage calls per model tier.
