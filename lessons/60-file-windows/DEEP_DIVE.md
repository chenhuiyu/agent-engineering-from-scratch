# Context localization, line ranges and truncation

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Bounded file reads control context cost and data exposure. Line ranges must have a declared indexing convention and inclusive/exclusive endpoints; file version must be attached so later edits target the same snapshot. Window truncation should be observable, not silently omit evidence. Symbols may span files or exceed a fixed window, requiring iterative scoped retrieval.

## 2. Worked counterexample

Requested lines 10–20 inclusive contain 11 lines, not 10. A 5-line cap returns 10–14 with truncated=true; a signature at line14 and body line15 require another read.

## 3. Layered experiment and research

Test empty files, bounds, Unicode and last line without newline; compare fixed-radius windows, AST-span windows and whole-file context on bug localization. Report tokens, relevant-line recall, truncation and tool calls. Bind reads to revision and authorize path before opening.

Complete the original [exercise](exercise.py) with `python scripts/check.py 60-file-windows --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Windows [5,10), [8,12), [20,22). Merge overlaps; how many unique lines?

<details><summary>Reference answer</summary>

Merged [5,12) and [20,22), unique7+2=9 lines. Adjacent windows can be merged by declared policy; clipping to file length must happen consistently. Preserve source file/hash and offsets for guarded editing.

</details>

**Reference research design**

Generate targets at first/last lines, overlapping windows and long definitions. Compare fixed radius, merged intervals and AST-aware expansion under matched token budget; measure symbol/definition coverage, duplicate lines and stale-reference rejection. Read current revision before editing.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
