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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

TTFT measures request start to first emitted token. Inter-token latency (ITL) uses gaps between adjacent tokens; averaging per token versus per request weights workloads differently. Throughput measures tokens/time; goodput counts successful requests meeting explicit SLOs/time. Queue, prefill, decode and transport contribute differently.

### Predict before revealing the answer

**Question:** Start0, emitted token times [.5,.7,1.0] seconds. TTFT and mean ITL?

<details><summary>Worked answer</summary>

TTFT=.5s; gaps .2,.3, mean .25s. End-to-end 3 tokens in1s is 3 tokens/s but not reciprocal mean ITL because TTFT is included. A request with one token has no ITL observations.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def latency(start,times):
    import math
    times=list(times)
    if not all(math.isfinite(x) for x in [start,*times]) or times and (times[0]<start or any(b<a for a,b in zip(times,times[1:]))):raise ValueError("invalid timestamps")
    if not times:return None,None,None
    elapsed=times[-1]-start
    return times[0]-start,(times[-1]-times[0])/(len(times)-1) if len(times)>1 else None,len(times)/elapsed if elapsed>0 else None
```

</details>

```bash
python scripts/check.py 98-stream-latency
python scripts/check.py 98-stream-latency --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Generate timestamped traces with length mixture, bursts and timeouts; report p50/p95 TTFT, token/request ITL, throughput, goodput and excluded/empty responses. Compare scheduling at identical traces; real engine pins versions/hardware/concurrency and uses synchronized measurement.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
