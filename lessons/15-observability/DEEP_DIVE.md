# Trace topology and latency measurement

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Trace IDs connect spans and parent IDs describe nesting. End-to-end latency follows the critical path, not the sum of concurrent durations. Merge histogram buckets, not host p95 averages; use monotonic time for elapsed durations. Redact sensitive data before export and use unsampled counters for important SLOs.

## 2. Worked counterexample

100ms and 300ms overlapping spans under 350ms root do not imply 400ms latency. Equal-weight p95 of hosts with 1000 vs 1 request is invalid.

## 3. Layered experiment and research

Build span validator for missing parents, out-of-order arrival and redaction. Reconstruct critical path, compare exact quantiles and bucket approximations, inject a slow tool and verify its contribution. Do not log full prompts or secrets.

Complete the original [exercise](exercise.py) with `python scripts/check.py 15-observability --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
