# Leave-one-out baseline algebra and dependence

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

For G independent completions, b_i=(Σ_j r_j−r_i)/(G−1), A_i=r_i−b_i=G/(G−1)(r_i−mean(r)). Thus advantages sum to zero, with larger scaling than inclusive centering. Conditional on prompt, other independent completions' rewards are action-independent baselines; shared sampling randomness or coupled rewards violate this assumption. G≥2 required.

## 2. Worked counterexample

Rewards [1,0,0], mean1/3: inclusive [2/3,-1/3,-1/3], RLOO [1,-.5,-.5]. For G=2 advantages are opposite reward differences.

## 3. Layered experiment and research

Verify algebra and permutation invariance; estimate score-function gradient on Bernoulli bandit using no baseline, inclusive and RLOO at matched samples. Compare bias/variance against exact gradient over many seeds; then introduce correlated completions and discuss changed assumptions.

Complete the original [exercise](exercise.py) with `python scripts/check.py 72-rloo --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Rewards [0,0,1]. Compute RLOO advantages and ordinary centered rewards.

<details><summary>Reference answer</summary>

RLOO: [−.5,−.5,1]; centered [−1/3,−1/3,2/3]. Ratio G/(G−1)=1.5. G=1 has no other samples; reject or use a separate declared baseline.

</details>

**Reference research design**

Freeze a Bernoulli policy and enumerate exact expected gradient. Compare REINFORCE, group mean and LOO at equal rollouts over many seeds; report bias and variance, including correlated-group failure. Then separately train policies and compare returns; do not conflate normalization with full algorithms.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
