<!-- landing-page -->
# Self-consistency and answer aggregation

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../18-sampling/README.md)

> **Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)** — the complete textbook treatment, with the story, the definitions, worked examples, the code explained line by line, the failure modes, the derivations, and exercises Q1–Q5 with full solutions.

**L5 · 90–180 min · Python 3.11+ standard library**

## What you will learn

- How to aggregate several sampled answers by normalized plurality vote.
- Why support is divided by all samples, abstentions included.
- When the majority helps, when it hurts, and why correlation eats the gain.
- How ties are broken deterministically, and why the support must travel with the winner.
- What a normalizer can and cannot merge, and why it is the ballot.

## What you need

- Python 3.11 or newer, standard library only.
- No GPU, no API key, no account, no network access.
- A terminal and a text editor.
- About 90–180 minutes, including the exercises.

## Where this lesson sits

- Builds on: [Lesson 18, numerical stability and sampling](../18-sampling/README.md), where sampling first appears, and [Lesson 62, pass@k](../62-pass-at-k/README.md), which measures what is in the pool.
- Leads to: [Lesson 76, best-of-N](../76-best-of-n/README.md), which scores candidates with a verifier instead of voting over them.
- In the textbook arc, this is the second of three chapters on sampling and selection: measuring the pool in Lesson 62, voting over it here (75), and picking from it with a verifier in Lesson 76.

## Done means

- All lab tests pass (see below).
- You can count the vote for four samples by hand and explain why the support is 0.5.
- You can compute the majority probability for p = 0.6 and n = 5 from the binomial tail.
- You can explain why a tie at n = 4 argues for odd sample counts.
- You can state when a unanimous vote is evidence and when it is only agreement.

## Run the lab

1. Read [test_lab.py](test_lab.py): each test names the contract it protects.
2. Implement `vote(answers)` in [exercise.py](exercise.py).
3. Run the tests against your implementation:

```bash
python scripts/check.py 75-self-consistency --exercise
```

4. Compare with the reference implementation:

```bash
python scripts/check.py 75-self-consistency
```

The second command runs the same tests against [solution.py](solution.py).

## After the lab

- Read [DEEP_DIVE.md](DEEP_DIVE.md) for the advanced companion to this chapter.
- Continue to [Lesson 76, best-of-N](../76-best-of-n/README.md).

## Files

- [TEXTBOOK.md](TEXTBOOK.md) — the full chapter. Start here.
- [exercise.py](exercise.py) — the lab: implement the plurality vote.
- [solution.py](solution.py) — the reference implementation.
- [test_lab.py](test_lab.py) — the tests your implementation must pass.
- [DEEP_DIVE.md](DEEP_DIVE.md) — advanced reading: voting, correlation, answer normalization, and a layered experiment.
