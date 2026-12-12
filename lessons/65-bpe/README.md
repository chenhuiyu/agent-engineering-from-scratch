<!-- landing-page -->
# Byte-pair encoding: one merge step

[中文讲义](README.zh-CN.md) · [Textbook](TEXTBOOK.md) · [Deep dive](DEEP_DIVE.md) · [Course home](../../README.md)

**L1 · 90–180 min · Python 3.11+ standard library**

**Start here:** the full book-style chapter is [TEXTBOOK.md](TEXTBOOK.md). It counts weighted pairs by hand, derives the overlap rule, and works a four-merge chain end to end, ending with five worked exercises with full solutions. This page is only the landing page: what you will learn, how to run the lab, and where the files are.

## What you will learn

- How byte-pair encoding learns a vocabulary instead of fixing one in advance.
- How to count adjacent pairs weighted by word frequency.
- How a merge replaces non-overlapping occurrences, scanning left to right.
- Why an overlapping pair merges only once per pass, even when its count is higher.
- How ties are broken deterministically, and why training and encoding must agree on the rule.
- How the cost of training scales, and what incremental counting changes.

## By the end you can

- Compute weighted pair counts by hand for a small corpus and name the winning pair.
- Explain, in one sentence, why the pair count and the number of merges can differ.
- Implement one merge step and its guard clauses so that they pass the lab tests.
- Trace a short chain of merges and report the token count after each step.
- State what the terminal case returns and how a training loop should handle it.
- Name one thing BPE guarantees and one thing it does not.
- Work out the token count after each merge in a short chain and check it two ways.
- Explain why the merge list must be replayed in the order it was learned.

## How to read the chapter

First pass: Sections 1–4 of the textbook, then the lab in `exercise.py`. By the end of that pass you will have counted weighted pairs by hand and in code.

Second pass: Sections 5–9, then the deep dive. The mathematics in Sections 6 and 8 is the reason the code looks the way it does.

## How to run the lab

Work in [exercise.py](exercise.py) first, then check your work against [solution.py](solution.py). The tests live in [test_lab.py](test_lab.py).

```bash
python scripts/check.py 65-bpe --exercise
python scripts/check.py 65-bpe
```

The first command runs the tests against your implementation in `exercise.py`. The second runs them against the reference in `solution.py`. Both should pass.

## Files

- [TEXTBOOK.md](TEXTBOOK.md) — the full chapter: worked examples, derivations, and exercises with solutions.
- [exercise.py](exercise.py) — the lab: implement one merge step.
- [solution.py](solution.py) — the reference implementation.
- [test_lab.py](test_lab.py) — the tests your implementation must pass.
- [DEEP_DIVE.md](DEEP_DIVE.md) — advanced reading: weighted pair counts and deterministic vocabulary training.

## Prerequisites

Lessons 01–04, especially LLM foundations (Lesson 04). No GPU, no API key, and no external packages are needed: the lab uses the Python standard library only.

## Next step

After the lab, read the [deep dive](DEEP_DIVE.md). Lesson 66 turns from the vocabulary to the numbers the vocabulary is embedded into — and Lesson 69, later in the course, returns to streaming, where the same left-to-right discipline decides when to stop.
