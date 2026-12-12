# Cross-entropy reduction, masking and gradients

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

For logits z and target y, token NLL=logsumexp(z)−z_y; derivative w.r.t z_j=softmax(z)_j−1[j=y]. Mask excludes positions from both numerator and denominator. Causal training shifts labels by one; response-only masking can exclude prompt loss while attention still conditions on prompt. Token-average and sequence-average objectives weight long responses differently.

## 2. Worked counterexample

Two active token losses [1,3] and one padded loss 99: mean=2, not 103/3. Responses length1 loss1 and length3 losses all3: token mean2.5, sequence mean2.

## 3. Layered experiment and research

Hand-derive gradients and finite-difference check extreme logits. Compare token/sequence means on unequal responses, verify padded positions contribute zero gradient; test all-masked policy. Add causal shift and response masks to toy batch, report effective supervised token count.

Complete the original [exercise](exercise.py) with `python scripts/check.py 66-masked-nll --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Three target probabilities [.5,.25,.1], mask [1,1,0]. Average NLL? What if all mask0?

<details><summary>Reference answer</summary>

(−ln.5−ln.25)/2≈1.03972. Third is excluded. All masked needs explicit defined skip/error, not divide by zero; for distributed training sum losses and valid counts globally before mean.

</details>

**Reference research design**

Compare stable logsumexp NLL with naive probability logs for extreme logits; test mask, label shift and invalid index. Construct unequal sequence lengths and show token vs sequence averaging; reproduce summed losses/counts across simulated shards. Use held-out loss to evaluate, not one batch.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
