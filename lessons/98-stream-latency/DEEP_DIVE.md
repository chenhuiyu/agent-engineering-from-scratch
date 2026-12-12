# Latency distributions, throughput and SLO goodput

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

TTFT is first emitted token timestamp minus request start; inter-token latency is the sequence of adjacent gaps, not completion/token count. Aggregate per-token and per-request statistics have different weights. Throughput counts generated tokens per wall-clock interval; request goodput counts successful requests meeting explicit SLOs per interval. Prefill, queueing, decode and transport should be separately instrumented where available.

## 2. Worked counterexample

Start0, tokens .5,.7,1.0: TTFT .5, gaps .2/.3, mean .25, end-to-end 3 token/s. Request A with 2 tokens and B with 100 means token-weighted ITL dominated by B; request means equal weight answer another question.

## 3. Layered experiment and research

Generate timestamped traces with length mixtures and queue spikes; report p50/p95 TTFT, ITL distribution, throughput and SLO goodput, separating timeouts/empty responses. Compare batching modes on identical traces; optional real engine uses fixed hardware/model/concurrency and synchronized measurement.

Complete the original [exercise](exercise.py) with `python scripts/check.py 98-stream-latency --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
