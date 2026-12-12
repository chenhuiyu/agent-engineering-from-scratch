# Exact line-hunk patch application

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../61-guarded-edits/README.md)

**L4 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

A patch hunk is bound to an original line range and expected old lines. Validate every hunk against the original file before constructing output; reject overlaps or stale context. Applying hunks in descending offset order avoids shift errors, but validation must use original coordinates. This lab is an in-memory structured hunk model, not a full unified diff parser.

![Exact line-hunk patch application](../../docs/diagrams/mermaid/91-line-hunks-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Original lines"] -->
    B["Validate all hunks"] -->
    C["Apply in reverse order"] -->
    D["New content"]
```
</details>

## 2. Worked example

['a','b','c'], replace line 2 ['b']→['B','B2'], line 3 ['c']→[] yields ['a','B','B2'].

## 3. Hands-on lab

apply(lines,hunks), each (zero_based_start,old_lines,new_lines); nonempty old, disallow overlap; return new list.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 91-line-hunks --exercise
python scripts/check.py 91-line-hunks
```

## 4. Ablation and research assignment

Add insertion-only hunks with explicit anchors and compare exact matching versus fuzzy patch recovery; reject ambiguous matches.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://git-scm.com/docs/git-apply
