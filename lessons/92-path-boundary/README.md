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
