# Paired binary effects and exact inference

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

For paired systems, contingency cells are both success a, old-only b, new-only c, both failure d. Marginal delta=(c−b)/N. Under equal marginal success and independent pairs, c conditional on b+c follows Binomial(b+c,.5); exact two-sided p=2·min tail capped1. This conditions on discordance and tests equality, not practical importance. Clustered tasks invalidate naive independent-pair inference.

## 2. Worked counterexample

N=100,b=2,c=8, delta=.06, exact p=2(1+10+45)/1024≈.1094. Another dataset with same delta but more discordance has different uncertainty. Zero discordance p=1, not proof of equivalence.

## 3. Layered experiment and research

Enumerate binomial probabilities for small tables and compare implementation. Simulate correlated paired outcomes vs independent samples; report delta, b/c, paired bootstrap interval and exact p. Add user clusters and explain why a cluster-aware test is required; predefine minimum meaningful effect.

Complete the original [exercise](exercise.py) with `python scripts/check.py 86-mcnemar --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
