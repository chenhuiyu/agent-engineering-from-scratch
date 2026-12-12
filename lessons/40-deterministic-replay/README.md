# Deterministic replay and event-sourced execution

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../27-checkpoint/README.md)

**L4 · 90–150 minutes · standard-library Python**

## 1. Why this matters and how it works

A replayable workflow reconstructs state by folding an ordered event history: s(t+1)=reduce(s(t),e(t)). A model call, current time, random choice or external API result is nondeterministic and must be recorded rather than re-executed during replay. A strict sequence and state-transition contract detect gaps, duplicated events and invalid transitions. This is a reducer, not a durable event store. Recording an intent is not proof that an external side effect occurred; reconcile uncertain effects using a stable idempotency key.

Figure: s(t+1) = reduce(s(t), e(t)); nondeterministic calls are recorded, never re-executed.

![Replay folds an ordered event history into state](../../docs/diagrams/mermaid/40-deterministic-replay-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Event history, ordered"] --> B["replay(events)"]
    B --> C["s(t+1) = reduce(s(t), e(t))"]
    C --> D["Deterministic state"]
    E["Model call, time, random, API"] --> F["Recorded, not re-executed"]
    F --> B
    D --> G["Same events, same state, zero new tool calls"]
```
</details>

## 2. Worked example

Events started, tool_result('order found'), finished yield a completed state containing the recorded result, with zero new tool calls. A finished event before started is invalid.

Figure: started, tool_result and finished rebuild the completed state from the recorded result alone.

![Worked example: three events, zero new tool calls](../../docs/diagrams/mermaid/40-deterministic-replay-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["started, seq 1"] --> B["tool_result order found, seq 2"]
    B --> C["finished, seq 3"]
    C --> D["State: completed, recorded result"]
    D --> E["Zero new tool calls"]
    F["finished before started"] --> G["Invalid transition, reject"]
```
</details>

## 3. Implementation lab

Implement replay(events). Events are dicts with 1-based contiguous seq, kind and optional value. Start once; accept tool_result only while running; finish once; reject every invalid transition and sequence gap. Empty history returns new state.

Read the [tests](test_lab.py) and implement [exercise.py](exercise.py) before inspecting [solution.py](solution.py).

```bash
python scripts/check.py 40-deterministic-replay --exercise
python scripts/check.py 40-deterministic-replay
```

## 4. Failure-driven advanced assignment

Version event schemas and replay old fixtures after a workflow upgrade. Design append-only storage with atomic sequence allocation, snapshots, compaction and recovery. Explain why an LLM call belongs outside the deterministic reducer.

Figure: sequence gaps, a duplicate start, a tool_result outside running, or a second finish are all rejected.

![Replay validation: gaps, duplicates and bad transitions](../../docs/diagrams/mermaid/40-deterministic-replay-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["replay(events)"] --> B["seq 1-based and contiguous?"]
    B -->|no| C["Reject: sequence gap"]
    B -->|yes| D["Start once?"]
    D -->|no| E["Reject: duplicate start"]
    D -->|yes| F["tool_result only while running?"]
    F -->|no| G["Reject"]
    F -->|yes| H["Finish once?"]
    H -->|no| I["Reject"]
    H -->|yes| J["Empty history: new state"]
```
</details>

## 5. Mastery check

Submit the passing tests, at least one original counterexample, an experiment or failure trace, and a short design review explaining assumptions, trade-offs and limitations. Distinguish what the code proves from production guarantees it does not provide.

## 6. Primary reading

- https://docs.temporal.io/encyclopedia/retry-policies

Read the primary source and compare its production contract with the teaching implementation; record the version or access date.

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Replay reconstructs state from recorded events instead of rerunning nondeterministic operations. A pure reducer maps previous state and event to next state. Model outputs, timestamps, random choices and external receipts must be recorded if needed for deterministic reconstruction. Replay must not execute side effects again.

### Predict before revealing the answer

**Question:** Recorded events are add3, add5, subtract2. What is final state from0? What if replay calls a fresh random model?

<details><summary>Worked answer</summary>

6. A fresh model call may choose a different action and destroys deterministic replay. Use recorded observation/result, and validate event sequence/version. A new execution is separate from replay.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def replay(events):
    status, results = "new", []
    for seq, e in enumerate(events, 1):
        if e["seq"] != seq:
            raise ValueError("invalid sequence")
        kind = e["kind"]
        if kind == "started" and status == "new":
            status = "running"
        elif kind == "tool_result" and status == "running":
            results.append(e["value"])
        elif kind == "finished" and status == "running":
            status = "finished"
        else:
            raise ValueError("invalid transition")
    return {"status": status, "results": results}
```

</details>

```bash
python scripts/check.py 40-deterministic-replay
python scripts/check.py 40-deterministic-replay --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Record synthetic event log with sequence IDs, schema version and effects. Compare fresh replay hash with live state, test duplicate, missing, reordered and unknown event versions. Migrate event schemas explicitly; capture external outcomes once and avoid effect execution during reducer application.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
