<!-- landing-page -->
# AST symbol indexing

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../05-tool-calling/README.md)

> **Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)** — the complete textbook treatment, with the story, the definitions, worked examples, the code explained line by line, the failure modes, the derivations, and exercises Q1–Q5 with full solutions.

**L3 · 90–180 min · Python 3.11+ standard library**

## What you will learn

- How to parse a Python file into an abstract syntax tree without executing any of it.
- How to walk the tree with a scope stack and record qualified names with line spans.
- Why a qualified name keeps `A.f` and `B.f` apart when a bare name cannot.
- How to measure a retrieval mechanism with precision, recall, and the $F_1$ score.
- Why a span read costs lines proportional to the definition, and a whole-file read costs lines proportional to the file.
- When an index goes stale, and what binds it to the file version it was built from.

## What you need

- Python 3.11 or newer, standard library only.
- No GPU, no API key, no account, no network access.
- A terminal and a text editor.
- About 90–180 minutes, including the exercises.

## Where this lesson sits

- Builds on: [Lesson 05, tool calling](../05-tool-calling/README.md), which gives the agent its first tools, and [Lesson 09, RAG retrieval](../09-rag-retrieval/README.md), which asks how an agent finds the right context.
- Leads to: [Lesson 60, file windows](../60-file-windows/README.md), which turns the span the index returns into a bounded file read.
- In the textbook arc, this is the first of three chapters on code as context: finding definitions here (59), reading bounded windows in Lesson 60, and editing under a guard in Lesson 61.

## Done means

- All lab tests pass (see below).
- You can trace the scope stack through a nested async definition by hand and explain why the pop matters.
- You can compute precision, recall, and $F_1$ for a regex and an index on the same file.
- You can explain why a stale index is worse than no index, and what binds an index to the file version it was built from.
- You can state when an AST index is the right tool and when it is blind — dynamic definitions, generated code, runtime patching.

## Run the lab

1. Read [test_lab.py](test_lab.py): each test names the contract it protects.
2. Implement `symbols(source)` in [exercise.py](exercise.py).
3. Run the tests against your implementation:

```bash
python scripts/check.py 59-ast-index --exercise
```

4. Compare with the reference implementation:

```bash
python scripts/check.py 59-ast-index
```

The second command runs the same tests against [solution.py](solution.py).

## After the lab

- Read [DEEP_DIVE.md](DEEP_DIVE.md) for the advanced companion to this chapter.
- Continue to [Lesson 60, file windows](../60-file-windows/README.md).

## Files

- [TEXTBOOK.md](TEXTBOOK.md) — the full chapter. Start here.
- [exercise.py](exercise.py) — the lab: implement the AST symbol index.
- [solution.py](solution.py) — the reference implementation.
- [test_lab.py](test_lab.py) — the tests your implementation must pass.
- [DEEP_DIVE.md](DEEP_DIVE.md) — advanced reading: repository-scale indexing, module-qualified keys, and incremental reindexing.
