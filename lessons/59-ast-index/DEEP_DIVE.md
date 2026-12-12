# Structural code retrieval and lexical scope

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

An AST captures syntax nodes and source locations, not runtime behavior. Index qualified names, definition spans, scope and import metadata; repeated names require file/module identity. Parsing a file is roughly linear in syntax size; full indexing is O(total source) before database overhead. Dynamic imports, decorators and monkey patching limit static resolution.

## 2. Worked counterexample

Two classes each define run; a name-only map overwrites one. Qualified keys module:A.run and module:B.run preserve both. A nested def may shadow a global name without replacing its global entry.

## 3. Layered experiment and research

Build index over a small public repository snapshot; compare substring, symbol and qualified lookup on labeled queries. Test nested classes/functions, aliases and syntax errors. Reindex changed files only, verify stale definitions removed; report recall, lines retrieved and indexing cost. Never execute parsed source.

Complete the original [exercise](exercise.py) with `python scripts/check.py 59-ast-index --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
