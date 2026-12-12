# Optimism under uncertainty and exploration regret

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

For bounded stationary bandit rewards, UCB1 index mean_i+sqrt(2 ln t/n_i) trades exploitation with confidence bonus; unvisited arms require initialization. Under iid bounded assumptions logarithmic regret results rely on fixed gaps, not nonstationary agent tasks. UCB uses accumulated count; recent-window variants trade adaptation vs variance.

## 2. Worked counterexample

t=100, armA mean .6,n=90 bonus≈.320,index .920; armB mean .5,n=10 bonus≈.960,index1.460, choose B despite lower mean. Index need not be a probability.

## 3. Layered experiment and research

Compare random, epsilon-greedy and UCB on seeded Bernoulli arms; report cumulative pseudo-regret vs oracle mean, arm counts and seed intervals. Swap best arm mid-run and compare sliding-window variant; do not extrapolate stationary theorem to drift.

Complete the original [exercise](exercise.py) with `python scripts/check.py 74-ucb --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Total100, A mean.8,n90; B mean.6,n10. Bonus sqrt(2ln100/n). Which index larger?

<details><summary>Reference answer</summary>

A≈.8+.320=1.120; B≈.6+.960=1.560, select B despite lower mean. Bonus rewards uncertainty. Recompute after observation; nonstationarity may need windows or decay.

</details>

**Reference research design**

Simulate Bernoulli arms with known rates, compare random, ε-greedy and UCB at equal pulls over seeds. Report cumulative regret, reward and arm counts; test initial unvisited arms and shifting probabilities. Do not apply stationary regret guarantees to drifting workload without qualification.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
