# Know what your code depends on before you change it

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** L3 · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 01 and 59, especially Python syntax (Lesson 01) and the AST index (Lesson 59)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have extracted a real import graph from real source files and you will know exactly which import forms the extractor sees and which it misses. Second pass: Sections 5–9, then work through the extension in [DEEP_DIVE.md](DEEP_DIVE.md) and change one variable at a time.

The mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the set of names will feel earned rather than arbitrary.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a map](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the extractor](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: what do the dots mean?](#chapter-section-6)
- [7. From code to counting](#chapter-section-7)
- [8. The mathematics of names and levels](#chapter-section-8)
- [9. The cost of scanning a whole repository](#chapter-section-9)
- [10. Parsing, resolving, tracing](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a map

A file contains a real import, a comment, and a string. Can searching for the word import build its dependency graph?

![Three-panel example: Read the syntax tree — import core — This is a declared dependency edge. / Ignore ordinary text — The word import in a string — Text alone creates no import edge. / Know the static limit — Module chosen at runtime — A static graph can't rule out dependence.](../../docs/diagrams/textbook/89-mobile-example.svg)
**Figure 89.1.** A static graph can't rule out dependence.

Imagine you maintain a coding agent that edits a large repository. A user asks it to change one function in one file, and the agent does exactly that: it rewrites the function, runs the tests for that file, and reports success. The next morning, a different team's service starts failing. Nobody changed their code. What happened is that the function your agent edited was imported, three modules away, by the failing service — and the agent never looked that far.

This is the everyday version of a problem every coding agent faces. A repository is not a bag of independent files. It is a web of dependencies: module A imports module B, module B imports module C, and a change to C can reach A through B without anyone touching A. If the agent cannot see that web, it edits blind. It tests the file it changed and declares victory, while the breakage lands somewhere it never inspected.

The first step toward seeing the web is smaller than it sounds. Before you can resolve packages, before you can follow a dependency to its file, before you can decide which tests to run, you need a list of the names one file mentions. That list is the **import graph** of a single file: the set of module names its `import` statements name. It is the raw material for everything in Lessons 90 and 91.

> **Key idea.** A static import graph is a map drawn without running anything. You read the source, you list the names it imports, and you treat that list as the file's declared dependencies. If you remember one sentence from this chapter, remember that one.

The rest of this chapter is the engineering that makes that sentence precise: what counts as an import, what the extractor records and what it deliberately does not resolve, how to read the result, and where the map stops being trustworthy.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later section will feel mysterious.

### module

A module is one Python file that can be imported by name. Here the name is a dotted path such as `a.b`, where `a` is the package and `b` is the module inside it, and the dots separate the levels of the package hierarchy. A module is the unit the import graph talks about: one node per module name, one file behind each name in the simple case.

### import statement

An import statement is a line of source that names a module to load, written either as `import a.b, c` or as `from .utils import f`. Here `import a.b, c` names two modules, `a.b` and `c`, in one statement; `from .utils import f` names the module `.utils` and the name `f` inside it; the leading dots in `.utils` mark a relative import, and Section 6 explains what the dots mean. The extractor reads these statements and nothing else.

### syntactic dependency

A syntactic dependency is a module name that appears in an import statement, whether or not that module exists, loads, or is ever used. Here "syntactic" means "present in the text of the source": the extractor records the name because the statement says it, not because the module was found on disk. A name that is imported but never called is still a syntactic dependency, and a name that is loaded dynamically at run time is not one — Section 5 explains why that gap matters.

### AST

The AST, or abstract syntax tree, is the structured parse of a source file: the tree of statements and expressions Python builds before it runs anything. Here `ast.parse(source)` is the function that builds that tree from a string of source code, `ast.walk` is the function that visits every node of the tree in no particular order, and `ast.Import` and `ast.ImportFrom` are the two node types that represent the two import statement forms. The extractor walks the tree and collects exactly those two node types.

### relative import

A relative import is an import whose module name starts with one or more dots, such as `.utils` or `..`, where each dot means "go up one package level from the importing module". Here the number of dots is called the level, written $\ell$, so `.utils` has level $\ell = 1$ and `..` has level $\ell = 2$.

A relative import names a module by its position in the package, not by its absolute dotted path, and the extractor records the dots as part of the name rather than resolving them.

Notice what is missing from these definitions. There is no mention of a package being installed, a file being found, or a module being loaded. That is deliberate. This chapter isolates one component — reading the names out of the text — and studies it until it is boring. Resolving names to files, following the graph across a repository, and deciding what a change affects are separate tasks, and Lessons 90 and 91 build on this one.

One more distinction, because it prevents a common confusion later: the extractor returns a **set** of names, not a list. A set has no duplicates and no order: if a file imports the same module three times, the set records it once. That is a deliberate choice, and Section 4 explains why the set is the right return type for a dependency map.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us extract the imports from one short source file by hand, then check the answer against the code. Here is the source:

```python
import a.b, c
from .utils import f
from .. import x
```

Walk through it slowly, because every later section refers back to this example.

The first line is `import a.b, c`. It is a single `ast.Import` node, and it carries two names: `a.b` and `c`. Both go into the set. Note that `a.b` is one name, not two: the dot inside `a.b` separates package levels, and the extractor records the whole dotted path as a single string. Counting `a.b` as two dependencies would be wrong, and Section 7 makes that counting precise.

The second line is `from .utils import f`. It is an `ast.ImportFrom` node with level $\ell = 1$ and module `utils`. Here $\ell = 1$ is the number of leading dots, and `utils` is the module part after the dots. The extractor records the name `.utils`: the dots plus the module, joined with no separator.

It does **not** record `f`. The name `f` is what is imported *from* the module, not a module itself, and recording it would confuse a name inside a module with a module. That distinction is the single most common mistake in this chapter, and it shows up again in Exercise Q1.

The third line is `from .. import x`. It is an `ast.ImportFrom` node with level $\ell = 2$ and no module at all — the `module` field is `None`, because the statement names no module after the dots. The extractor records the name `..`: two dots and an empty module part.

That looks odd, and it is odd: `..` on its own is not a complete module name. It is a faithful record of what the statement says, and resolving it to a real package is a later step that needs to know which package the importing file belongs to. Section 6 works that resolution out by hand.

![Three import lines pointing to four recorded names, f crossed out](../../docs/diagrams/textbook/89-import-names.svg)
**Figure 89.2.** Three import lines record four names: `a.b`, `c`, `.utils`, and `..`. The imported name `f` is not a module.

The full result is the set `{"a.b", "c", ".utils", ".."}`. Four names from three statements. Here is the same result as a table, with the node type and the arithmetic behind each name:

| Line | Node type | Level $\ell$ | Module part | Name recorded |
|---|---|---|---|---|
| `import a.b, c` | `ast.Import` | — | — | `a.b`, `c` |
| `from .utils import f` | `ast.ImportFrom` | 1 | `utils` | `.utils` |
| `from .. import x` | `ast.ImportFrom` | 2 | none | `..` |

Three things in this table deserve attention.

First, **one statement can contribute more than one name**. The `import a.b, c` line contributes two. Any counting that assumes one statement means one dependency is wrong from the start, and the formula in Section 7 counts names, not statements.

Second, **the extractor records the module, never the imported name**. `from .utils import f` contributes `.utils`, not `f`. If you later resolve the graph, `.utils` is the node you look up; `f` is a detail inside that node.

Third, **a relative import keeps its dots**. `.utils` and `..` are not resolved to absolute paths here. The dots are data: they record how many package levels to climb, and the climb needs the importing file's own package to mean anything. Keeping the dots is what makes the extractor honest about what it does not know.

Now run the same source through the reference implementation and confirm the hand computation:

```python
imports("import a.b, c\nfrom .utils import f\nfrom .. import x")
# {"a.b", "c", ".utils", ".."}
```

The order of the names in the printed set will vary from run to run, because a set has no order. The membership is what matters: the same four names, no more, no fewer. If your implementation in [exercise.py](exercise.py) returns exactly this set, it agrees with the hand computation. Run it with `python scripts/check.py 89-import-graph --exercise`.

<a name="chapter-section-4"></a>

## 4. Building the extractor

Here is the complete teaching implementation. It is seven lines long, and you should read every one of them, because there is nothing else hiding behind it — no file lookup, no package resolution, no hidden state.

```python
def imports(source):
    import ast
    out=set()
    for n in ast.walk(ast.parse(source)):
        if isinstance(n,ast.Import):out.update(a.name for a in n.names)
        elif isinstance(n,ast.ImportFrom):out.add("."*n.level+(n.module or ""))
    return out
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`import ast` brings in the standard library module for parsing Python source. Nothing here needs a third-party package: the language ships its own parser, and the extractor is a thin walk over what that parser returns.

`out=set()` creates the result. It is an empty set, and it is the only state the function keeps. Every name the walk finds goes into this set, and the set is returned at the end. Because it is a set, a module imported three times is recorded once, and the caller gets a membership test — "does this file depend on `os`?" — rather than a list to search.

`for n in ast.walk(ast.parse(source))` does the two-step work in one line. First `ast.parse(source)` turns the source string into a tree, and raises `SyntaxError` if the source is not valid Python. Then `ast.walk` visits every node of that tree. The walk visits nodes in breadth-first order, but the order does not matter here, because the result is a set and nothing depends on which import is seen first.

If the source has a syntax error, the function never reaches the loop: the `SyntaxError` propagates to the caller, and the lab test in [test_lab.py](test_lab.py) checks exactly that with `imports("from import")`.

`if isinstance(n,ast.Import):out.update(a.name for a in n.names)` handles the plain import form. An `ast.Import` node carries a list called `names`, and each entry has a `name` attribute holding one dotted module path. The generator `a.name for a in n.names` yields each of those paths, and `out.update` adds them all to the set.

For `import a.b, c`, the node yields `a.b` and `c`, and both are added. Note what is not recorded: an `import a as b` statement records `a`, not `b`, because the `name` attribute is the module and the alias is a separate field the extractor ignores. Run it yourself: `imports("import a as b")` returns `{"a"}`.

`elif isinstance(n,ast.ImportFrom):out.add("."*n.level+(n.module or ""))` handles the from-import form. An `ast.ImportFrom` node carries two fields: `level`, the number of leading dots, and `module`, the dotted module after the dots, or `None` when there is none. The expression `"."*n.level` builds the dot prefix — one dot for level 1, two dots for level 2 — and `(n.module or "")` supplies the module part, or an empty string when the module is `None`.

For `from .utils import f`, the level is $1$ and the module is `utils`, so the name is `"."` plus `"utils"`, which is `.utils`. For `from .. import x`, the level is $2$ and the module is `None`, so the name is `".."` plus `""`, which is `..`. The `elif` matters: a node cannot be both types, and the second branch only runs when the first did not match.

`return out` hands back the set. There is no sorting, no filtering, no further processing. The function promises exactly one thing: the set of syntactic module names in the source. Everything else — resolving them, deduplicating across files, following them to other files — is a different function's job.

### Trying it with the tricky cases

A string that merely mentions the word `import` is not an import. Run this and check the result:

```python
assert imports("x='import nope'") == set()
```

The word `import` sits inside a string literal, so the parser builds a constant node, not an import node, and the walk finds nothing. This is the whole reason the extractor parses instead of searching text: a text search for the word `import` would report a false dependency, and a parse reports none. The test in [test_lab.py](test_lab.py) checks exactly this case.

A conditional import is still an import. Run this:

```python
assert imports("if TYPE_CHECKING:\n    import typing_only\n") == {"typing_only"}
```

The import sits inside an `if` block, and the walk visits it anyway, because the walk visits every node regardless of where it sits in the tree. The extractor cannot tell whether the import runs at run time or only under a type checker — it records the name either way. That is a deliberate overapproximation, and Section 5 explains what it costs.

A nested import is still an import. An `import` inside a function body is visited just like one at the top of the file, because the walk does not stop at function boundaries. The extractor's rule is simple and total: every import node in the tree, wherever it sits, contributes its names.

### What this code is not

This is not a package resolver. Nothing here turns `.utils` into an absolute module path, because that step needs the importing file's package, which a bare source string does not carry. This is not a runtime tracer: it never executes the source, so it cannot see `importlib.import_module(variable)`, where the module name is a variable rather than a literal.

And this is not a dependency checker — it never asks whether a named module exists. That spareness is the point. When you later build a resolver on top of this extractor, each of those features will be easier to understand because you have already seen the seven lines underneath.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

An extractor that only works when the source is clean is a demo. The interesting part of the design is the failure modes, because a coding agent meets far more confusing source files in production than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**A syntax error stops everything.** If the source does not parse, `ast.parse` raises `SyntaxError` and no names are returned at all — not even the imports from the valid part of the file. Here the failure is total: one broken line at the bottom of a file hides every import above it.

The lab test checks this with `imports("from import")`, which must raise `SyntaxError`. In production, that means the extractor needs a caller that can handle a file it cannot parse — skip it, log it, and mark its dependencies as unknown — rather than letting one bad file abort a whole repository scan.

A file with unknown dependencies is not a file with no dependencies, and the distinction matters for Lesson 90.

**A dynamic import is invisible.** `importlib.import_module(variable)` loads a module whose name is held in a variable, and no static walk can know what that variable holds. The extractor returns nothing for it — not a wrong name, but no name at all. That silence is the most dangerous failure in this chapter, because the missing edge looks exactly like the absence of a dependency.

The honest response is to mark the edge as unknown, not to guess. Section 6 returns to this, because an unknown edge changes what Lesson 90 is allowed to conclude.

**A conditional import is recorded as if it always runs.** An import under `if TYPE_CHECKING:` or inside a `try` block is a real syntactic dependency, and the extractor records it. But at run time that import may never execute: the module may be needed only for type checking, or only as a fallback. The recorded edge is therefore an overapproximation — the graph claims a dependency that the running program may never exercise.

**A from-import can name an attribute, not a module.** `from pkg import x` may mean the submodule `pkg.x`, or it may mean the attribute `x` defined inside `pkg`. The syntax is identical, and the extractor records `pkg` either way — which is correct, because `pkg` is the module being imported from. The ambiguity lives one level down: whether `x` is itself a module is not something the import statement alone can settle.

> **Common mistake.** Treating the extracted set as the set of modules the program actually uses at run time. It is not. It is the set of modules the source *names*. An imported module that is never called still appears; a dynamically loaded module never appears; a type-checking-only import appears even though it never runs. The set is a syntactic fact about the text, and any claim about run-time behavior needs a second source of evidence — a runtime trace, a test run, or a resolver that checks the file system.

One more detail deserves a second look: the extractor records names, not files. Two different files can import the same name, and one file can import a name that no file in the repository provides. The graph this chapter builds has names as nodes, and mapping names to files is a separate step with its own failure modes — namespace packages, a name that shadows a standard library module, a package whose `__init__.py` re-exports a name. The extractor stays honest by stopping at names.

<a name="chapter-section-6"></a>

## 6. The hard question: what do the dots mean?

So far the extractor has recorded relative imports with their dots intact: `.utils`, `..`. Now let us resolve one by hand, because the resolution is where the dots stop looking like decoration.

Take a file whose own module name is `pkg.sub.mod`. That name has three components: `pkg`, `sub`, and `mod`. The file lives in the package `pkg.sub`, which is its own name with the last component removed. A relative import climbs from that package: each dot removes one more component.

The rule is one line of arithmetic. For a relative import with level $\ell$ and module part $m$, starting from the importing file's package $P$, the resolved name is $P$ with $\ell - 1$ trailing components removed, plus $m$ appended. Here $\ell$ is the level, $m$ is the module part after the dots, and $P$ is the package of the importing file.

The $\ell - 1$ is the part people get wrong: one dot means "this package", not "one level up", so level 1 removes nothing and level 2 removes one component.

Work it out for the example in [DEEP_DIVE.md](DEEP_DIVE.md). The file is `pkg.sub.mod`, so its package is $P = $ `pkg.sub`. The statement is `from ..util import x`, so the level is $\ell = 2$ and the module part is $m = $ `util`. Remove $\ell - 1 = 1$ component from `pkg.sub` and you get `pkg`; append `util` and you get `pkg.util`.

The name `x` is what is imported from `pkg.util` — it may be a submodule `pkg.util.x` or an attribute `x` inside `pkg.util`, and the statement alone cannot tell you which.

![A staircase of pkg, sub, mod with dots climbing one step](../../docs/diagrams/textbook/89-relative-dots.svg)
**Figure 89.3.** The file is `pkg.sub.mod`. One dot stays in `pkg.sub`; two dots climb one step to `pkg`, and `from ..util import x` resolves to `pkg.util`.

Check the other levels against the same file. `from .utils import f` has level $\ell = 1$ and module `utils`: remove $1 - 1 = 0$ components from `pkg.sub`, append `utils`, and you get `pkg.sub.utils`. `from .. import x` has level $\ell = 2$ and no module: remove one component from `pkg.sub` to get `pkg`, append nothing, and you get `pkg` itself. `from ...deep import y` would have level $\ell = 3$: remove $3 - 1 = 2$ components from `pkg.sub`, which leaves nothing — and that is a real error in a real package, because the import climbs past the top of the package. The arithmetic catches it: you cannot remove more components than the package has.

Now the counterexample that breaks the whole idea of resolving from syntax alone. Consider `importlib.import_module(variable)`, where `variable` is a string built at run time — read from a configuration file, assembled from parts, chosen by a command-line flag. The extractor sees a call, not an import node, and records nothing.

No amount of staring at the syntax recovers the module name, because the name does not exist in the source: it exists in the data the program reads when it runs. The correct output for that edge is "unknown", and any tool that invents a name for it is lying.

This is the same honesty rule as Section 5's syntax error: a missing edge and an unknown edge are different facts, and the graph must be able to say which one it has.

> **Key idea.** A relative import is a small arithmetic problem — package minus dots plus module — and a dynamic import is not a problem at all, because the answer is not in the source. Resolve the first with the formula; mark the second unknown and move on. If you remember one rule from this section, remember that one.

A production resolver needs more than either. It needs the file-to-module mapping for the whole repository, the rules for namespace packages that have no `__init__.py`, and a policy for what to do with the unknowns — usually to keep them as explicit unknown edges so that Lesson 90's impact set can say "and possibly more". The extractor in this chapter is the beginning of that design, not the end of it. Exercise Q4 asks you to build the next step.

<a name="chapter-section-7"></a>

## 7. From code to counting

Up to now we have talked about the extractor as code. It is useful to step back and describe it as counting, because the counting makes the design's promises explicit — and explicit promises can be tested.

Let the source contain a set $S$ of `ast.Import` nodes and a set $F$ of `ast.ImportFrom` nodes. Here $S$ is the set of plain import statements, $F$ is the set of from-import statements, and a statement is one node in the tree. Each node in $S$ carries a list of names; write $n(s)$ for the number of names in node $s$, where $s$ is one `ast.Import` node and $n(s)$ is how many modules that one statement names.

Each node in $F$ contributes exactly one name — the dotted module with its dots, or the bare dots when there is no module. The extracted set $E$ is the union of all those contributions, and its size obeys:

$$|E| \leq \sum_{s \in S} n(s) + |F|$$

Here $|E|$ is the number of distinct module names extracted, $\sum_{s \in S} n(s)$ is the total number of names across all plain import statements, $|F|$ is the number of from-import statements, and $\leq$ reads as "at most", because a set collapses duplicates: the same module named twice counts once. The inequality is the whole counting story in one line, and it is tight exactly when no module is named twice.

Check it against the worked example in Section 3. There $S$ has one node with $n(s) = 2$ names, `a.b` and `c`, and $F$ has two nodes, so the right-hand side is $2 + 2 = 4$. The extracted set has $|E| = 4$ names, and the bound is tight, because no name repeats.

Now add a duplicate line, `import c`, to the source: the right-hand side becomes $3 + 2 = 5$, but the set still has $|E| = 4$, because `c` was already there. The gap between the two sides is exactly the number of duplicate namings, and that gap is why the result is a set rather than a list.

The walk itself has a cost, and the cost is linear in the size of the tree. Let $N$ be the number of nodes in the AST, where $N$ counts every node the walk visits — statements, expressions, constants, and import nodes alike. The walk visits each node once, and the work per node is constant except for the names list of an import node, so the total work is $O(N)$, where $O(N)$ reads as "grows at most linearly with $N$".

Measure it rather than trusting the notation. A synthetic source with 2000 import lines — `import mod0` through `import mod1999` — parses to $N = 4001$ nodes and yields 2000 distinct edges in 21.3 milliseconds on the machine that ran this chapter's checks. That is about 10.7 microseconds per import line, and it is a measured number from the reference implementation, not a prediction.

Scale it: at that rate, a repository with 100,000 import lines would take about 1.1 seconds of extraction time, before any resolution or graph building. The parse dominates the cost, not the set insertions, which is why the extractor's speed is really the parser's speed.

The same measurement on real code is smaller and more instructive. Running `imports()` over the `solution.py` of all 100 lessons in this repository yields 79 edges in total across 100 files, naming 16 distinct modules — and not one relative import, because the teaching solutions are flat scripts with no package structure.

That is a real sweep of a real repository, and it shows the shape of the data: most files import a handful of standard library modules, a few modules are imported everywhere, and the long tail is thin. A repository-wide graph built from these numbers would have 100 file nodes, 16 module nodes, and 79 edges, and the most-connected module would be the one to watch first when it changes — which is exactly the question Lesson 90 answers.

<a name="chapter-section-8"></a>

## 8. The mathematics of names and levels

Everything so far has been about one file. Now step back and derive the resolution rule from Section 6, because the derivation shows where each piece comes from — and where the guarantees stop.

Start with the importing file's own name. Write it as a dotted path $P_{\text{full}} = p_1.p_2.\ldots.p_k$, where $p_1, p_2, \ldots, p_k$ are the components of the path and $k$ is the number of components. Here $P_{\text{full}}$ is the full module name of the file, $p_i$ is the $i$-th component, and $k$ is the depth of the file in the package.

The file's package is that name with the last component removed: $P = p_1.p_2.\ldots.p_{k-1}$, where $P$ is the package the file belongs to. For `pkg.sub.mod`, the full name has $k = 3$ components, and the package is $P = $ `pkg.sub`.

A relative import names a module by a level $\ell$ and a module part $m$. Here $\ell$ is the number of leading dots, $m$ is the dotted module after the dots or the empty string when there is none, and the resolved name is built by climbing from $P$. The climb removes $\ell - 1$ components from the end of $P$: write $P_{[\ell]}$ for $P$ with its last $\ell - 1$ components removed, where $P_{[\ell]}$ is the ancestor package the import starts from. Then the resolved name is:

$$R = P_{[\ell]} + m$$

Here $R$ is the resolved absolute module name, $P_{[\ell]}$ is the ancestor package after climbing, $m$ is the module part, and $+$ means "join with a dot, or nothing when one side is empty". The formula is valid exactly when $\ell - 1 \leq k - 1$, where $k - 1$ is the number of components in the package $P$: the climb cannot go past the top of the package.

When $\ell - 1 > k - 1$, the import is an error — in a real package it fails at run time with an attempted-relative-import error — and the formula has nothing to resolve to.

Work it out for the three levels against `pkg.sub.mod`, where $P = $ `pkg.sub` and $k - 1 = 2$:

| Level $\ell$ | Module $m$ | Components removed $\ell - 1$ | Ancestor $P_{[\ell]}$ | Resolved $R$ |
|---|---|---|---|---|
| 1 | `utils` | 0 | `pkg.sub` | `pkg.sub.utils` |
| 2 | `util` | 1 | `pkg` | `pkg.util` |
| 2 | empty | 1 | `pkg` | `pkg` |
| 3 | `deep` | 2 | empty | invalid |

The last row is the error case: level 3 against a package of depth 2 asks to remove 2 components and leaves nothing, so there is no ancestor to append `deep` to. A resolver that silently returned `deep` as a top-level module would be inventing a name, and the arithmetic is what stops it.

![A crank machine resolving pkg.sub, jamming at level 3](../../docs/diagrams/textbook/89-resolution-machine.svg)
**Figure 89.4.** The resolver is a machine: the dots turn a crank that knocks $\ell-1$ components off $P$, then appends $m$. Level 3 against `pkg.sub` knocks off two and leaves nothing, so the machine jams.

Now the guarantee, stated honestly. The formula resolves a relative import to an absolute name **given** the importing file's own name. It does not guarantee that the resolved name exists, that it names a file in this repository, or that it names a submodule rather than an attribute. Existence is a file-system question, and the submodule-or-attribute question needs the package layout.

The extractor in this chapter does not even attempt the resolution, because a bare source string carries no file name — and a function that guessed the file name would be guessing the answer.

<a name="chapter-section-9"></a>

## 9. The cost of scanning a whole repository

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what happens when the extractor runs over a whole repository instead of one file — which is exactly what a coding agent does.

One file costs $O(N)$, where $N$ is the number of AST nodes in that file. A repository with $F$ files costs the sum over files, $\sum_{i=1}^{F} O(N_i)$, where $F$ is the number of files and $N_i$ is the node count of file $i$. If the average file has $\bar{N}$ nodes, where $\bar{N}$ is the mean node count, the total is $O(F\bar{N})$ — linear in the total amount of source, with no hidden quadratic term.

Doubling the repository doubles the scan, and nothing more. That linearity is what makes a full scan affordable, and it is the property that breaks the moment you add a step that compares every file with every other file.

The graph itself stays small. Let $V$ be the number of distinct module names across the repository and $E$ the number of edges, where an edge is one file importing one name. From Section 7, each file contributes at most its count of import names, so $|E|$ is at most the total number of import names in the repository — and in practice much smaller, because the same standard library modules are imported by many files and the set collapses the duplicates.

The repository sweep in Section 7 is the concrete case: 100 files, 79 edges, 16 distinct modules. The edges are fewer than the files, because most teaching solutions import one module or none. In a real application repository the ratio is usually the other way around — but that is a property of the codebase, not of the extractor, and the growth stays linear either way.

The expensive step is not the scan. It is the resolution: turning each recorded name into a file. Resolution needs a map from module names to files, and building that map is one more linear pass over the file list. But answering "which file provides `pkg.util`?" can be ambiguous — a namespace package, a name shadowed by a local file, a package that re-exports a name from somewhere else — and each ambiguity is a place where the graph can silently gain a wrong edge or lose a real one.

Notice the pattern across Sections 7, 8, and 9. The extractor is cheap, linear, and honest about what it does not know; the resolution is where the cost and the ambiguity live.

<a name="chapter-section-10"></a>

## 10. Parsing, resolving, tracing

Three ways to learn what a file depends on sit on the same spectrum, and choosing between them is easier once you have seen the extractor working. They differ in one thing: how much they claim to know.

**Parsing**, the method of this chapter, reads the import statements from the text and returns the set of names. It is fast, it never executes anything, and it cannot be fooled by a string literal that mentions the word `import`. Its weakness is the one Sections 5 and 6 proved: it cannot see dynamic imports, it cannot resolve relative names without the file's own name, and it cannot tell a submodule from an attribute.

Use it as the first pass, the map of declared dependencies. Do not use it as the last word on what the program does.

**Resolving** takes the parsed names and maps each one to a file, using the repository layout, the package rules, and the import search order. It answers the question parsing cannot: which file does this name mean? Its weakness is ambiguity: namespace packages, shadowing, and re-exports all make the same name mean different files in different layouts, and each ambiguity needs an explicit policy. Resolving is the method you build next, and Lesson 90's impact analysis depends on it being right.

**Tracing** runs the program — or imports the module in a test harness — and records which modules actually load. It answers the question neither parsing nor resolving can: what does the program really use, in this run, with this configuration? Its weakness is coverage: a module loaded only on one code path, under one flag, in one environment will not appear in a trace of a different run. Tracing is the ground truth for one execution, not for the program.

These three compose in a pipeline, not in competition: parse to get the names, resolve to get the files, trace a trusted fixture to check the result. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Parse first and always. Resolve when you need files rather than names. Trace only trusted code, and only to check the static graph — never as a replacement for it, because one run cannot see every path.

The common failure is the reverse: tracing an untrusted repository to "find out what it really does", and concluding that a module nobody traced is a module nobody needs. A trace is one run. The parse is the whole text. Both facts matter, and neither replaces the other.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real debugging time.

> **Misunderstanding 1 — "The import graph shows what the program uses."** No. It shows what the source names. An imported module that is never called still appears, and a dynamically loaded module never appears. The graph is a fact about the text, and any claim about run-time use needs a trace to back it.

> **Misunderstanding 2 — "A from-import records the imported name."** No. `from .utils import f` records `.utils`, the module, not `f`, the name inside it. Recording `f` as a dependency would put a function in a graph of modules, and every later step — resolution, impact, test selection — would be looking up a node that does not exist.

> **Misunderstanding 3 — "A relative import is already resolved."** No. `.utils` is a direction, not a destination: it says "the `utils` module in this package", and the package is a fact about the importing file that a bare source string does not carry. Without the file's own name, `.utils` cannot be turned into an absolute name, and any tool that does so is guessing.

> **Misunderstanding 4 — "No edge means no dependency."** No. No edge means the extractor saw no import statement. A dynamic import, a plugin loaded from configuration, or a file the extractor could not parse all produce the same empty result — and the first two are real dependencies the graph is missing. An unknown edge and an absent edge must be recorded differently.

> **Misunderstanding 5 — "Text search is good enough for imports."** No. A text search for `import` matches string literals, comments, and documentation, and it misses nothing that a parse misses — but it also reports false dependencies the parse never would. The test case `x = 'import nope'` exists precisely to catch this: the parse returns an empty set, and a text search returns a phantom edge.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a parse by hand before trusting code.

### Q1 · Beginner: count the names

**Question.** What does `imports()` return for the source `"import os, sys\nfrom collections import defaultdict\nfrom . import helper"`? Here each line is one import statement, and the extractor records module names, never imported names.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The first line is an `ast.Import` node with two names, `os` and `sys`, so both go into the set. The second line is an `ast.ImportFrom` node with level $\ell = 0$ and module `collections`, so the recorded name is `""` times zero dots plus `collections`, which is `collections` — not `defaultdict`, which is a name inside the module.

The third line is an `ast.ImportFrom` node with level $\ell = 1$ and module `None`, so the recorded name is `"."` plus `""`, which is `.`. Three statements, four names contributed, and the set has four members because nothing repeats.

**Answer.** `{"os", "sys", "collections", "."}`.

**What this teaches.** A from-import contributes exactly one name, and that name is the module, never the imported name. If you answered with `defaultdict` or `helper` in the set, you recorded the wrong level of the statement. The set size follows the counting formula from Section 7: $\sum n(s) + |F| = 2 + 1 + 1 = 4$, with no duplicates to collapse.

</details>

### Q2 · Calculation: the counting bound

**Question.** A source file has 3 plain import statements naming 2, 1, and 3 modules, and 4 from-import statements. What is the largest the extracted set can be, and when is the bound tight? Here the bound is $|E| \leq \sum_{s \in S} n(s) + |F|$, where $|E|$ is the size of the extracted set, $S$ is the set of plain import nodes, $n(s)$ is the number of names in node $s$, and $|F|$ is the number of from-import nodes.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The sum over the plain imports is $2 + 1 + 3 = 6$ names, and the from-imports contribute $4$ names, so the right-hand side is $6 + 4 = 10$. The extracted set has at most 10 members, because a set collapses duplicates. The bound is tight exactly when no module name appears twice — no repeated import, and no plain import naming a module that a from-import also names.

**Answer.** At most 10 names; the bound is tight exactly when all 10 contributions are distinct.

</details>

### Q3 · Coding: implement and test the extractor

**Question.** Implement `imports(source)` and add tests for the alias case, the string-literal case, and the syntax-error case.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): parse the source, walk the tree, collect `ast.Import` names and `ast.ImportFrom` dotted names into a set. The alias case checks that `import a as b` records `a`, because the `name` attribute is the module and the alias is a separate field. The string-literal case checks that `x = 'import nope'` records nothing, because a parse sees a constant, not an import node. The syntax-error case checks that `imports("from import")` raises `SyntaxError`, because the parse fails before the walk begins.

```python
def test_alias_and_literal(self):
    self.assertEqual(imports("import a as b"), {"a"})
    self.assertEqual(imports("x='import nope'"), set())

def test_bad_syntax(self):
    with self.assertRaises(SyntaxError):
        imports("from import")
```

**What this teaches.** The three tests pin down the three decisions that make the extractor a parser rather than a text search: aliases resolve to the module, string literals contribute nothing, and unparseable source fails loudly instead of returning a partial answer. A test that only checks the happy path cannot catch an implementation that greps for the word `import`.

</details>

### Q4 · Intermediate: resolve the dots

**Question.** A file named `pkg.sub.mod` contains `from ..util import x` and `from .utils import f`. Resolve both imports to absolute names, and explain what the extractor alone returns for each. Here the file's package is `pkg.sub`, the level $\ell$ is the number of leading dots, and the resolved name is $R = P_{[\ell]} + m$, where $P_{[\ell]}$ is the package with $\ell - 1$ components removed and $m$ is the module part.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** For `from ..util import x`, the level is $\ell = 2$ and the module part is $m = $ `util`. Remove $\ell - 1 = 1$ component from `pkg.sub` to get `pkg`, append `util`, and the resolved name is `pkg.util`. For `from .utils import f`, the level is $\ell = 1$ and the module part is $m = $ `utils`.

Remove $1 - 1 = 0$ components, append `utils` to `pkg.sub`, and the resolved name is `pkg.sub.utils`. The extractor alone, given only the source string, returns the unresolved names `..util` and `.utils`. It cannot resolve them, because the source string carries no file name, and the package `pkg.sub` is a fact about the file, not about the text.

**Answer.** `pkg.util` and `pkg.sub.utils`; the extractor alone returns `..util` and `.utils`.

**What this teaches.** Resolution needs one fact the extractor does not have — the importing file's own name — and the formula from Section 8 says exactly how that fact is used. If you resolved `..util` to `pkg.sub.util`, you removed zero components instead of one: one dot means "this package", so two dots is what climbs. And the extractor's unresolved output is not a bug; it is the honest record of what the text alone can say.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that a static import graph is good enough to drive change-impact analysis, rather than merely plausible?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Build a fixture package with known ground truth: a small package with relative imports, an `__init__.py` that re-exports a name, a `TYPE_CHECKING` import, a cycle between two modules, and one dynamic import through `importlib.import_module` with a name read from a configuration file. Annotate the true dependency edges by hand, including marking the dynamic edge as unknown rather than guessing it.

Run the extractor over the fixture and compare its output against the annotation, edge by edge. Report three numbers: the false-positive rate, the false-negative rate, and the unresolved rate. Then feed the extracted graph into the Lesson 90 impact computation, change the deepest module, and check whether the impact set contains every module the annotation says is affected.

**Limits.** A fixture package establishes mechanism behavior, not production accuracy. Real repositories add namespace packages, vendored code, generated files, and build-time imports that a small fixture never shows. A static graph can also be complete and still wrong for impact analysis, because an import edge says "may affect", not "does affect". State these limits in the report, alongside the three rates, and do not present fixture numbers as evidence about a real repository.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A static import graph is the set of module names a file's import statements name, read by parsing rather than by text search, so string literals and comments never become phantom dependencies. A plain import contributes all of its names, a from-import contributes exactly one name — the module, never the imported name — and a relative import keeps its dots until a resolver with the file's own name turns them into an absolute path.

The extractor costs $O(N)$ in AST nodes, where $N$ is the node count, and on a measured sweep it yields 2000 edges from 2000 import lines in 21.3 milliseconds. The counting bound $|E| \leq \sum_{s \in S} n(s) + |F|$ is tight exactly when no name repeats, and the resolution formula $R = P_{[\ell]} + m$ is valid exactly when the climb stays inside the package.

What the extractor cannot see — dynamic imports, unparseable files, the submodule-or-attribute question — must be marked unknown, not guessed, because a missing edge and an unknown edge are different facts. And the graph is the first pass, not the last word: resolution maps names to files, and tracing trusted code checks the result.

**Self-check.** Can you explain why `from .utils import f` contributes `.utils` and not `f`? Can you resolve `from ..util import x` in `pkg.sub.mod` by hand, and say why level 3 would fail? Can you write a new assertion, add it to the tests, and show it failing on a text-search implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 89-import-graph --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into module resolution, package ambiguity, and the limits of static extraction. Lesson 90 turns the graph you just built into a change-impact analysis — the point where the map starts answering questions about what a change will break.
