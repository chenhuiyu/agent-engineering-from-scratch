# Selective escalation and Pareto optimization

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

For cheap model cost c and escalation probability e to expensive model cost C, sequential cascade expected cost c+eC, not weighted replacement cost. Conditional errors among accepted cheap answers and escalated answers determine overall quality. A threshold sweep creates quality/cost/latency frontier; a candidate is dominated if another is no worse on all objectives and better on at least one.

## 2. Worked counterexample

c=1,C=8,e=.25 gives cost 3, not 2.75. If confidence systematically overstates hard tasks, lowering escalation may save cost while hurting quality sharply.

## 3. Layered experiment and research

Freeze candidate predictions on held-out tasks; fit confidence threshold on validation; plot quality, expected cost and p95 latency, including abstention and sequential overhead. Compare always-cheap, always-strong and cascade under same task distribution.

Complete the original [exercise](exercise.py) with `python scripts/check.py 36-model-routing --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Cheap model costs1, expensive costs5, 30% escalate after cheap attempt. Expected cascade cost? Compare direct expensive.

<details><summary>Reference answer</summary>

1+.3*5=2.5 vs5, assuming every task starts cheap and escalation cost additive. This says nothing about quality; false non-escalation may reduce success. Latency distribution also includes both stages for escalated tasks.

</details>

**Reference research design**

Freeze tasks, measure cheap/expensive outputs and calibrated risk features. Sweep threshold on validation, compare cost-quality Pareto and p95, preserve safety class overrides. Report incorrect accepted cheap answers, escalation rate and actual task outcomes on heldout. Avoid using test labels to route.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
