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
