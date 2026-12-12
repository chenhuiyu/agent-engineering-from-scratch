# Streaming stop-sequence detection

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../19-streaming/README.md)

**L1 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

A stop sequence may straddle streamed chunks. Before emitting buffered tokens, retain any suffix that is a prefix of the stop sequence. Otherwise stop text may leak into the output. The implementation below handles one nonempty token sequence, not multiple overlapping stop strings or byte-to-token alignment.

![Streaming stop-sequence detection](../../docs/diagrams/mermaid/69-stop-sequences-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Incoming tokens"] -->
    B["Retain possible prefix"] -->
    C["Match stop"] -->
    D["Emit safe prefix"]
```
</details>

## 2. Worked example

Stop [2,3]; chunks [1,2] then [3,4] emit only [1].

## 3. Hands-on lab

collect(chunks,stop) returns emitted tokens and a stopped flag. Consume chunks lazily and do not read after the match.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 69-stop-sequences --exercise
python scripts/check.py 69-stop-sequences
```

## 4. Ablation and research assignment

Generalize to multiple stop patterns with a trie or Aho–Corasick; test overlapping prefixes and chunk boundaries.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://docs.python.org/3/library/itertools.html
