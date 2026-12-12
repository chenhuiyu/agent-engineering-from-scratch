# Weighted pair counts and deterministic vocabulary training

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

BPE iteratively selects frequent adjacent symbols using word frequency, merges non-overlapping occurrences and recomputes pair counts. Frequency tie-breaking affects learned merges; a naive trainer rescans corpus each iteration while incremental counts update affected neighborhoods. Byte-level base alphabet can encode arbitrary bytes but merges and normalization affect multilingual token efficiency. Training and encoding must share ordered merge rules.

## 2. Worked counterexample

Corpus ab×3,ac×1: (a,b) count3 wins. For aaa×1, pair(a,a) count2 overlaps but only one merge in a single left-to-right pass → aa,a.

## 3. Layered experiment and research

Train several merges and implement encoder replaying learned rules; test overlapping pairs, ties, unseen Unicode and empty corpus. Compare naive rescans and incremental counting on small data; report compression by language, reversibility and vocabulary size, not language quality.

Complete the original [exercise](exercise.py) with `python scripts/check.py 65-bpe --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Corpus ('a','b','a','b') frequency2 and ('a','c') frequency3. Which adjacent pair has highest weighted count?

<details><summary>Reference answer</summary>

('a','b') appears twice in first word×2=4; ('b','a')=2; ('a','c')=3, so merge a+b. Replace nonoverlapping occurrences left to right, yielding ('ab','ab') count2. Preserve deterministic tie rule.

</details>

**Reference research design**

Train a sequence of merges on small multilingual symbol corpus, persist rule order, compare token counts before/after. Check collisions between concatenated symbols, unseen text, tie and no-pair terminal. Explain byte fallback and normalization; do not claim compatibility with a production tokenizer.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
