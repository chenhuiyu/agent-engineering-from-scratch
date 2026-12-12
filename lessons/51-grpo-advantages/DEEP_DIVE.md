# Group-relative advantages and sampling bias

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

For G completions of one prompt, center rewards by their group mean and divide by population standard deviation plus ε. The resulting advantages sum approximately to zero, but normalization changes relative weighting across prompts. All-equal groups produce zero learning signal. The original GRPO objective also includes likelihood ratios, clipping and reference KL; normalized rewards alone are not GRPO training. A baseline depending on the sampled action can introduce bias; RLOO removes that self-dependence under independence assumptions.

## 2. Worked counterexample

Rewards [0,0,0,1] give mean .25, population std≈.433 and advantages≈[-.577,-.577,-.577,1.732]. Doubling all rewards barely changes standardized values; a reward-only improvement can disappear after normalization.

## 3. Layered experiment and research

Compare group sizes 2/4/8/16 on fixed Bernoulli reward probabilities; measure fraction of zero-variance groups, mean gradient estimate and variance across seeds. Compare raw, group-normalized and leave-one-out baselines at equal rollouts. Add masked token-level surrogate and test unequal response lengths, reporting prompt versus token weighting.

Complete the original [exercise](exercise.py) with `python scripts/check.py 51-grpo-advantages --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Rewards [0,0,0,1]. Compute mean, population standard deviation and relative advantages (ignore tiny epsilon).

<details><summary>Reference answer</summary>

μ=.25, σ=sqrt(.1875)=.433; advantages [−.577,−.577,−.577,1.732]. Sum is zero. All-correct and all-wrong groups both have zero relative advantage. For independent success p, zero-signal probability p^G+(1−p)^G.

</details>

**Reference research design**

Sweep G and p with fixed total rollouts, report informative groups, gradient variance and cost separately. Population variance divides G, sample variance G−1; changing choice changes scale. Add correlated completions and show independence formula failure. Compare RLOO and group normalization with frozen policy; do not label scalar normalization full GRPO.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
