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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

A coding agent reads bounded windows around relevant lines to fit context. Half-open ranges simplify boundaries, overlap may preserve definitions but wastes tokens. Line numbering must map to the current file revision; a byte or character limit is not model token count. Avoid dropping required imports or surrounding scopes.

### Predict before revealing the answer

**Question:** Windows [5,10), [8,12), [20,22). Merge overlaps; how many unique lines?

<details><summary>Worked answer</summary>

Merged [5,12) and [20,22), unique7+2=9 lines. Adjacent windows can be merged by declared policy; clipping to file length must happen consistently. Preserve source file/hash and offsets for guarded editing.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def window(text,start,end,max_lines):
    if any(type(v) is not int for v in (start,end,max_lines)) or start<1 or end<start or max_lines<1:
        raise ValueError("invalid range")
    lines=text.splitlines()
    stop=min(end,len(lines))
    cap=min(stop,start+max_lines-1)
    return [(i,lines[i-1]) for i in range(start,cap+1)],cap<stop
```

</details>

```bash
python scripts/check.py 60-file-windows
python scripts/check.py 60-file-windows --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Generate targets at first/last lines, overlapping windows and long definitions. Compare fixed radius, merged intervals and AST-aware expansion under matched token budget; measure symbol/definition coverage, duplicate lines and stale-reference rejection. Read current revision before editing.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
