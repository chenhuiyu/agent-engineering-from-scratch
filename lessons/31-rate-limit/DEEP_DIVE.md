# Token-bucket dynamics and admission

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

A bucket of capacity B replenishes at rate r; update tokens=min(B,tokens+rΔt), then admit cost c only if tokens≥c. Over any interval Δt the admitted cost is bounded by B+rΔt assuming valid monotonic time. Rate is not concurrency; token cost may represent estimated model tokens rather than requests. Distributed buckets need atomic updates and clock strategy.

## 2. Worked counterexample

B=5,r=2/s; five unit calls at t=0 consume all, at t=.25 only .5 token, at t=.5 one token. A large request costing 6 cannot ever fit without policy change.

## 3. Layered experiment and research

Use virtual clock to compare fixed window, sliding window and bucket on bursts and steady arrivals. Verify bound under monotonic timestamps, oversized costs and concurrent attempts; measure fairness across tenants and waiting/rejection rate.

Complete the original [exercise](exercise.py) with `python scripts/check.py 31-rate-limit --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
