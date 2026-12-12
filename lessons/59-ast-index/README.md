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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

An abstract syntax tree represents parsed program structure rather than raw character patterns. Python functions, classes and imports can be indexed by qualified names and source spans. AST is syntactic, not a complete semantic resolution engine; dynamic definitions, generated code and runtime imports remain uncertain.

### Predict before revealing the answer

**Question:** File defines A.f and B.f, both named f. Why is a name-only index ambiguous?

<details><summary>Worked answer</summary>

Both symbols share unqualified name; use module/class/function path plus file and line span. Scope stack tracks nested definitions. Syntax error should be surfaced, not interpreted as no symbols. Runtime monkey-patching may alter actual binding.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def symbols(source):
    import ast
    out=[]
    class Visitor(ast.NodeVisitor):
        def __init__(self):self.scope=[]
        def scoped(self,node):
            self.scope.append(node.name)
            out.append((".".join(self.scope),node.lineno,node.end_lineno))
            self.generic_visit(node)
            self.scope.pop()
        visit_ClassDef=scoped
        visit_FunctionDef=scoped
        visit_AsyncFunctionDef=scoped
    Visitor().visit(ast.parse(source))
    return out
```

</details>

```bash
python scripts/check.py 59-ast-index
python scripts/check.py 59-ast-index --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Build fixture package with nested functions, async defs, duplicate names and syntax errors. Compare regex versus AST index precision/recall against annotated symbols; record parse errors. Cache by content hash, update affected files and link import dependencies. Do not execute untrusted code to build index.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
