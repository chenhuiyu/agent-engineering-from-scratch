# Byte-pair encoding: one merge step

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../04-llm-foundations/README.md)

**L1 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

BPE repeatedly counts adjacent symbol pairs in a corpus and merges the highest-frequency pair. Counts are weighted by word frequency. Merges never cross word boundaries in this teaching variant; ties must be deterministic. This is one training step on symbol tuples, not a full byte-level tokenizer or Unicode pretokenizer.

![Byte-pair encoding: one merge step](../../docs/diagrams/mermaid/65-bpe-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Weighted word counts"] -->
    B["Adjacent pairs"] -->
    C["Deterministic max"] -->
    D["Merge occurrences"]
```
</details>

## 2. Worked example

('a','b') with count 3 and ('a','c') with count 1 choose ('a','b'); replace non-overlapping occurrences left to right.

## 3. Hands-on lab

merge_step(corpus): map symbol tuples to positive integer counts; return selected pair and new corpus, or None and unchanged counts.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 65-bpe --exercise
python scripts/check.py 65-bpe
```

## 4. Ablation and research assignment

Train ten merges on a multilingual toy corpus; compare token counts and discuss byte fallback and vocabulary collisions.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://arxiv.org/abs/1508.07909
