# Static import dependency extraction

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../59-ast-index/README.md)

**L3 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

A coding agent needs repository-level dependency context. Python AST exposes import and from-import statements without executing source. This teaching extractor records syntactic module names including leading dots for relative imports; resolving packages, dynamic imports, conditional imports and namespace packages is a separate task.

![Static import dependency extraction](../../docs/diagrams/mermaid/89-import-graph-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Parse source"] -->
    B["Walk import nodes"] -->
    C["Preserve relative levels"] -->
    D["Dependency names"]
```
</details>

## 2. Worked example

import a.b, c; from .utils import f; from .. import x → {'a.b','c','.utils','..'}.

## 3. Hands-on lab

imports(source) returns a set of syntactic module names; propagate SyntaxError.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 89-import-graph --exercise
python scripts/check.py 89-import-graph
```

## 4. Ablation and research assignment

Resolve relative names against a package tree and compare static import edges against runtime traces; document false positives.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://docs.python.org/3/library/ast.html
