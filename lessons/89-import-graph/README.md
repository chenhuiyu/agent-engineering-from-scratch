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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Static import graphs map source modules to potential dependencies. Parse import syntax, resolve package identity and relative level; from-import may refer to a submodule or attribute. Dynamic imports and runtime monkey-patching cannot be fully resolved statically. Keep unresolved edges explicit.

### Predict before revealing the answer

**Question:** In pkg.sub.mod, what does from ..util import x mean? Can importlib.import_module(variable) be resolved from syntax alone?

<details><summary>Worked answer</summary>

Normally pkg.util.x under conventional package layout; x could be an attribute. Dynamic variable cannot in general be resolved statically; mark unknown. Don't infer from current working directory.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def imports(source):
    import ast
    out=set()
    for n in ast.walk(ast.parse(source)):
        if isinstance(n,ast.Import):out.update(a.name for a in n.names)
        elif isinstance(n,ast.ImportFrom):out.add("."*n.level+(n.module or ""))
    return out
```

</details>

```bash
python scripts/check.py 89-import-graph
python scripts/check.py 89-import-graph --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Create fixture package with relative imports, __init__, TYPE_CHECKING, cycles and dynamic imports. Compare syntactic and resolved graphs to annotations; only run trusted fixture code for runtime comparison. Record unresolved and false edges, incremental cost, and package ambiguity.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
