# Clipped surrogate by advantage sign

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

The importance ratio r=π_new(a)/π_old(a) corrects old-policy samples locally. PPO maximizes min(rA,clip(r,1−ε,1+ε)A). For A>0, r above upper bound produces a plateau; for A<0, r below lower bound plateaus because multiplication reverses inequalities. Clipping is not a hard KL trust region; entropy/value terms and diagnostics are separate.

## 2. Worked counterexample

ε=.2,r=1.5,A=2 yields min(3,2.4)=2.4; A=-2 yields min(-3,-2.4)=-3. r=.5,A=-2 yields -1.6, not -1.

## 3. Layered experiment and research

Plot clipped/unclipped objectives and finite-difference derivatives for both signs and boundaries. Train toy Bernoulli policy with old log-probs fixed for multiple updates; compare clip fraction, KL, reward and step size. State why this is not full PPO training.

Complete the original [exercise](exercise.py) with `python scripts/check.py 49-ppo-objective --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
