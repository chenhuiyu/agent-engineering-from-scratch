# Patch coordinates and atomic validation

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Structured hunks reference original coordinates. Validate all expected old slices against one immutable base, reject overlaps and ambiguity, then apply descending by start to avoid offset shift. A unified diff may use surrounding context to relocate hunks, but fuzzy application needs explicit ambiguity policy. A valid patch is not evidence of semantic correctness; test candidate before publication.

## 2. Worked counterexample

Original [a,b,c,d], replace b→B1,B2 and d→D. Applying ascending without coordinate adjustment changes second target from d to c. Descending first replaces d then b, correct result [a,B1,B2,c,D].

## 3. Layered experiment and research

Property-test nonoverlapping random hunks against a reference single-pass assembler; include deletion, adjacent ranges and stale text. Add insertion-only hunks with anchored boundaries and reject ambiguous relocation. Measure failure vs lost-update rates compared to blind patching; never overwrite original on validation failure.

Complete the original [exercise](exercise.py) with `python scripts/check.py 91-line-hunks --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
