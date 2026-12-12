<!-- landing-page -->
# Finite-language constrained decoding

[中文讲义](README.zh-CN.md) · [Textbook](TEXTBOOK.md) · [Deep dive](DEEP_DIVE.md) · [Course home](../../README.md)

**L2 · 90–180 min · Python 3.11+ standard library**

**Start here:** the full book-style chapter is [TEXTBOOK.md](TEXTBOOK.md). It works through one small language by hand, derives the mask, and ends with five worked exercises with full solutions. This page is only the landing page: what you will learn, how to run the lab, and where the files are.

## What you will learn

- How to decide, for any prefix, which tokens can still lead to a valid output.
- How masking and renormalization turn a model's distribution into one that only samples valid continuations.
- What the end-of-sequence token means, and when stopping is allowed.
- How to handle the dead end: a prefix no valid output can extend.
- Why masking before sampling is different from repairing output after the fact.
- How the cost of the mask scales with the size of the language, and what a trie changes.

## By the end you can

- Compute an allowed-next set by hand for a small finite language, including the cases where stopping is allowed and where nothing is allowed.
- Explain, in one sentence, why the mask must be applied before sampling.
- Implement the allowed-next function and its guard clauses so that they pass the lab tests.
- State what a runtime should do when the allowed set is empty, and what it must never do silently.
- Compare the naive scan against a trie lookup in terms of how each scales.
- Name one thing constrained decoding guarantees and one thing it does not.
- Work out the completion count for a small language and say what it tells you about the language.
- Trace the renormalization by hand and check that the probabilities still sum to one.

## How to read the chapter

First pass: Sections 1–4 of the textbook, then the lab in `exercise.py`. By the end of that pass you will have a working allowed-next function and a concrete sense of what can go wrong.

Second pass: Sections 5–9, then the deep dive. The mathematics in Sections 6 and 8 is the reason the code looks the way it does.

## How to run the lab

Work in [exercise.py](exercise.py) first, then check your work against [solution.py](solution.py). The tests live in [test_lab.py](test_lab.py).

```bash
python scripts/check.py 64-constrained-decoding --exercise
python scripts/check.py 64-constrained-decoding
```

The first command runs the tests against your implementation in `exercise.py`. The second runs them against the reference in `solution.py`. Both should pass.

## Files

- [TEXTBOOK.md](TEXTBOOK.md) — the full chapter: worked examples, derivations, and exercises with solutions.
- [exercise.py](exercise.py) — the lab: implement the allowed-next function.
- [solution.py](solution.py) — the reference implementation.
- [test_lab.py](test_lab.py) — the tests your implementation must pass.
- [DEEP_DIVE.md](DEEP_DIVE.md) — advanced reading: prefix validity, grammars, and semantic checks.

## Prerequisites

Lessons 01–04, especially LLM foundations (Lesson 04). No GPU, no API key, and no external packages are needed: the lab uses the Python standard library only.

## Next step

After the lab, read the [deep dive](DEEP_DIVE.md). Lesson 65 turns from choosing tokens to choosing the tokens themselves: how byte-pair encoding learns the vocabulary the mask will later constrain.

## Primary reading

- https://arxiv.org/abs/2312.07104
