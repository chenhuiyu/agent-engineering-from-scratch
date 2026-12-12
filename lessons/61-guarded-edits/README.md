# Guarded edits and optimistic concurrency

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../60-file-windows/README.md)

**L4 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematics

A coding agent can generate an edit from stale file content. Bind the edit to the observed SHA-256 and require exactly one matching old fragment. Reject a stale revision or ambiguous match instead of overwriting unrelated changes. This is an in-memory edit proposal; filesystem writes still need atomic replace, path checks and concurrency controls.

![Guarded edits and optimistic concurrency](../../docs/diagrams/mermaid/61-guarded-edits-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Observed revision"] -->
    B["Verify SHA"] -->
    C["Unique match"] -->
    D["Return proposed edit"]
```
</details>

## 2. Worked example

If the hash is from 'x=1' but content is now 'x=2', the edit must fail even when another matching fragment exists.

## 3. Hands-on lab

Implement edit(text,expected_sha,old,new), returning new text only if version and unique nonempty old fragment match.

Read [tests](test_lab.py), implement [exercise.py](exercise.py) independently, then review [solution.py](solution.py).

```bash
python scripts/check.py 61-guarded-edits --exercise
python scripts/check.py 61-guarded-edits
```

## 4. Ablation and advanced study

Design a three-way merge with a base revision and conflicting edits; require explicit approval for conflicts, not silent overwrite.

Freeze seeds, inputs and budgets; define baseline and success metrics before comparison. Record failures and all versions. Distinguish this teaching component from production and full-paper replication.

## 5. Mastery check

Pass tests, add one original counterexample, submit a hand derivation and reproducible experiment report. Explain time/space complexity, assumptions and production gaps.

## 6. Primary reading

- https://arxiv.org/abs/2405.15793
