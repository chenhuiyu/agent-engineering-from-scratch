# Deterministic replay and event-sourced execution

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../27-checkpoint/README.md)

**L4 · 90–150 minutes · standard-library Python**

## 1. Why this matters and how it works

A replayable workflow reconstructs state by folding an ordered event history: s(t+1)=reduce(s(t),e(t)). A model call, current time, random choice or external API result is nondeterministic and must be recorded rather than re-executed during replay. A strict sequence and state-transition contract detect gaps, duplicated events and invalid transitions. This is a reducer, not a durable event store. Recording an intent is not proof that an external side effect occurred; reconcile uncertain effects using a stable idempotency key.

## 2. Worked example

Events started, tool_result('order found'), finished yield a completed state containing the recorded result, with zero new tool calls. A finished event before started is invalid.

## 3. Implementation lab

Implement replay(events). Events are dicts with 1-based contiguous seq, kind and optional value. Start once; accept tool_result only while running; finish once; reject every invalid transition and sequence gap. Empty history returns new state.

Read the [tests](test_lab.py) and implement [exercise.py](exercise.py) before inspecting [solution.py](solution.py).

```bash
python scripts/check.py 40-deterministic-replay --exercise
python scripts/check.py 40-deterministic-replay
```

## 4. Failure-driven advanced assignment

Version event schemas and replay old fixtures after a workflow upgrade. Design append-only storage with atomic sequence allocation, snapshots, compaction and recovery. Explain why an LLM call belongs outside the deterministic reducer.

## 5. Mastery check

Submit the passing tests, at least one original counterexample, an experiment or failure trace, and a short design review explaining assumptions, trade-offs and limitations. Distinguish what the code proves from production guarantees it does not provide.

## 6. Primary reading

- https://docs.temporal.io/encyclopedia/retry-policies

Read the primary source and compare its production contract with the teaching implementation; record the version or access date.
