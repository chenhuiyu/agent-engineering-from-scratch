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

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** 100 tasks: both correct77, only old3, only new5, both fail15. Compute delta and explain significance.

<details><summary>Reference answer</summary>

Old=.80,new=.82, delta=.02; three regressions and five wins. McNemar exact two-sided for 8 discordances and minority3 is 2*(1+8+28+56)/256≈.727. This small paired effect is uncertain; do not call it significant or equivalent.

</details>

**Reference research design**

Use per-pair d for bootstrap, compare independent resampling only as a deliberately mismatched baseline. Freeze minimum practical effect, use clustered resampling if needed; compare CI and exact binary test, report wins/losses and safety regressions, not just p-value. Keep test holdout untouched during tuning.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
