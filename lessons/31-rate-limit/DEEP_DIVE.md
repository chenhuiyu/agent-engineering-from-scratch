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

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Capacity5, refill2/s, initially full. Consume five at t0, then request one at .2s and .5s. Which passes?

<details><summary>Reference answer</summary>

At .2 only .4 tokens, reject; at .5 cumulative refill is1, accept assuming rejected attempt does not consume. Bucket never exceeds capacity. Use wait/reject policy and avoid negative time deltas.

</details>

**Reference research design**

Virtual clock replay bursts, long idle periods, weighted jobs and simultaneous arrivals. Verify admitted work ≤ initial capacity+rT, no negative balances, idle cap. Compare fixed-window and bucket boundary bursts; combine with concurrency and queue caps; report rejections and goodput separately.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
