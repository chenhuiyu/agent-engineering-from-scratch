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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

A guarded edit checks the expected base revision or old text before changing a file, preventing lost updates. Textual validity and successful application do not prove behavior. Validate all operations against an immutable base before applying, then test candidate output. Atomic publication avoids partial edits.

### Predict before revealing the answer

**Question:** Agent reads x=1, another edit changes x=2, agent proposes replacement x=1→x=3. What should happen?

<details><summary>Worked answer</summary>

Reject stale expected text/hash; refresh, understand concurrent change and produce a new patch. Blind replacing current line loses another edit. A no-op or mismatch must not be reported as successful change. Validate exact occurrence and path scope.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def edit(text,expected_sha,old,new):
    import hashlib
    if hashlib.sha256(text.encode()).hexdigest()!=expected_sha:
        raise ValueError("stale revision")
    first=text.find(old) if old else -1
    if first<0 or text.find(old,first+1)!=-1:
        raise ValueError("ambiguous or absent fragment")
    return text[:first]+new+text[first+len(old):]
```

</details>

```bash
python scripts/check.py 61-guarded-edits
python scripts/check.py 61-guarded-edits --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Build temp repo fixtures with matching, stale, ambiguous and overlapping edits. Validate before any write, apply to copy and run regression tests, then atomic publish with revision check. Compare blind vs guarded on interleaved changes; report rejected edits and lost updates. OS sandbox separate from string path validation.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
