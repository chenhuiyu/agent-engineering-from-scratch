# AST index: find the definition, not the mention

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 05 and 09, especially tool calling (Lesson 05) and retrieval (Lesson 09)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have indexed a real file by its definitions and you will know exactly why a text search is not an index. Second pass: Sections 5–9, then read the [deep dive](DEEP_DIVE.md) and change one variable at a time.

The mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the qualified name will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs structure](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the index](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why qualify the name at all?](#chapter-section-6)
- [7. From code to precision and recall](#chapter-section-7)
- [8. The mathematics of reading less](#chapter-section-8)
- [9. The cost of keeping the index fresh](#chapter-section-9)
- [10. AST index, text search, and embeddings](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs structure

Searching for a function name finds comments, calls, and declarations. How do you jump to the method's actual definition?

![Three-panel example: Comment — # def parse(...) — Text, not a definition node / Call site — obj.parse(...) — A call node isn't a declaration / Method declaration — Parser.parse — Index its qualified name and line span](../../docs/diagrams/textbook/59-mobile-example.svg)
**Figure 59.1.** Index its qualified name and line span.

Imagine your agent is asked to fix a bug in the retry logic. It searches the codebase for the word `retry`. The search returns forty matches. Some are the function that implements retries. Some are comments that mention retries. Some are strings inside error messages. Some are a variable named `retry_count` in a file that has nothing to do with the bug. The agent reads them one by one, burning context on every false lead, and it still has not found the definition it needs to change.

The problem is not that the search is slow. The problem is that the search does not know what a definition is. To a text search, the characters `d`, `e`, `f` inside a string literal look exactly like the characters `d`, `e`, `f` at the start of a real function definition. The search cannot tell a mention from a definition, because it never parses anything. It matches shapes of characters, not structure.

An abstract syntax tree is the fix, and the fix is smaller than it sounds. You parse the source file once, and the parser tells you, for every definition in the file, its name, where it lives, and which lines it spans. Then you index those facts by qualified name: not just `run`, but `A.run`, not just `helper`, but `A.run.helper`. The agent asks for a definition by name and gets back an exact location, instead of forty guesses.

> **Key idea.** A text search answers "where does this word appear?" An AST index answers "where is this thing defined?" Those are different questions, and only the second one is what an agent needs before it edits code. If you remember one sentence from this chapter, remember that one.

That is the whole idea. The rest of this chapter is the engineering that makes it reliable: how the index is built, what it cannot see, how to measure whether it is better than a text search, and what it costs to keep it fresh.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the qualified name will look like a naming convention instead of the mechanism it is.

### abstract syntax tree (AST)

An abstract syntax tree is the parsed structure of a program: a tree of nodes, one per syntactic construct, built by the parser from the source text. Here "abstract" means the tree drops punctuation and formatting and keeps only structure: a function definition becomes one node, its body becomes child nodes, and a comment becomes nothing at all. Python's `ast` module builds this tree without executing anything.

### node

A node is one element of the tree: a class definition, a function definition, an assignment, a call. Each node carries its type and its position in the source. This chapter cares about three node types: `ClassDef`, `FunctionDef`, and `AsyncFunctionDef`. Everything else in the tree is visited only so the walk can reach the definitions nested inside it.

### qualified name

A qualified name is a definition's name with its enclosing scopes joined by dots: `A.run.helper` means the function `helper` defined inside the method `run` defined inside the class `A`. Here the dots are separators between scope levels, and the leftmost part is the outermost scope. Two definitions with the same short name but different qualified names are different definitions.

### scope

A scope is the region of code in which a name is defined. A class body is a scope, a function body is a scope, and scopes nest: `helper` lives inside the scope of `run`, which lives inside the scope of `A`. The index walks the tree with a stack of enclosing scopes, pushing a name when it enters a definition and popping it when it leaves.

### span

A span is the range of source lines a definition covers, written as a pair $(\text{lineno}, \text{end\_lineno})$. Here $\text{lineno}$ is the line where the definition starts and $\text{end\_lineno}$ is the line where it ends, both 1-based and inclusive. The span is what turns "where is it defined" into "which lines do I read", and it is the input Lesson 60's file window consumes.

Notice what is missing from these definitions. There is no mention of a particular editor, a particular language server, or a particular search tool. That is deliberate. The index is a parsing idea, not a tooling idea. You can understand all of it with one Python file and the standard library, no server, no network, no account. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: an AST is **syntax**, not **semantics**. It knows that `A.run` is a function defined inside a class. It does not know what `A.run` does when called, which objects it returns, or whether some other code replaced it at runtime with something else entirely. The index answers structural questions. Questions about runtime behavior need runtime evidence, and no amount of parsing will supply it.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us index one small file by hand. The file is four lines long:

```python
class A:
    async def run(self):
        def helper():
            pass
```

Walk the tree slowly, because every later section refers back to this trace.

The parser reads the file and builds a tree with three definition nodes: a `ClassDef` named `A` on line 1, an `AsyncFunctionDef` named `run` on line 2, and a `FunctionDef` named `helper` on line 3. The walk starts with an empty scope stack. It enters `A`, pushes `A` onto the stack, and records the qualified name `A` with the span $(1, 4)$: here $1$ is the line where the class starts and $4$ is the line where it ends, the line containing `pass`, which is the last line of the innermost body. Then it descends into the class body.

Inside `A`, it enters `run`, pushes `run`, and records `A.run` with the span $(2, 4)$: here $2$ is the line of the `async def` and $4$ is again the last line of the body. Then it descends once more, enters `helper`, pushes `helper`, and records `A.run.helper` with the span $(3, 4)$: here $3$ is the line of the `def` and $4$ is the line of the `pass`. Then it pops `helper`, pops `run`, pops `A`, and the walk is done. The result is:

| Step | Scope stack | Qualified name | Span |
|---|---|---|---|
| 1 | `[A]` | `A` | $(1, 4)$ |
| 2 | `[A, run]` | `A.run` | $(2, 4)$ |
| 3 | `[A, run, helper]` | `A.run.helper` | $(3, 4)$ |

Three things in this table deserve attention.

First, **the span of a definition covers its whole body**, not just its header line. `A` spans lines 1–4, not line 1 alone. That is what makes the span useful: it tells the reader exactly which lines to fetch, and fetching lines 1–4 returns the complete class, nothing missing and nothing extra. A search result that points at line 1 only cannot make that promise.

Second, **the walk records definitions in source traversal order**. `A` comes before `A.run`, which comes before `A.run.helper`, because the walk visits a node before descending into its children. That order is deterministic: the same file always produces the same list, which matters when the index is compared across runs or cached.

Third, notice what does not happen. The parser never executes the file. The source contains no import, no call, nothing that runs — but even if it did, parsing would still not run it. A file that raises an exception the moment it is imported is indexed just as safely as a file that does nothing. Section 5 makes this precise, because "parse, do not execute" is a safety property, not a performance detail.

Now consider the unhappy version of the same file. Suppose two classes each define a method named `f`:

```python
class A:
    def f(self): pass
class B:
    def f(self): pass
```

A name-only index stores one entry per short name, so the second `f` overwrites the first, and the index can no longer find `A.f` at all. The qualified index stores four entries — `A`, `A.f`, `B`, `B.f` — and both definitions survive. Run the code and check: `symbols` returns `[("A", 1, 2), ("A.f", 2, 2), ("B", 3, 4), ("B.f", 4, 4)]`.

Here $1$ and $2$ are the start and end lines of `A`, $2$ and $2$ are the start and end lines of `A.f`, and so on. The qualification is not decoration. It is the difference between an index that loses definitions and one that keeps them.

![Qualified-name tree](../../docs/diagrams/textbook/59-qualified-tree.svg)
**Figure 59.2.** Nesting is a tree: A contains run, run contains helper, and each qualified name carries its line span.

<a name="chapter-section-4"></a>

## 4. Building the index

Here is the complete teaching implementation. It is fifteen lines long, and you should read every one of them, because there is nothing else hiding behind it — no database, no server, no hidden state.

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

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`ast.parse(source)` parses the source text into a tree. If the source is not valid Python, it raises `SyntaxError` here, before any indexing happens. That is the only error this function raises on its own, and it is deliberate: a file that cannot be parsed has no definitions to index, and pretending otherwise would be worse than failing.

`out=[]` creates the result list. It is a plain list of tuples, in traversal order. Everything the index knows lives here, and nothing else does. There is no cache, no database, no persistence — the index is rebuilt from the source every time the function runs.

`class Visitor(ast.NodeVisitor)` defines a walker over the tree. `ast.NodeVisitor` is the standard library's base class for tree walks: it dispatches each node to a method named after the node's type, and `generic_visit` recurses into a node's children. The subclass adds one piece of state, `self.scope`, a list that acts as a stack of enclosing definition names.

`def scoped(self,node)` is the single handler for all three definition types, and it does four things in order. First, `self.scope.append(node.name)` pushes the definition's name onto the stack. Second, `out.append((".".join(self.scope),node.lineno,node.end_lineno))` records the qualified name — the stack joined with dots — together with the node's start and end lines. Third, `self.generic_visit(node)` descends into the definition's body, so nested definitions are found with the full stack in place.

Fourth, `self.scope.pop()` removes the name when the body is done, so the next sibling definition starts from the correct scope. The push and the pop are a pair: forget the pop and every later definition inherits a scope it does not belong to.

The three assignments at the bottom — `visit_ClassDef=scoped`, `visit_FunctionDef=scoped`, `visit_AsyncFunctionDef=scoped` — route all three definition node types to the same handler. An `async def` is a different node type from a plain `def`, and without the third line it would be silently skipped. That is an easy line to forget and a hard bug to notice, because the index still returns results — it just misses every asynchronous definition.

Finally, `Visitor().visit(ast.parse(source))` runs the walk, and `return out` hands back the list. The function returns tuples of the form `(qualified_name, lineno, end_lineno)`, where `qualified_name` is a string, `lineno` is the 1-based first line, and `end_lineno` is the 1-based last line.

### Trying it with the worked example

Run the file from Section 3 through the function and check that the answers match your hand trace:

```python
s = "class A:\n    async def run(self):\n        def helper():\n            pass\n"
assert symbols(s) == [("A", 1, 4), ("A.run", 2, 4), ("A.run.helper", 3, 4)]
```

These assertions are the contract, written as checks. If your implementation in [exercise.py](exercise.py) passes them, it agrees with the hand computation. Run them with `python scripts/check.py 59-ast-index --exercise`.

### Trying it on its own source

Index the implementation file itself and the result is a small, checkable fact: `symbols` applied to its own source returns four entries — `[("symbols", 1, 15), ("symbols.Visitor", 4, 13), ("symbols.Visitor.__init__", 5, 5), ("symbols.Visitor.scoped", 6, 10)]`. Here $1$ to $15$ is the span of the whole function, $4$ to $13$ is the span of the nested class, and $5$ to $5$ is the one-line `__init__`.

The visitor is itself visible to the visitor. That self-reference is a useful smoke test: if your implementation returns something else on this file, the walk is wrong somewhere.

### How fast is it, and how does it compare with text search?

Parse cost is the first question, and it is answered by measurement, not by intuition. A generated file with 2,000 top-level functions — 4,000 lines in total — indexes in 0.2842 seconds on this machine, returning 2,000 symbols. That is the whole pipeline: parse the file, walk the tree, build the list.

At that rate, indexing a 4,000-line file costs well under a second, which means a reindex on every file change is affordable for a working codebase, and a full reindex of a repository is a seconds-scale job, not a minutes-scale one.

The second question is accuracy, and here the contrast with a text search is sharp enough to measure on three lines. Take this file:

```python
x = "def fake(): pass"
# def commented(): pass
def real(): pass
```

A regular expression looking for definitions — `def\s+(\w+)` — finds three names: `fake`, `commented`, and `real`. Here `fake` lives inside a string literal, `commented` lives inside a comment, and only `real` is a definition. The AST index returns one entry: `[("real", 3, 3)]`. The regex cannot tell the difference, because it never parses. The parser can, because a string literal and a comment are not definition nodes in the tree. Section 7 turns this three-line experiment into precision and recall numbers.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

An index that only works on clean files is a demo. The interesting part of the design is the failure modes, because a real codebase meets far more confusing files in production than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**Syntax errors propagate.** If the source does not parse, `ast.parse` raises `SyntaxError` and the function returns nothing. That is the correct behavior: a file with a syntax error has no reliable definitions, and an index that guessed at them would point the agent at lines that do not exist. The test in [test_lab.py](test_lab.py) checks this: `symbols("def (")` must raise `SyntaxError`.

But notice what the caller must do: catch the error, report the file as unparseable, and move on. An index that crashes the whole run on one broken file is an index that lets one bad file veto the entire codebase.

**Parsing never executes.** A source file containing `raise RuntimeError('never execute')` indexes to an empty list — `[]` — and no exception is raised by the code under analysis, because parsing does not run it. The test checks exactly this. That is a safety property: the index can be built over untrusted code, code you have never read, code downloaded from the internet, without any of it running.

Never build an index by importing the module instead. Importing executes the top level of the file, and a malicious or merely buggy file can delete data, open network connections, or hang forever at import time. Parsing is safe; importing is not.

**Duplicate short names.** Section 3 showed this: two classes each defining `f` collapse to one entry in a name-only map. The qualified index keeps both, but the problem does not disappear entirely — it moves. Two files can each define a top-level function with the same qualified name, and two modules can each define a class `A`.

A qualified name is unique within one file. Across a repository, the key must also include the file or module identity, or the same collision happens at a larger scale. The deep dive extends the index with exactly that: qualified keys of the form `module:A.run`.

**Dynamic definitions are invisible.** Code created at runtime — `exec`, `eval`, decorators that return new functions, monkey-patching that replaces a method after import — leaves no trace in the tree. The AST sees the source as written, not the program as run. An index built from the AST will miss a method that only exists because a decorator generated it, and it will list a method that a later patch replaced.

That is not a bug in the index. It is the boundary of what static analysis can know, and Section 10 says when to cross it with runtime evidence instead.

> **Common mistake.** Indexing by line number alone and treating the number as stable. Line numbers shift on every edit: insert one line at the top of the file and every definition below it moves by one. A stored line number without a file revision is a stale pointer. Bind the index to the file content — a hash of the version you parsed — and reindex when the content changes, or the agent will read the wrong lines with full confidence.

One more detail deserves a second look: the decorator. A decorated definition reports the `lineno` of the `def` line, not the decorator line. Measured on a file with `@dec` above `def f`, `@dec2` above `class C`, and `@property` above a method, the index returns `[("f", 2, 2), ("C", 4, 6), ("C.p", 6, 6)]`: here $2$ is the `def` line, not the `@dec` line above it.

If your agent fetches the span to show the definition, it will miss the decorator — and the decorator can be the whole behavior, as with `@property` or a registration decorator. A production index records the decorator lines too. This teaching index does not, and you should know that before you rely on its spans for display.

<a name="chapter-section-6"></a>

## 6. The hard question: why qualify the name at all?

So far we have used qualified names because the code produces them. Now let us ask why the code bothers, because the answer is the difference between an index and a bag of names.

Consider the agent's real query. It does not ask "show me every `f` in the codebase". It asks "show me the `f` that `A` defines", because it is about to edit `A.f` and it must not touch `B.f`. A name-only index cannot answer that question. It has one entry for `f`, and whichever definition was indexed last wins. The agent edits the wrong method, the tests fail in a file it never looked at, and the error message points nowhere near the cause.

The qualified name is the answer to a different, better question: "which definition, in which scope?" The scope stack is the mechanism that makes the answer cheap. Each push and pop costs one list operation, and the qualified name is built by joining the stack — a handful of string operations per definition. There is no second pass, no post-processing, no resolution step. The qualification is free at index time and it removes an entire class of wrong edits at query time.

![Name-only versus qualified names](../../docs/diagrams/textbook/59-name-only.svg)
**Figure 59.3.** One name, f, points at two places; A.f and B.f each point at exactly one.

There is a second reason, quieter than the first. A nested definition can shadow a global name without replacing it. A module defines a top-level `helper`, and a method defines its own local `helper`. A name-only index sees one `helper` and cannot say which one the code at a given call site means.

A qualified index sees `helper` and `A.run.helper` as two entries, and the call site's scope decides which one applies. Shadowing is not an edge case. It is the normal way large codebases reuse short, readable names, and an index that cannot represent it will mislead exactly the agent that needs it most.

The counterexample that breaks the qualified index is the one Section 5 already named: the same qualified name in two different files. `utils.run` in `a.py` and `utils.run` in `b.py` are different definitions with the same key, and the fix is the same pattern applied once more — qualify by one more level, the module or the file.

The principle generalizes: **a name is only an identity when it includes every scope that could contain another definition with the same name**. Within a file, that is the class and function stack. Across a repository, that is the file as well. The index in this chapter stops at the file boundary, and the deep dive takes the next step.

<a name="chapter-section-7"></a>

## 7. From code to precision and recall

The three-line experiment in Section 4 is a claim about accuracy, and claims about accuracy need numbers. The standard numbers are precision and recall, and they are worth defining carefully, because they are the numbers you will use to compare every retrieval mechanism in this course.

Let a **relevant** item be a real definition, and a **retrieved** item be a name the mechanism returns. Then a true positive, written $TP$, is a real definition that was retrieved; a false positive, written $FP$, is a retrieved name that is not a real definition; and a false negative, written $FN$, is a real definition that was not retrieved. Here $TP$ counts correct hits, $FP$ counts false alarms, and $FN$ counts misses. Precision and recall are:

$$\text{precision} = \frac{TP}{TP + FP} \qquad \text{recall} = \frac{TP}{TP + FN}$$

Here $\text{precision}$ is the fraction of retrieved names that are real definitions, and $\text{recall}$ is the fraction of real definitions that were retrieved. Precision punishes false alarms; recall punishes misses. A mechanism can be perfect on one and terrible on the other, which is why both are reported together.

Now score the three-line experiment. The file has one real definition, `real`. The regex `def\s+(\w+)` retrieves three names — `fake`, `commented`, `real` — so $TP = 1$, $FP = 2$, and $FN = 0$. Its precision is $\frac{1}{1 + 2} = \frac{1}{3} \approx 0.333$, and its recall is $\frac{1}{1 + 0} = 1$.

The AST index retrieves one name, `real`, so $TP = 1$, $FP = 0$, and $FN = 0$. Its precision is $\frac{1}{1 + 0} = 1$, and its recall is $\frac{1}{1 + 0} = 1$. Same recall, three times the precision — and the precision gap is the whole story, because every false positive is a file the agent opens, reads, and discards, paying context for nothing.

The numbers generalize. On the 2,000-function file from Section 4, a regex that matches `def` at line starts would report 2,000 names and the AST would report 2,000 symbols — the two agree, because a generated file has no strings or comments to confuse the regex. The gap appears exactly where real code is messy: strings that contain code, comments that quote code, docstrings with examples.

A docstring that shows a usage example containing `def` is the most common trap in real repositories, and it is invisible to every mechanism that does not parse.

One number combines precision and recall into a single score, the $F_1$ score, which is their harmonic mean:

$$F_1 = \frac{2 \cdot \text{precision} \cdot \text{recall}}{\text{precision} + \text{recall}}$$

Here $F_1$ is the combined score, $\text{precision}$ is defined above, and $\text{recall}$ is defined above. For the regex on the three-line file, $F_1 = \frac{2 \cdot (1/3) \cdot 1}{(1/3) + 1} = \frac{2/3}{4/3} = 0.5$. For the AST index, $F_1 = \frac{2 \cdot 1 \cdot 1}{1 + 1} = 1$.

The $F_1$ score is a summary, not a replacement: report precision and recall separately, and quote $F_1$ only when you need one number to rank mechanisms. A high $F_1$ built from high precision and low recall is a different system from a high $F_1$ built the other way around, and the difference decides whether the agent misses definitions or drowns in false leads.

<a name="chapter-section-8"></a>

## 8. The mathematics of reading less

Precision is about correctness. This section is about cost: how much less the agent reads when the index points at a span instead of a whole file.

Take the 2,000-function, 4,000-line file from Section 4. A single function in it spans 2 lines: one `def` line and one `return` line. An agent that reads the whole file to see that function reads 4,000 lines. An agent that asks the index for the span and reads only those 2 lines reads $\frac{2}{4000} = 0.0005$ of the file — 0.05 percent.

The ratio is the point: **the cost of a span read is proportional to the definition, and the cost of a whole-file read is proportional to the file**. As files grow, the gap grows with them, and it grows in the agent's favor.

Write it generally. Let $N$ be the number of lines in the file, let $D$ be the number of definitions in it, and let $L$ be the average span length of one definition, in lines. Here $N$ is the file size, $D$ is the definition count, and $L$ is the average definition length.

A whole-file read costs $N$ lines. A span read costs $L$ lines. If the agent needs $k$ definitions, the span reads cost $kL$ lines in total, and the saving over whole-file reads is $N - kL$ lines — as long as $kL < N$, which holds whenever the agent needs a small part of a large file.

For the generated file, $N = 4000$, $D = 2000$, and $L = 2$, so one definition costs 2 lines against a 4,000-line file, and even 100 definitions cost 200 lines — still 5 percent of the file.

The index itself has a cost, and it is linear. Parsing is roughly linear in the size of the source: doubling the file roughly doubles the parse time, because the parser visits each token once. The walk is linear in the number of nodes, and the result list holds one entry per definition, so the index size is $O(D)$, where $D$ is the definition count and $O(D)$ means the size grows in proportion to $D$.

Lookup in a dictionary built from the list is $O(1)$ on average — constant time, independent of how many definitions the file has — against $O(N)$ for a linear scan of $N$ lines. That is the whole complexity story: $O(N)$ to build, $O(D)$ to store, $O(1)$ to query.

![Whole file versus one definition](../../docs/diagrams/textbook/59-file-bar.svg)
**Figure 59.4.** A 4,000-line file against a 2-line definition: reading the span is 0.05% of the file.

There is a second cost, quieter than the first: staleness. An index built from yesterday's file points at yesterday's lines. If the file changed since, the span may cover the wrong code, or a definition the index lists may no longer exist. The fix is to bind the index to the content it was built from — a hash of the file, the mechanism of Lesson 61 — and to rebuild when the hash changes.

Rebuilding costs the parse time measured above, 0.2842 seconds for 4,000 lines, so rebuilding on every change is cheap; serving a stale index is expensive, because the agent acts on wrong locations with full confidence. **A stale index is worse than no index**, because no index makes the agent search, while a stale index makes it certain about the wrong answer.

<a name="chapter-section-9"></a>

## 9. The cost of keeping the index fresh

Section 8 priced one build. Now price the maintenance, because an index is not built once — it is rebuilt every time the code changes, and the rebuild strategy decides whether the system scales.

The naive strategy is a full rebuild: reparse every file on every change. If the repository has $F$ files with $N$ total lines, each rebuild costs $O(N)$ parse time. For a small repository that is fine. For a repository with a million lines, a full rebuild on every keystroke is not. The cost is paid even when the change touched one file, because the rebuild does not know which file changed.

The standard strategy is incremental: reindex only the files whose content changed. The index stores, per file, a content hash and the symbols found in that version. When a file changes, its hash changes, and only that file is reparsed. The cost of one edit is $O(n)$, where $n$ is the size of the changed file, instead of $O(N)$ for the whole repository.

The price is bookkeeping: the index must track which symbols came from which file, so that a reindex can remove the old symbols for that file before adding the new ones. A reindex that adds without removing leaves ghost definitions — symbols for code that no longer exists — and a ghost is a false positive the precision numbers in Section 7 will not forgive.

There is one more maintenance cost, and it is the one people forget: deletion. When a definition is removed from a file, its index entry must go too. The per-file rebuild handles this naturally, because the file's symbols are replaced wholesale. A patch-based update — "add this symbol, remove that one" — is cheaper per change but fragile, because a missed removal is a ghost and a missed addition is a miss.

Wholesale per-file replacement is the simple correct behavior, and the teaching index in this chapter is even simpler: it builds from scratch on every call, with no cache at all. That is the right default for learning. Production adds the cache, the hash, and the per-file invalidation around it — and that cache is a design decision with its own trade-offs, not an afterthought.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-use cost, repeated across a codebase, becomes a structural problem. The response is also the same in both cases: do not just try harder. Change the structure — index by span instead of reading whole files, rebuild only what changed instead of everything. That is what retrieval engineering is.

<a name="chapter-section-10"></a>

## 10. AST index, text search, and embeddings

Three mechanisms answer "where is this code", and choosing between them is easier once you have seen the index working. They differ in one thing: what they know about the code.

A **text search** matches character patterns. It is fast, it needs no parsing, it works on any file in any language, and it finds mentions as well as definitions — which is sometimes what you want, as when you are looking for every place a string appears. Its weakness is the one Section 4 measured: it cannot tell a definition from a string or a comment, and its precision collapses exactly where the code is messy.

An **AST index** matches structure. It knows definitions, scopes, and spans, and its precision on definitions is 1 by construction on parseable code. Its weakness is the one Section 5 named: it sees only what is written statically. Dynamic definitions, generated code, and runtime patching are invisible to it, and it works per language — a Python AST index knows nothing about a JavaScript file.

An **embedding search** matches meaning. It can find a function that does what you describe even when it shares no words with your query, which neither of the other two can do. Its weakness is that it returns ranked guesses, not exact locations: it can point at the wrong function with high confidence, and it has no notion of a span at all. It is a discovery tool, not an addressing tool.

These three compose. Use embeddings to discover a candidate, the AST index to resolve the candidate to an exact definition and span, and text search to find every mention of a name once you know which definition you mean. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with the AST index when you know the name of the thing you want. Add text search when you need mentions. Add embeddings when you do not know the name yet. Never use a ranking to do an index's job, and never use an index to do a ranking's job.

The common failure is the reverse: asking an embedding search for "the definition of `run` in class `A`" and accepting the top hit, which may be a different `run` in a different class, quoted in a docstring. Exact questions deserve exact mechanisms.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real debugging time.

> **Misunderstanding 1 — "The AST knows what the code does."** No. The AST knows what the code says. It records structure: definitions, scopes, spans. It does not know runtime behavior, return values, or side effects. A function that looks pure in the tree may call a network at runtime. Structure is not semantics.

> **Misunderstanding 2 — "Parsing a file runs it."** No. Parsing builds a tree; it executes nothing. A file containing `raise RuntimeError('never execute')` indexes to an empty list with no exception. The danger is importing the file to inspect it, not parsing it. Never confuse the two.

> **Misunderstanding 3 — "A name is an identity."** No. A short name is an identity only within one scope. `A.f` and `B.f` share the name `f` and are different definitions, and the same qualified name in two files is two definitions again. An identity must include every scope that could hold another definition with the same name.

> **Misunderstanding 4 — "The line number is the location."** No. A line number is a location only for the exact file version it was computed from. Insert one line at the top and every number below shifts. Store the content hash with the index, or reindex before every use, or the agent will read the wrong lines.

> **Misunderstanding 5 — "A regex is a cheaper AST."** No. A regex is a different mechanism with different accuracy. On the three-line experiment it returned three names where one was real — precision $1/3$ against the AST's $1$. The regex is cheaper to write and more expensive to use, because every false positive is context the agent reads and discards.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing an index by hand before trusting it.

### Q1 · Beginner: trace the walk

**Question.** Index this source by hand, then check against the code: `"class A:\n    def f(self):\n        pass\n    def g(self):\n        pass\n"`. Here the source defines one class with two methods, each spanning two lines.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The parser builds a `ClassDef` named `A` on line 1, a `FunctionDef` named `f` on line 2, and a `FunctionDef` named `g` on line 4. The walk enters `A`, pushes it, and records `("A", 1, 5)`: here $1$ is the class header line and $5$ is the last line of the second method's body. It descends, enters `f`, records `("A.f", 2, 3)`, pops `f`, enters `g`, records `("A.g", 4, 5)`, pops `g`, pops `A`.

**Answer.** `[("A", 1, 5), ("A.f", 2, 3), ("A.g", 4, 5)]`.

**What this teaches.** Siblings share the parent's scope but not each other's: `f` is popped before `g` is pushed, so `g` is recorded as `A.g`, not `A.f.g`. If you got `A.f.g`, the pop is missing — the single most common bug in a scope-stack walk, and the reason the push and the pop must always be a pair.

</details>

### Q2 · Calculation: precision and recall

**Question.** A file has 2 real definitions. A regex returns 5 names: the 2 real ones plus 3 false alarms. An AST index returns the 2 real ones and nothing else. Compute precision, recall, and $F_1$ for both. Here $F_1$ is the harmonic mean of precision and recall.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** For the regex: $TP = 2$, $FP = 3$, $FN = 0$. Precision is $\frac{2}{2 + 3} = \frac{2}{5} = 0.4$. Recall is $\frac{2}{2 + 0} = 1$. The $F_1$ score is $\frac{2 \cdot 0.4 \cdot 1}{0.4 + 1} = \frac{0.8}{1.4} \approx 0.571$. For the AST index: $TP = 2$, $FP = 0$, $FN = 0$. Precision is $\frac{2}{2 + 0} = 1$. Recall is $\frac{2}{2 + 0} = 1$. The $F_1$ score is $\frac{2 \cdot 1 \cdot 1}{1 + 1} = 1$.

**Answer.** Regex: precision $0.4$, recall $1$, $F_1 \approx 0.571$. AST index: precision $1$, recall $1$, $F_1 = 1$.

**What this teaches.** Perfect recall does not save a mechanism with poor precision: the regex found everything real and still scored $0.571$, because three out of five returned names were false alarms. In retrieval for agents, precision is usually the scarcer resource, because every false positive costs context and every miss can be recovered by a second query.

</details>

### Q3 · Coding: implement and test the index

**Question.** Implement `symbols(source)` and add tests for a nested async definition, a syntax error, and a file that raises when imported.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): parse the source, walk with a scope stack, record qualified names with spans. The tests in [test_lab.py](test_lab.py) check the nested case — `symbols` on the four-line file from Section 3 must return `[("A", 1, 4), ("A.run", 2, 4), ("A.run.helper", 3, 4)]` — the no-execution case, and the syntax-error case. Add a third test of your own: a file with two classes defining the same method name must return both qualified names, proving the index does not collapse duplicates.

```python
def test_duplicate_names(self):
    s = "class A:\n    def f(self): pass\nclass B:\n    def f(self): pass\n"
    self.assertEqual(symbols(s), [("A", 1, 2), ("A.f", 2, 2), ("B", 3, 4), ("B.f", 4, 4)])
```

**What this teaches.** The duplicate-name test is the test that distinguishes an index from a dictionary keyed by short name. A name-only implementation passes the nested test and fails this one. Write the test that catches the failure you actually fear, not the test that passes either way.

</details>

### Q4 · Intermediate: reading less, measured

**Question.** A file has 4,000 lines and 2,000 two-line functions. An agent needs 3 specific functions. How many lines does it read with whole-file reads, and how many with span reads? What fraction of the file is the span read?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** A whole-file read costs 4,000 lines, and the agent needs the file once, so the cost is 4,000 lines. A span read costs 2 lines per function, so 3 functions cost $3 \times 2 = 6$ lines. The fraction is $\frac{6}{4000} = 0.0015$, or 0.15 percent of the file. The saving is $4000 - 6 = 3994$ lines not read.

**Answer.** Whole-file: 4,000 lines. Span reads: 6 lines, 0.15 percent of the file.

**What this teaches.** The saving scales with file size and shrinks with the number of definitions needed: if the agent needed all 2,000 functions, the span reads would cost 4,000 lines — exactly the whole file — and the index would save nothing on reading. The index pays when the agent needs a small part of a large file, which is the common case for an edit, and it pays nothing when the agent needs everything.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that the AST index actually helps an agent fix bugs, rather than merely returning cleaner lists?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a small repository snapshot with known bugs, each labeled with the file and function that must change. Run two agents that differ only in retrieval: one uses the AST index to resolve a definition name to a span and reads only that span; the other uses text search and reads the top matches.

Use the same model, the same prompts, and the same budgets. Record, per bug: whether the correct function was edited, how many lines were read before the edit, and how many wrong files were opened. Then inject a hard case — a bug in a method whose name is duplicated in another class — and repeat.

The indexed agent should edit the right definition more often and read fewer lines. If it does not, say so in the report rather than assuming the cleaner list is better.

**Limits.** A frozen snapshot establishes mechanism behavior, not production performance. It has no dynamic definitions, no generated code, no stale index entries, and no repository-scale files. A real codebase has all four, and any of them can dominate the effect of the index. State these limits in the report, alongside the results, and do not present toy numbers as evidence about production retrieval.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

An AST index answers "where is this thing defined" by parsing the source once and recording each definition's qualified name and line span, instead of matching character patterns that cannot tell a definition from a string or a comment. The walk keeps a stack of enclosing scopes, pushing on entry and popping on exit, and the qualified name is the stack joined with dots — which is what keeps `A.f` and `B.f` apart.

Parsing never executes the source, so the index is safe to build over untrusted code, but a file that does not parse raises `SyntaxError` and must be reported, not guessed at. Measured on a three-line file, a regex scored precision $1/3$ where the AST scored $1$, and on a 4,000-line file a span read costs 2 lines against a 4,000-line whole-file read.

The index is linear to build, constant time to query, and stale the moment the file changes — so it must be bound to the content it was built from and rebuilt when that content changes. And the index is syntax, not semantics: it finds definitions exactly, and it says nothing about what the code does when it runs.

**Self-check.** Can you trace the scope stack through a nested async definition by hand and explain why the pop matters? Can you compute precision, recall, and $F_1$ for a regex and an index on the same file? Can you explain why a stale index is worse than no index, and what binds an index to the file version it was built from?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 59-ast-index --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into repository-scale indexing with module-qualified keys and incremental reindexing. Lesson 60 turns the span the index returns into a bounded file read — the point where finding the definition becomes reading exactly the lines it covers.
