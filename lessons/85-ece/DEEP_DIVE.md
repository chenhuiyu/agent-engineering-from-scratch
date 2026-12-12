# Calibration estimators and binning sensitivity

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

ECE=Σ_b(n_b/N)·abs(mean confidence−accuracy). Finite sample noise makes the absolute gap upward-biased even for a perfectly calibrated generator in expectation; coarse bins can hide opposite errors that cancel. Equal-width and equal-mass bins answer different diagnostic questions. Brier/NLL are proper scores, while ECE is bin-dependent and not a proper scoring rule by itself.

## 2. Worked counterexample

Four cases p=.4,.4,.6,.6 with labels 1,1,0,0: one bin confidence=.5,accuracy=.5,ECE=0; two bins each gap .6, ECE=.6. A coarse estimate concealed miscalibration.

## 3. Layered experiment and research

Generate calibrated Bernoulli labels and systematic over/underconfidence; compare equal-width and quantile bins at 5/10/20, with bootstrap intervals. Plot reliability curves, Brier and NLL, stratify by task/user group and freeze any recalibration on validation only.

Complete the original [exercise](exercise.py) with `python scripts/check.py 85-ece --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** p=[.4,.4,.6,.6], y=[1,1,0,0]. ECE with one bin vs two bins splitting .5?

<details><summary>Reference answer</summary>

One bin mean confidence=.5, accuracy=.5 →0. Two bins each absolute gap=.6, ECE=.6. A single coarse bin hides systematic under/overconfidence. ECE depends on sample size and binning.

</details>

**Reference research design**

Simulate calibrated Bernoulli labels and biased confidence, compare equal-width/equal-mass 5/10/20 bins with reliability curves, bootstrap intervals, Brier and NLL. Fit calibration on dev only and stratify by task. Handle empty bins and confidence endpoints.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
