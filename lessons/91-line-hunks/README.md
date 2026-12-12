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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

A patch hunk references an original range and expected old lines. Validate against one immutable base, reject overlaps and ambiguous relocation, then apply descending start or reconstruct in one pass to avoid shifting later coordinates. A syntactically valid patch still needs semantic tests.

### Predict before revealing the answer

**Question:** Original [a,b,c,d]; replace b with [B1,B2], d with [D]. Why descending application?

<details><summary>Worked answer</summary>

Ascending without offset adjustment shifts d to later index; second operation changes c. Descending d first then b yields [a,B1,B2,c,D]. Validate both old spans before applying anything; overlapping hunks reject.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def apply(lines,hunks):
    lines=list(lines);ordered=sorted(hunks,key=lambda h:h[0]);end=0
    for start,old,new in ordered:
        if type(start) is not int or start<end or not old or start+len(old)>len(lines) or lines[start:start+len(old)]!=list(old):
            raise ValueError("stale or overlapping hunk")
        end=start+len(old)
    result=lines[:]
    for start,old,new in reversed(ordered):result[start:start+len(old)]=new
    return result
```

</details>

```bash
python scripts/check.py 91-line-hunks
python scripts/check.py 91-line-hunks --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Generate nonoverlapping random hunks and compare descending algorithm to single-pass reference, including deletion/adjacency/empty insertions. Test stale and ambiguous context. Compare blind patch lost-update rate vs guarded, publish only after tests and base revision check.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
