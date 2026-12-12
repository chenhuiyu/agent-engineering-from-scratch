# Budgeted maximum coverage and complementary facts

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Let U be required atomic facts; each document covers a subset at cost c. Objective maximize covered required facts under total cost≤B. Greedy uncovered-gain/cost is a heuristic for variable costs and may miss optimum. Coverage must be grounded in actual spans, not document titles. If facts are mandatory, an incomplete cover requires abstention or further retrieval, even when partial utility is high.

## 2. Worked counterexample

Budget4: A cost3 covers {1,2,3,4}, B cost2 covers {1,2,5}, C cost2 covers {3,4,6}. Greedy ratio picks B then C here covers6; counterexample budget4: X cost3 covers5 facts, Y/Z cost2 cover3 disjoint each, greedy picks X ratio1.67 and cannot add, optimum Y+Z=6.

## 3. Layered experiment and research

Enumerate subsets for small candidate sets; compare greedy gain/cost, largest coverage and exact oracle, record coverage and cost gap. Add multi-hop facts and dependency constraints, verify claim-level spans and abstain on required omissions; report token rather than only document count.

Complete the original [exercise](exercise.py) with `python scripts/check.py 84-evidence-cover --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Budget4. X costs3 covers5 facts, Y/Z each cost2 cover3 disjoint facts. Greedy ratio picks which? Optimal?

<details><summary>Reference answer</summary>

X ratio5/3>1.5, leaves1 so covers5. Y+Z covers6 within4, better. Coverage must be validated by source spans; document title alone is not evidence. Required facts can be hard constraints.

</details>

**Reference research design**

Enumerate subsets on small labeled fact sets, compare largest gain, gain/cost and exact oracle. Add overlapping and multi-hop evidence, mandatory dependencies and unauthorized docs; report coverage/cost gap, unsupported claims and abstention. Use actual serialized token cost if available.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
