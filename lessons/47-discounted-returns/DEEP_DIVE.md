# Return recursion and termination semantics

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Expand G_t=r_t+γ(1−d_t)G_{t+1} to a discounted sum until terminal; reverse scan is O(T) instead of O(T²) suffix summation. A true terminal has no continuation; time-limit truncation may bootstrap from V(s_next). In batched rollouts distinguish termination mask from episode-boundary mask so the next episode never contaminates returns.

## 2. Worked counterexample

Rewards [1,2,3], γ=.5, terminal [F,T,F], bootstrap=4 gives [2,2,5]. If the last step is truly terminal, final return=3, not 5.

## 3. Layered experiment and research

Implement naive suffix and reverse scan, compare random trajectories and timing. Simulate known-value chain at different γ and truncation lengths; measure bias from zero vs exact bootstrap. Test empty and concatenated episodes.

Complete the original [exercise](exercise.py) with `python scripts/check.py 47-discounted-returns --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
