<!-- landing-page -->
# Know what your code depends on before you change it

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L3 · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 01 and 59, especially Python syntax (Lesson 01) and the AST index (Lesson 59)

## What you will learn

- What a module, an import statement, a syntactic dependency, the AST, and a relative import are, and how they fit together.
- How to extract the set of module names from Python source by parsing, not by text search.
- Why a from-import records the module and never the imported name.
- What the dots in a relative import mean, and how to resolve them with the importing file's own name.
- How to count the extracted names, and when the counting bound is tight.
- Why a dynamic import is invisible to static extraction, and how to record that honestly.
- What a syntax error, a conditional import, and a from-import naming an attribute each do to the graph.
- How the cost of scanning a whole repository stays linear in the amount of source.
- How parsing, resolving, and tracing compare as ways to learn what a file depends on.
- How to test an extractor without any package or file system: the contract is checkable from the code alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can trace the extraction of a short source file by hand, including relative imports.
- [ ] I can resolve a relative import from the importing file's name, and say when it is invalid.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `imports(source)` in [exercise.py](exercise.py): return the set of syntactic module names, preserving relative-import dots, and let `SyntaxError` propagate.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 89-import-graph

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 89-import-graph --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: resolve relative names against a package tree and compare the static import edges against a runtime trace of trusted fixture code; document false positives and unresolved edges.
The reference design is in the textbook, §12, Q5.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
