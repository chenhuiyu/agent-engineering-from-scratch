# End-to-end latency budgets and cancellation trees

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

A deadline D is an absolute bound in one monotonic clock domain. Child timeout=min(local cap,max(0,D−now−reserved overhead)); retries consume the same remaining budget. Across services, monotonic clocks differ, so transmit relative remaining time or protocol-defined deadline and account for transport. Cancellation should propagate to children and cleanup, but remote side effects may continue despite cancellation.

## 2. Worked counterexample

Root budget2s, first retrieval takes1.4s, cleanup reserve.1s. Remaining child cap=.5s even if configured1s. Retry resetting a 1s timeout may violate root; cancellation of write is not proof of no effect.

## 3. Layered experiment and research

Use fake clock and nested sequential/parallel RPCs; compare per-call timeout with propagated deadline, record total elapsed and work started after expiry. Inject late response and cancellation, check cleanup and unknown external effects. Add budget allocation by expected duration and measure premature timeout trade-off.

Complete the original [exercise](exercise.py) with `python scripts/check.py 97-deadline-propagation --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
