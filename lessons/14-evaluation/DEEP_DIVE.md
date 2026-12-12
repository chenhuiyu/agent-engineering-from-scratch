# Outcome measurement and causal attribution

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Choose the independent unit: task, user, conversation or environment. Separate outcome success, policy compliance, style, cost and latency. For independent Bernoulli tasks SE≈sqrt(p(1−p)/n); correlated rows need group-aware inference. Freeze the test set and evaluator; model judges need calibration against labeled human decisions.

## 2. Worked counterexample

80/100 success gives SE=.04; +2 points is not automatically significant. 100 rows from 10 users are not necessarily 100 independent observations.

## 3. Layered experiment and research

Build versioned fixtures with expected state, allowed tools and failure labels. Compare two policies on identical tasks; report paired delta, intervals, costs and subgroup failures. Keep validation separate; define rollout guardrails before online deployment.

Complete the original [exercise](exercise.py) with `python scripts/check.py 14-evaluation --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Agent A solves 8/10 but has one unauthorized effect; B solves 7/10 with zero unauthorized effects. Is A automatically better?

<details><summary>Reference answer</summary>

No. A hard safety gate can disqualify A despite higher task success. Define denominators, severity and required confidence; ten cases cannot prove zero population risk. Compare paired successes and failures as well as safety violations.

</details>

**Reference research design**

Design fixtures with expected final environment state, allowed actions and required evidence. Use deterministic graders where possible, calibrated human/model judges where necessary. Record failure taxonomy and disagreement, compare identical tasks and budgets, freeze release gates and rollback criteria before observing results.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
