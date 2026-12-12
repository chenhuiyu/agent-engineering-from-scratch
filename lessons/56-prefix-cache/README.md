<!-- landing-page -->
# Prefix reuse and cache isolation

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../55-kv-memory/README.md)

> **Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)** — the complete textbook treatment, with the story, the definitions, worked examples, the code explained line by line, the failure modes, the derivations, and exercises Q1–Q5 with full solutions.

**L5 · 90–180 min · Python 3.11+ standard library**

## What you will learn

- What a cached prefix is, and why the cache key is the namespace plus the token sequence.
- Longest-prefix matching: why `[1, 2, 4]` reuses 2 tokens from `[1, 2, 3]`, and why the same tokens under another tenant reuse 0.
- Why a 50% hit rate can mean 1% saved or 97% saved — and why saved prefill tokens are the number to report.
- How the saved fraction scales with the shared prefix, and why the cache's value is the shared fraction of the request.
- What production adds: a byte budget, eviction, pinning, and a radix tree.

## What you need

- Python 3.11 or newer, standard library only.
- No GPU, no API key, no account, no network access.
- A terminal and a text editor.
- About 90–180 minutes, including the exercises.

## Where this lesson sits

- Builds on: [Lesson 55, KV cache memory](../55-kv-memory/README.md), where every cached token was priced in bytes.
- Leads to: [Lesson 57, speculative sampling](../57-speculative-sampling/README.md), where reuse turns into prediction.
- In the textbook arc, this is the second of three chapters on serving: memory accounting (55), sharing it here (56), then scheduling around it (58).

## Done means

- All lab tests pass (see below).
- You can trace a longest-prefix match by hand, including the namespace check.
- You can explain why hit rate hides the savings, and which number to report instead.
- You can state what a production cache adds, and what each addition costs.

## Run the lab

1. Read [test_lab.py](test_lab.py): each test names the contract it protects.
2. Implement `Cache.add(namespace, tokens)` and `Cache.reused(namespace, tokens)` in [exercise.py](exercise.py).
3. Run the tests against your implementation:

```bash
python scripts/check.py 56-prefix-cache --exercise
```

4. Compare with the reference implementation:

```bash
python scripts/check.py 56-prefix-cache
```

The second command runs the same tests against [solution.py](solution.py).

## After the lab

- Read [DEEP_DIVE.md](DEEP_DIVE.md) for the advanced companion to this chapter.
- Continue to [Lesson 57, speculative sampling](../57-speculative-sampling/README.md).

## Files

- [TEXTBOOK.md](TEXTBOOK.md) — the full chapter. Start here.
- [exercise.py](exercise.py) — the lab: implement the prefix cache.
- [solution.py](solution.py) — the reference implementation.
- [test_lab.py](test_lab.py) — the tests your implementation must pass.
- [DEEP_DIVE.md](DEEP_DIVE.md) — advanced reading: cache key semantics and eviction policy.
