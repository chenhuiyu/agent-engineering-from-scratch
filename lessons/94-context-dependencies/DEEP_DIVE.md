# Closure-aware packing and shared prerequisites

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

A snippet's utility may depend on required definitions/evidence. Feasible selected set S is closed under prerequisite edges; its token cost is sum of unique selected items. When two candidates share a prerequisite, the second marginal cost falls, so independent utility/token sorting is misleading. Exact search is exponential in general; greedy closure heuristic should report oracle gap on small instances. Mandatory authorization applies to every node in closure.

## 2. Worked counterexample

A cost4,value8 and B cost4,value8 both need C cost3,value0. Individually closure cost7; together cost11 not14. Budget8 admits one, budget11 both; unauthorized C invalidates both even if A/B visible.

## 3. Layered experiment and research

Implement closure computation with cycles and unknown prerequisite rejection; compare greedy and exhaustive feasible subsets for small graphs. Add mandatory items and shared prerequisites, measure token cost, utility gap and missing-definition errors. Test unauthorized dependency as hard rejection, not truncation.

Complete the original [exercise](exercise.py) with `python scripts/check.py 94-context-dependencies --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
