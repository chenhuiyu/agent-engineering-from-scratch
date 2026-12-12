# Window granularity and evidence provenance

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

For positive L,W and stride S≤W, a splitter stopping when coverage reaches L yields max(1,ceil((L−W)/S)+1) chunks. Overlap avoids split facts but inflates indexed tokens. Preserve document version, offsets and tokenizer identity; token offsets differ from bytes/characters.

## 2. Worked counterexample

L=1000,W=200,S=150 yields 7 chunks versus 5 nonoverlap. A fact spanning 195–205 crosses the nonoverlap boundary.

## 3. Layered experiment and research

Compare fixed windows vs paragraph-aware splitting at matched indexed-token budget with boundary-spanning questions; measure evidence recall, duplication, context cost and exact citation offsets. Test version updates and stale chunk invalidation.

Complete the original [exercise](exercise.py) with `python scripts/check.py 21-chunking --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Length 10 tokens, window4, overlap2. Starting at0 and advancing2 until the end, list nonempty windows if the last full window ends at10.

<details><summary>Reference answer</summary>

Half-open [0,4),[2,6),[4,8),[6,10). Overlap creates 16 indexed token occurrences for 10 unique tokens. If a policy spans [3,5), overlap gives a window containing both. Too large overlap wastes budget.

</details>

**Reference research design**

Create labeled facts straddling boundaries and variable-length sections. Sweep size/overlap; measure gold-span containment, retrieval recall, duplicate tokens and index size. Add source offsets and deterministic final-window termination; reject overlap≥window. Keep generation quality separate.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
