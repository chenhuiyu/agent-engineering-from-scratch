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
