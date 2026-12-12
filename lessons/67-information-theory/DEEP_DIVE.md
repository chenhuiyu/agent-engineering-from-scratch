# Entropy, cross-entropy and KL direction

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

H(p)=−Σp log p, cross entropy H(p,q)=−Σp log q, KL(p||q)=H(p,q)−H(p)≥0 by Gibbs inequality. KL is asymmetric and infinite if q=0 where p>0; zero p contributes zero. Token-average KL over a fixed state distribution differs from full trajectory KL, which uses the chain rule with expectations under p. Natural logs give nats; log2 gives bits.

## 2. Worked counterexample

p=[.5,.5],q=[.9,.1]: H=.6931, CE≈1.2040, KL≈.5108 nats. Reverse KL≈.3681, different. Perplexity exp(CE)≈3.333 despite two classes, because q mismatches p.

## 3. Layered experiment and research

Implement stable entropy/KL with explicit zero support policy; compare analytic two-class and empirical sampled estimates. Sweep peaked distributions in both directions, check asymmetry and units. Derive chain-rule KL on two-step conditional tree and compare direct enumeration.

Complete the original [exercise](exercise.py) with `python scripts/check.py 67-information-theory --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
