# Probability, numerical stability and decoding controls

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Softmax exp(z_i/T)/sum exp(z_j/T); subtract maximum before exponentiation. Top-k keeps fixed count, top-p the shortest descending prefix crossing cumulative threshold; renormalize afterward. T=0 is a separate greedy convention. Temperature raises fixed-logit entropy but not necessarily useful sequence diversity.

## 2. Worked counterexample

[1000,1000,999] shifts to [0,0,-1]. [.5,.3,.2] with top-p=.75 retains first two then [.625,.375].

## 3. Layered experiment and research

Implement stable probabilities and seeded sampler; sweep temperature and top-p, report entropy, empirical frequency error and tie/mask behavior. Compare equal-budget task success separately from diversity.

Complete the original [exercise](exercise.py) with `python scripts/check.py 18-sampling --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Probabilities [.6,.3,.1], top-p=.8. Which tokens remain and how are weights normalized?

<details><summary>Reference answer</summary>

Keep first two since .6<.8 and .9≥.8. Divide by .9 to get [2/3,1/3]. Threshold ties require a deterministic order; invalid temperature or all masked mass needs explicit handling.

</details>

**Reference research design**

Sweep temperature, k and p on frozen logits, compare analytic distribution, empirical frequencies and entropy. Use stable softmax and a fixed seed, test huge logits, invalid ranges, ties and empty candidate set. To measure task quality run a separate held-out generation evaluation.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
