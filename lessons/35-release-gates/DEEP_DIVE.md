# Canary design and decision thresholds

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Predefine quality, safety, latency and cost guardrails, assignment unit and observation window. Stable randomization by user prevents crossover when memory persists. Repeated peeking inflates false positives unless sequential methods are planned. A canary is an operational risk control, not automatically a powered experiment; rollback must be independently available.

## 2. Worked counterexample

At 1% rollout, a rare failure rate .001 produces few events in small traffic. Zero observed failures is not zero risk; with n independent zero-event trials, rough 95% upper bound is 3/n.

## 3. Layered experiment and research

Simulate user-level assignment, delayed outcomes and safety stop. Compare fixed-horizon vs repeated threshold checks; report exposure, false rollback and detection time. Define stop/continue/expand criteria and versioned rollback including state compatibility.

Complete the original [exercise](exercise.py) with `python scripts/check.py 35-release-gates --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
