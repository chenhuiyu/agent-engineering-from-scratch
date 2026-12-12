# Bounded repository context windows

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../59-ast-index/README.md)

**L3 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematics

An agent should ask for a small explicit line range rather than dumping whole files. A bounded window includes stable one-based line numbers and truncation metadata. Strict bounds avoid ambiguous negative indexing. This lab operates on supplied text, not arbitrary filesystem paths; path authorization belongs at the tool boundary.

![Bounded repository context windows](../../docs/diagrams/mermaid/60-file-windows-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Requested line range"] -->
    B["Validate bounds"] -->
    C["Apply maximum"] -->
    D["Numbered context"]
```
</details>

## 2. Worked example

Lines 4–10 with max_lines=3 returns lines 4–6 and marks truncated.

## 3. Hands-on lab

Implement window(text,start,end,max_lines) returning rows of (number,text) and a boolean truncation flag for requested available lines.

Read [tests](test_lab.py), implement [exercise.py](exercise.py) independently, then review [solution.py](solution.py).

```bash
python scripts/check.py 60-file-windows --exercise
python scripts/check.py 60-file-windows
```

## 4. Ablation and advanced study

Compare context tokens from file dumps and symbol-centered windows on a fixed code comprehension task; record missing dependency failures.

Freeze seeds, inputs and budgets; define baseline and success metrics before comparison. Record failures and all versions. Distinguish this teaching component from production and full-paper replication.

## 5. Mastery check

Pass tests, add one original counterexample, submit a hand derivation and reproducible experiment report. Explain time/space complexity, assumptions and production gaps.

## 6. Primary reading

- https://arxiv.org/abs/2405.15793
