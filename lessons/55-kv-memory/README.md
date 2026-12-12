<!-- landing-page -->
# KV cache memory and page fragmentation

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../54-online-attention/README.md)

> **Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)** — the complete textbook treatment, with the story, the definitions, worked examples, the code explained line by line, the failure modes, the derivations, and exercises Q1–Q5 with full solutions.

**L5 · 90–180 min · Python 3.11+ standard library**

## What you will learn

- How one token is priced: the bytes-per-token formula from layers, KV heads, head dimension, and dtype.
- Used versus reserved memory: what the tokens cost, and what the allocator demands.
- Page fragmentation: why a 17-token request wastes 15 slots at block 16, and the bound on that waste.
- How the page size trades fragmentation against allocator bookkeeping, and how to choose it from a length histogram.
- Why admission must budget for the length a request will reach, not the length it has.

## What you need

- Python 3.11 or newer, standard library only.
- No GPU, no API key, no account, no network access.
- A terminal and a text editor.
- About 90–180 minutes, including the exercises.

## Where this lesson sits

- Builds on: [Lesson 54, online attention](../54-online-attention/README.md), where attention first produces the keys and values this chapter stores.
- Leads to: [Lesson 56, prefix cache](../56-prefix-cache/README.md), where two requests stop paying twice for the same tokens.
- In the textbook arc, this is the first of three chapters on serving: memory accounting here (55), sharing it (56), then scheduling around it (58).

## Done means

- All lab tests pass (see below).
- You can price two requests by hand: used bytes, reserved bytes, and the waste in between.
- You can state the waste bound, the expected waste, and the assumption the average depends on.
- You can explain why a bigger page is not always worse, and when it is.

## Run the lab

1. Read [test_lab.py](test_lab.py): each test names the contract it protects.
2. Implement `memory(lengths, layers, kv_heads, head_dim, element_bytes, block)` in [exercise.py](exercise.py).
3. Run the tests against your implementation:

```bash
python scripts/check.py 55-kv-memory --exercise
```

4. Compare with the reference implementation:

```bash
python scripts/check.py 55-kv-memory
```

The second command runs the same tests against [solution.py](solution.py).

## After the lab

- Read [DEEP_DIVE.md](DEEP_DIVE.md) for the advanced companion to this chapter.
- Continue to [Lesson 56, prefix cache](../56-prefix-cache/README.md).

## Files

- [TEXTBOOK.md](TEXTBOOK.md) — the full chapter. Start here.
- [exercise.py](exercise.py) — the lab: implement the KV memory accounting.
- [solution.py](solution.py) — the reference implementation.
- [test_lab.py](test_lab.py) — the tests your implementation must pass.
- [DEEP_DIVE.md](DEEP_DIVE.md) — advanced reading: KV geometry, fragmentation, and admission.
