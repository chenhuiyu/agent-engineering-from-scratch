# Repository path containment and symlinks

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../42-authority-boundaries/README.md)

**L4 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

A coding tool must authorize canonical paths, not trust textual prefixes. Resolve the root and candidate path and check component-wise containment. Reject absolute paths and escapes, including symlink escapes. This read-time check is not a complete sandbox: concurrent symlink replacement can cause TOCTOU, and filesystem permissions still matter.

![Repository path containment and symlinks](../../docs/diagrams/mermaid/92-path-boundary-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Trusted root"] -->
    B["Resolve candidate"] -->
    C["Containment check"] -->
    D["Authorized path"]
```
</details>

## 2. Worked example

root /repo, relative src/a.py passes; ../secret and link outside root reject.

## 3. Hands-on lab

resolve_inside(root,relative) returns canonical pathlib.Path, reject absolute and paths outside root; no files opened.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 92-path-boundary --exercise
python scripts/check.py 92-path-boundary
```

## 4. Ablation and research assignment

Threat-model filesystem races, hardlinks, mounts and process isolation. Design a read-only sandbox contract with no arbitrary execution.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://docs.python.org/3/library/pathlib.html#pathlib.Path.resolve

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

A file path is a sequence of components, not just a string prefix. Resolve symlinks and compare ancestor relationship under a trusted root. Lexical containment alone is insufficient. Even canonical validation can race if symlinks change between check and use; real sandboxing needs OS permission/mount controls.

### Predict before revealing the answer

**Question:** Root /repo, candidate ../repo2/a or /repo/link pointing outside. Which allowed by robust stable-filesystem check?

<details><summary>Worked answer</summary>

Neither. /repo2 is not a descendant, symlink resolves outside. Check read and write separately; race-resistant descriptor-relative operations or isolation are needed beyond a simple resolved path check.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def resolve_inside(root,relative):
    from pathlib import Path
    base=Path(root).resolve(strict=True);r=Path(relative)
    if r.is_absolute():raise PermissionError("absolute path")
    target=(base/r).resolve()
    if not target.is_relative_to(base):raise PermissionError("outside root")
    return target
```

</details>

```bash
python scripts/check.py 92-path-boundary
python scripts/check.py 92-path-boundary --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Use temporary directories for siblings, relative paths, symlinks and missing files; compare prefix vs canonical ancestry. Simulate check/use race in controlled fixture only. Define trusted roots and read/write policy, note platform limitations and OS sandbox requirement.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
