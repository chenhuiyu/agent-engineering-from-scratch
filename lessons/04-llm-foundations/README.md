<!-- landing-page -->
# 04. LLMs, tokens and structured outputs

[中文](README.zh-CN.md) · [Course home](../../README.md) · [Previous](../03-async-resilience/README.md) · [Next](../05-tool-calling/README.md)

> **Read the full chapter:** [TEXTBOOK.md](TEXTBOOK.md) — the book-length version of this lesson, with the story, the definitions, the worked examples, the mathematics, and the exercises with full solutions. This page is only the landing page.

**Foundation · 120–150 minutes · Python 3.11+**

## Before you start

- Python 3.11 or later: check with `python --version`.
- Run all commands from the repository root, the directory that contains `scripts/check.py`.
- No API key, paid model, or GPU is needed for this lesson.

## What you will learn

- Turn text into tokens, and see why token counts depend on the tokenizer, not on characters.
- Turn logits into probabilities with the softmax, and say what temperature changes.
- Compute a sequence probability by hand, and say why it falls with every token.
- Budget a context window, including the output reserve.
- Validate structured model output — and say what validation cannot prove.
- Say what a confidence number can and cannot prove.

## Done when

- [ ] You can compute a softmax by hand, including the stability shift, and explain why the shift changes nothing.
- [ ] You can explain why a valid JSON answer does not prove an order status, and what evidence would.
- [ ] You can explain why temperature changes concentration, not correctness.
- [ ] Your implementation in [exercise.py](exercise.py) passes the lab tests.
- [ ] You have added one original boundary test of your own and watched it pass.

## Run the lab

Run the reference implementation's tests:

```bash
python scripts/check.py 04-llm-foundations
```

Run the same tests against your own implementation in [exercise.py](exercise.py):

```bash
python scripts/check.py 04-llm-foundations --exercise
```

Both commands run from the repository root. The first must pass before you start; the second must pass when your implementation is done.

## After the lab

- Read the [deep dive](DEEP_DIVE.md) for the advanced extension of this chapter.
- Continue to the next lesson when the lab tests pass.

## Files

| File | What it is |
|---|---|
| [TEXTBOOK.md](TEXTBOOK.md) | The full chapter: story, definitions, worked examples, mathematics, exercises with full solutions |
| [exercise.py](exercise.py) | Your implementation goes here — `parse_triage` |
| [solution.py](solution.py) | The reference implementation the tests check against |
| [test_lab.py](test_lab.py) | The lab tests: one acceptance, four rejections |
| [DEEP_DIVE.md](DEEP_DIVE.md) | Advanced reading: autoregression, semantic correctness, the layered experiment |

[Next → Tool calling and tool contracts](../05-tool-calling/README.md)
