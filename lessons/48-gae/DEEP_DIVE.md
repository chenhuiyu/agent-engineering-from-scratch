# TD residual expansion and bias–variance trade-off

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

δ_t=r_t+γV_{t+1}−V_t (mask at terminal). GAE A_t=δ_t+γλ A_{t+1}; expanding gives discounted residuals. λ=0 is one-step TD; λ=1 telescopes to bootstrapped return−V_t. A poor value estimator biases shorter traces; longer traces can increase variance. Truncation uses separate bootstrap and trace masks in production collectors.

## 2. Worked counterexample

Rewards [1,2], V=[.5,1,9], done=[F,T], γ=.9: δ=[1.4,1]; λ=.5 gives [1.85,1], λ=1 gives [2.3,1].

## 3. Layered experiment and research

Compare recursive and explicit sum on randomized trajectories; verify λ endpoints. With seeded noisy value estimates and known true return, sweep λ and report bias, variance and MSE; include truncation and masked padding.

Complete the original [exercise](exercise.py) with `python scripts/check.py 48-gae --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** δ=[1,2,3], γ=.9, λ=.5, terminal after last. Compute A0.

<details><summary>Reference answer</summary>

γλ=.45. A2=3,A1=2+.45*3=3.35,A0=1+.45*3.35=2.5075. λ=0 gives δ; with proper terminal value λ=1 telescopes to discounted return minus V. Truncation needs separate bootstrap convention.

</details>

**Reference research design**

Compare reverse scan to explicit weighted sum; test terminals, truncation, γ/λ extremes. Simulate known-value and biased-value environments, estimate advantage bias/variance across seeds. Freeze reward/value assumptions and distinguish numerical validation from training returns.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
