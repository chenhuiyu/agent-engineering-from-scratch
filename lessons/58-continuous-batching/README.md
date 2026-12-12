# Continuous batching scheduling

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../55-kv-memory/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematics

Static batches wait until their longest request completes before admitting the next batch. Iteration-level scheduling admits new work after any slot becomes free. In a simplified decoder every active request produces one token per tick; all arrive at t=0 and prefill is free. Completion-time sum divided by request count gives mean latency; the makespan is not a measured hardware speedup.

![Continuous batching scheduling](../../docs/diagrams/mermaid/58-continuous-batching-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Waiting requests"] -->
    B["Admit to active slots"] -->
    C["Decode one tick"] -->
    D["Release finished slots"]
```
</details>

## 2. Worked example

For lengths [1,5,1,1], capacity 2, static finish [1,5,6,6]; continuous [1,5,2,3].

## 3. Hands-on lab

Implement schedule(lengths,capacity,continuous) returning per-request completion ticks.

Read [tests](test_lab.py), implement [exercise.py](exercise.py) independently, then review [solution.py](solution.py).

```bash
python scripts/check.py 58-continuous-batching --exercise
python scripts/check.py 58-continuous-batching
```

## 4. Ablation and advanced study

Add staggered arrivals, prefill cost and token budgets; compare time-to-first-token and inter-token latency using the same trace.

Freeze seeds, inputs and budgets; define baseline and success metrics before comparison. Record failures and all versions. Distinguish this teaching component from production and full-paper replication.

## 5. Mastery check

Pass tests, add one original counterexample, submit a hand derivation and reproducible experiment report. Explain time/space complexity, assumptions and production gaps.

## 6. Primary reading

- https://www.usenix.org/conference/osdi22/presentation/yu

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Static batches wait for the longest generation; continuous batching admits and retires requests at iteration boundaries. This improves utilization in some workloads but may affect first-token and inter-token latency. KV capacity, prefill cost, decode scheduling and fairness constrain admissions.

### Predict before revealing the answer

**Question:** Batch slots2; A needs1 decode step, B needs4, C arrives after first step needing1. When can C run under static vs continuous batching (ignore prefill)?

<details><summary>Worked answer</summary>

Static batch waits for B to finish at step4; C can start step5. Continuous retires A after step1 and admits C for step2 if capacity permits. These ticks are simulation, not milliseconds or GPU throughput.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def schedule(lengths,capacity,continuous):
    if type(capacity) is not int or capacity<1 or any(type(n) is not int or n<1 for n in lengths):
        raise ValueError("invalid workload")
    if not continuous:
        out=[];t=0
        for i in range(0,len(lengths),capacity):
            group=lengths[i:i+capacity]
            out.extend(t+n for n in group)
            t+=max(group)
        return out
    import heapq
    slots=[0]*capacity
    heapq.heapify(slots);out=[]
    for n in lengths:
        end=heapq.heappop(slots)+n
        out.append(end);heapq.heappush(slots,end)
    return out
```

</details>

```bash
python scripts/check.py 58-continuous-batching
python scripts/check.py 58-continuous-batching --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Replay identical arrival/length traces with fixed slot and KV budgets; compare static, continuous and prefill-aware scheduling. Report TTFT/ITL ticks, throughput, occupancy and starvation; record dropped requests. Optional real server pins engine/model/hardware and uses synchronized wall-clock measurements.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
