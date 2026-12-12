# Paired uncertainty and bootstrap design

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

For identical tasks define d_i=new_i−old_i; mean difference is mean(d). Resample task indices with replacement, using both scores from the same index, to estimate uncertainty while preserving pairing. Independent bootstrap of each model destroys covariance. Clustered tasks require sampling independent clusters; percentile intervals are approximate, especially at small n.

## 2. Worked counterexample

Old [1,1,0,0], new [1,0,1,1] gives d=[0,-1,1,1], mean .25. Marginal accuracy alone misses that one previous success regressed.

## 3. Layered experiment and research

Generate paired data with varying correlation and clustered paraphrases. Compare paired, independent and cluster bootstrap intervals using seeded trials and known synthetic population delta. Report sample size, resamples, interval type and per-task losses.

Complete the original [exercise](exercise.py) with `python scripts/check.py 33-paired-evals --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
