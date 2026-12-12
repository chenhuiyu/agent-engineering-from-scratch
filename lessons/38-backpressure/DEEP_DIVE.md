# Queue stability and overload semantics

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

For arrival λ and W workers each service rate μ, utilization ρ=λ/(Wμ); sustained λ≥Wμ means unbounded queue cannot be stable under simple assumptions. Bounded queue shifts overload to waiting or rejection. Little's law uses admitted throughput and mean residence time in steady state. Cancellation, deadline and fairness must reach pending work too.

## 2. Worked counterexample

4 workers at 5 jobs/s have capacity 20; arrivals 25/s add roughly 5 waiting jobs/s if no rejection. Capacity 10 fills after ~2s from empty under fluid approximation.

## 3. Layered experiment and research

Compare unbounded, bounded blocking and bounded rejection using virtual arrivals/service times. Report admitted throughput, queue depth, wait p95, expired work and memory. Inject worker failure and producer cancellation; ensure no deadlock.

Complete the original [exercise](exercise.py) with `python scripts/check.py 38-backpressure --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
