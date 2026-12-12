# TTFT, inter-token latency and throughput

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../58-continuous-batching/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

Time to first token (TTFT) measures first token timestamp minus request start. Inter-token latency measures successive gaps, not total response time divided by count. End-to-end generation throughput can be reported as tokens over last-token elapsed time, with explicit denominator. For one token inter-token average is undefined; wall-clock instrumentation must use a monotonic clock.

![TTFT, inter-token latency and throughput](../../docs/diagrams/mermaid/98-stream-latency-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Request start"] -->
    B["Token timestamps"] -->
    C["First and gap delays"] -->
    D["Throughput metrics"]
```
</details>

## 2. Worked example

start=0, token times [.5,.7,1.] → TTFT .5, gaps [.2,.3], mean .25, throughput 3/s.

## 3. Hands-on lab

latency(start,times) returns ttft, mean gap, end-to-end tokens/s; empty or zero elapsed returns appropriate None values.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 98-stream-latency --exercise
python scripts/check.py 98-stream-latency
```

## 4. Ablation and research assignment

Instrument prefill and decode separately on a real optional engine; report p50/p95 TTFT, inter-token gaps and SLO goodput by input length.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://docs.vllm.ai/en/latest/
