# Score-function gradient and baseline variance

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

For Bernoulli action a with p=σ(θ), derivative of logπ(a) is a−p. Gradient estimator (r−b)(a−p) is unbiased when b is independent of the sampled action, since E[a−p]=0. With deterministic reward r=a, exact gradient dE[r]/dθ=p(1−p). A constant baseline changes variance but not expectation; a reward-dependent baseline requires care.

## 2. Worked counterexample

p=.5,b=0: gradient is .5 or 0, mean .25,var .0625. b=.5: both actions produce .25, variance zero for this special case. This does not establish a universal optimal baseline.

## 3. Layered experiment and research

Derive exact expectation for arbitrary p and b; sample 100 seeds at frozen θ and compare mean/variance to analytic values. Then train with fixed seeds and equal samples, plot reward and policy entropy. Inject noisy rewards and explain why final learned variance differs from fixed-policy gradient variance.

Complete the original [exercise](exercise.py) with `python scripts/check.py 52-reinforce-bandit --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Bernoulli action a∈{0,1}, p=.25, reward=a, logit θ. What is exact expected reward gradient?

<details><summary>Reference answer</summary>

E[r(a−p)]=p(1−p)=.1875. a=1 contributes .25×.75, a=0 reward zero. For constant baseline b, E[b(a−p)]=0. Enumerating two actions gives a reference for sampled estimators.

</details>

**Reference research design**

Freeze θ and reward table. Compare no baseline, constant and deliberately action-dependent baseline across seeds; estimate mean, bias, variance vs exact gradient. Then separately train with fixed learning rate and report return curves; training changes the policy and cannot be equated with frozen-policy variance.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
