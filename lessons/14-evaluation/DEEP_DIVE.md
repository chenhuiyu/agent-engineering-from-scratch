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
