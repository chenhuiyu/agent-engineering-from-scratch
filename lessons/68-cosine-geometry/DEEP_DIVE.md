# Normalization, distance equivalence and numerical pitfalls

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

cos(x,y)=dot/(norms). For unit vectors squared Euclidean distance=2−2cos, so ranking equivalence holds only under normalization. Positive scaling preserves cosine, negative flips direction. Zero-norm vectors have undefined cosine; handle them explicitly. Compute norms with scale-aware methods for very large or small magnitudes. Quantization can perturb close-score rankings.

## 2. Worked counterexample

q=(1,0),a=(1,1),b=(2,2): cosine both .707, dot1 vs2. Unit vectors (1,0),(0,1) squared distance2, cosine0. q=(0,0) has no direction.

## 3. Layered experiment and research

Property-test scaling and cosine/distance ranking equivalence on random nonzero vectors, include extreme magnitudes and zeros. Compare normalized vs raw-dot retrieval on length-correlated embeddings; simulate low-bit rounding and near-tie changes, report recall and score error.

Complete the original [exercise](exercise.py) with `python scripts/check.py 68-cosine-geometry --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** a=(3,4), b=(6,8), q=(1,0). Compute cosines and dot ranking.

<details><summary>Reference answer</summary>

Both cosines=.6; dots3 and6 favor b. Normalized a and b coincide, distance0. Magnitude might encode useful signal for some models; do not normalize blindly if training expects dot product.

</details>

**Reference research design**

Test unit normalization, scale invariance, opposite/perpendicular vectors, zero and extreme values with stable norms. Compare rankings of dot and cosine on a frozen labeled corpus, report retrieval and numerical errors. Avoid interpreting similarity as probability without calibration.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
