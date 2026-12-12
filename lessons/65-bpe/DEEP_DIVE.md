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
