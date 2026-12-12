# Python AST symbol indexing

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../05-tool-calling/README.md)

**L3 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematics

Lexical code retrieval can miss renamed symbols or return comments as definitions. Python's AST provides structural nodes with source ranges. A symbol index can narrow context to function and class definitions; nested functions need qualified names, syntax errors need explicit handling. Parsing does not execute the source. Static AST indexing cannot resolve dynamic imports or runtime dispatch.

![Python AST symbol indexing](../../docs/diagrams/mermaid/59-ast-index-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Source text"] -->
    B["Parse AST"] -->
    C["Walk lexical scope"] -->
    D["Qualified symbols"]
```
</details>

## 2. Worked example

class A with method run has symbols A and A.run; nested def helper under run becomes A.run.helper.

## 3. Hands-on lab

Implement symbols(source) returning (qualified_name,lineno,end_lineno) in source traversal order, including async defs; propagate SyntaxError.

Read [tests](test_lab.py), implement [exercise.py](exercise.py) independently, then review [solution.py](solution.py).

```bash
python scripts/check.py 59-ast-index --exercise
python scripts/check.py 59-ast-index
```

## 4. Ablation and advanced study

Index a pinned public repository; compare symbol hit rate and retrieved line count with regex search. Do not execute untrusted source.

Freeze seeds, inputs and budgets; define baseline and success metrics before comparison. Record failures and all versions. Distinguish this teaching component from production and full-paper replication.

## 5. Mastery check

Pass tests, add one original counterexample, submit a hand derivation and reproducible experiment report. Explain time/space complexity, assumptions and production gaps.

## 6. Primary reading

- https://docs.python.org/3/library/ast.html
