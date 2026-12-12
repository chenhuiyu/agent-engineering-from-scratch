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

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Original [a,b,c,d]; replace b with [B1,B2], d with [D]. Why descending application?

<details><summary>Reference answer</summary>

Ascending without offset adjustment shifts d to later index; second operation changes c. Descending d first then b yields [a,B1,B2,c,D]. Validate both old spans before applying anything; overlapping hunks reject.

</details>

**Reference research design**

Generate nonoverlapping random hunks and compare descending algorithm to single-pass reference, including deletion/adjacency/empty insertions. Test stale and ambiguous context. Compare blind patch lost-update rate vs guarded, publish only after tests and base revision check.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
