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
