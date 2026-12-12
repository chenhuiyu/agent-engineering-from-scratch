# SLO burn rates and window design

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

For request-based SLO S, allowed failures=(1−S)N; burn=observed error fraction/(1−S). Burn>1 consumes budget faster than sustainable under constant traffic, but window count and future traffic affect actual exhaustion. Multi-window alerts combine short fast-detection and longer confirmation windows. Separate availability, correctness and latency SLIs, and define denominator for rejected/canceled requests.

## 2. Worked counterexample

S=.999 gives allowed .001; observed .01 is 10× burn. For 10,000 requests allowed10, actual100 leaves −90. A low-traffic window with 1 failure in10 shows 100× but noisy evidence.

## 3. Layered experiment and research

Replay synthetic traffic with short spikes, slow degradation and zero-traffic intervals. Compare one-window and multi-window alerts; record detection delay, false alerts and budget consumption. Define release freeze, fallback and rollback decisions per SLI.

Complete the original [exercise](exercise.py) with `python scripts/check.py 87-error-budget --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
