# Constrained context optimization

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Maximize selected utility under token budget including reserved output. Exact 0/1 knapsack costs O(nB); value/token greedy is not generally optimal. Mandatory instructions and tool schemas outrank optional evidence. Dependency closure charges prerequisite tokens; use the actual serialization and tokenizer rather than raw characters.

## 2. Worked counterexample

Budget 10; items A=(6,12), B=(5,9), C=(5,9). Greedy picks A=12; B+C=18. Adding a 2-token prerequisite to B changes feasibility.

## 3. Layered experiment and research

Implement exact small-budget DP and greedy with mandatory items, generation reserve and dependencies. Report utility gap, evidence coverage and truncation. Fail explicitly when required instructions do not fit; compare answer correctness separately.

Complete the original [exercise](exercise.py) with `python scripts/check.py 08-context-engineering --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Budget 10; A costs6,value12; B/C each cost5,value9. Which packing is best?

<details><summary>Reference answer</summary>

Ratio greedy chooses A (2 vs 1.8), leaves four units; exact chooses B+C for18. A one-dimensional DP must iterate capacities backward to avoid reusing items. Artificial utility is not measured answer accuracy.

</details>

**Reference research design**

Subtract mandatory and output reserve; reject overflow. Compare priority greedy, ratio greedy and DP on fixed candidates. For complementary facts use a coverage or prerequisite-closure objective, check authorization for every selected dependency. Measure evidence coverage, answer correctness and token count separately.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
