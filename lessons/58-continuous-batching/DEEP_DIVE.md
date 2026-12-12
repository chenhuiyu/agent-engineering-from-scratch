# Scheduling heterogeneous autoregressive requests

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Static batches can idle when short sequences finish; continuous batching reuses available slots between decode iterations. Prefill work and decode work have different resource profiles; real schedulers cap token budgets, KV pages and latency, not just active count. Throughput, TTFT, inter-token latency and end-to-end completion may trade off. A fluid or tick model is not GPU measurement.

## 2. Worked counterexample

Slots2, lengths [1,8,1,1]. Static first batch occupies 8 ticks, next one tick; continuous can fill short slot at ticks 1 and 2. Long sequence still completes at 8. Short-request gains do not imply identical latency for long requests under real contention.

## 3. Layered experiment and research

Replay same arrival/input/output traces through static and continuous scheduler; measure mean/p95 completion, slot utilization and deadline misses. Add prefill chunks, page budget and fairness, then inspect long/short slices. Compare actual engine only with identical model, hardware and traffic.

Complete the original [exercise](exercise.py) with `python scripts/check.py 58-continuous-batching --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Batch slots2; A needs1 decode step, B needs4, C arrives after first step needing1. When can C run under static vs continuous batching (ignore prefill)?

<details><summary>Reference answer</summary>

Static batch waits for B to finish at step4; C can start step5. Continuous retires A after step1 and admits C for step2 if capacity permits. These ticks are simulation, not milliseconds or GPU throughput.

</details>

**Reference research design**

Replay identical arrival/length traces with fixed slot and KV budgets; compare static, continuous and prefill-aware scheduling. Report TTFT/ITL ticks, throughput, occupancy and starvation; record dropped requests. Optional real server pins engine/model/hardware and uses synchronized wall-clock measurements.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
