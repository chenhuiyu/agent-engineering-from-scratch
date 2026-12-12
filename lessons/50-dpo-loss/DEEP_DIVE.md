# Preference logits and reference anchoring

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

DPO margin m=(logπ(chosen)−logπ(rejected))−(logπ_ref(chosen)−logπ_ref(rejected)); loss=−logσ(βm)=softplus(−βm). Derivative w.r.t. m is −βσ(−βm), emphasizing low-margin pairs. It relies on a preference-model formulation and fixed reference; it does not require sampling online rewards but does not guarantee factual correctness.

## 2. Worked counterexample

Equal policy/reference margins m=0 give log2 loss and derivative −β/2. Large positive m saturates; stable softplus avoids overflow for large negative margins.

## 3. Layered experiment and research

Verify analytic gradient by finite differences and extremes. Fit a tiny two-action policy on synthetic preferences; sweep β and noisy labels, evaluate held-out preference accuracy, KL to reference and length bias. Compare sequence-sum vs length-normalized margin as different objectives.

Complete the original [exercise](exercise.py) with `python scripts/check.py 50-dpo-loss --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Policy chosen/rejected logp −2,−3; reference −2.5,−3.5. β=.1. What is margin and loss?

<details><summary>Reference answer</summary>

Policy gap1, reference gap1, relative margin0. Loss −log sigmoid(0)=log2≈.6931. Raising both policy logp equally does not change this pairwise margin. Stable softplus avoids overflow for large negative logits.

</details>

**Reference research design**

Verify analytic gradient of softplus(−βΔ) with finite differences, test β and extreme logits. Build length-balanced preference pairs; compare reference-free gap vs DPO margin on frozen examples and monitor held-out preference accuracy, length and KL. Do not infer alignment or training quality from one scalar loss.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
