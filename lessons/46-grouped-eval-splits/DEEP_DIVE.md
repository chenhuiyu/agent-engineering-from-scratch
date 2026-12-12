# Leakage graphs and evaluation split contracts

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Near-duplicates, shared users and source documents create dependence across rows. Group by connected components if multiple relations overlap; no component crosses train/dev/test. Hash assignment is order-independent but balances only in expectation, especially with unequal groups. Temporal splits test future drift and may conflict with group constraints; document the intended deployment question.

## 2. Worked counterexample

A1 and A2 same ticket, A2 and B1 same source; grouping only ticket IDs leaks A2/B1. Connected component joins all three. Large group may skew test fraction.

## 3. Layered experiment and research

Generate paraphrases with overlapping provenance; compare row split, group split and component split on a memorizing baseline. Record group/row counts, cross-split overlap, class balance and held-out accuracy. Freeze hash manifest before tuning.

Complete the original [exercise](exercise.py) with `python scripts/check.py 46-grouped-eval-splits --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Three paraphrases share one source, two are training and one test. Why inflated score?

<details><summary>Reference answer</summary>

Model may memorize source-specific answer rather than generalize. Assign all three to one group; if overlap relations chain A~B~C, connected components keep all together. Monitor group size imbalance and task distribution after split.

</details>

**Reference research design**

Construct duplicate/paraphrase groups, compare row-random, group and temporal splits with a memorizing baseline. Assert no group crosses boundaries; freeze IDs and version. Report group counts, class balance, time range and task performance. If giant components make split impossible, revise corpus or state limitation.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
