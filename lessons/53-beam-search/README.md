<!-- landing-page -->
# Beam search: keeping a few good prefixes instead of one

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../07-workflows-planning/README.md)

> **Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)** — the complete textbook treatment, with the story, the definitions, a hand-traced search, the code explained line by line, the failure modes, the derivations, and exercises Q1–Q5 with full solutions.

**L5 · 90–150 min · Python 3.11+ standard library**

## What you will learn

- How beam search keeps several partial hypotheses instead of one, and why that saves good completions.
- Why greedy loses the optimum on the lab tree — 4 against 13 — and at which depth it loses.
- What the sort key does: score descending, path ascending as the tie-break.
- Why log-probabilities turn sequence products into additive sums, and why length normalization changes rankings.
- Why no width guarantees the optimum, and how to set the width by measurement.

## What you need

- Python 3.11 or newer, standard library only.
- No GPU, no API key, no account, no network access.
- A terminal and a text editor.
- About 90–150 minutes, including the exercises.

## Where this lesson sits

- Builds on: [Lesson 07, workflows and planning](../07-workflows-planning/README.md), where search first became a way to plan.
- Leads to: [Lesson 54, online attention](../54-online-attention/README.md), where the search meets the model that scores the sequences.
- In the textbook arc, this is the chapter where sampling gives way to planning: the estimator of Lesson 52 learns from samples, the beam of Lesson 53 searches over sequences.

## Done means

- All lab tests pass (see below).
- You can trace width 1 and width 2 by hand on the lab tree, and say at which depth greedy loses.
- You can convert the probability example to log space and show the ranking is preserved.
- You can state when a wider beam helps and when it only costs more.

## Run the lab

1. Read [test_lab.py](test_lab.py): each test names the contract it protects.
2. Implement `search(tree, start, width, depth)` in [exercise.py](exercise.py).
3. Run the tests against your implementation:

```bash
python scripts/check.py 53-beam-search --exercise
```

4. Compare with the reference implementation:

```bash
python scripts/check.py 53-beam-search
```

The second command runs the same tests against [solution.py](solution.py).

## After the lab

- Read [DEEP_DIVE.md](DEEP_DIVE.md) for the advanced companion to this chapter.
- Continue to [Lesson 54, online attention](../54-online-attention/README.md).

## Files

- [TEXTBOOK.md](TEXTBOOK.md) — the full chapter. Start here.
- [exercise.py](exercise.py) — the lab: implement beam search.
- [solution.py](solution.py) — the reference implementation.
- [test_lab.py](test_lab.py) — the tests your implementation must pass.
- [DEEP_DIVE.md](DEEP_DIVE.md) — advanced reading: admissible bounds, length normalization, and a layered experiment.
