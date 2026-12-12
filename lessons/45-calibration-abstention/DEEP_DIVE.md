# Probability calibration versus selective risk

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Brier score mean((p−y)^2) is a proper score for binary probabilities. Calibration asks if cases with confidence p succeed about p; discrimination asks whether correct answers outrank incorrect ones. For threshold τ, coverage=accepted/N and selective risk=errors/accepted. Higher threshold need not lower empirical risk if ranking is poor. Empty accepted set has undefined risk.

## 2. Worked counterexample

p=[.9,.8,.6,.2], y=[1,0,1,0]. τ=.8 accepts 2, risk=.5; τ=.95 accepts none. A constant .5 predictor can be calibrated on balanced data but not discriminate.

## 3. Layered experiment and research

Fit threshold on validation for minimum coverage and risk target, then freeze test. Compare raw confidence, simple calibrated bins and external verifier; plot risk-coverage and Brier, subgroup drift and paired intervals.

Complete the original [exercise](exercise.py) with `python scripts/check.py 45-calibration-abstention --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Four predictions confidence [.9,.8,.6,.4], outcomes [1,0,1,0]. Threshold .8. Coverage and risk among accepted?

<details><summary>Reference answer</summary>

Accept first two, coverage2/4=.5, risk1/2=.5. High confidence did not guarantee correctness. If accept none, coverage0 and conditional risk undefined, not automatically safe utility. Use costs and mandatory escalation rules.

</details>

**Reference research design**

Sweep threshold on validation, plot risk-coverage and calibration curves; compare raw and recalibrated probabilities on heldout. Report class/task strata and intervals, accept-all/abstain-all baselines, hard safety rules. Calibrate the specific correctness event, not generic model confidence.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
