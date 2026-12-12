# Event folding and schema evolution

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Replay folds ordered events through pure reducer s_{t+1}=f(s_t,e_t). Wall time, randomness and model/tool responses are nondeterministic inputs to record, not re-run. Sequence uniqueness and monotonic order establish a durable prefix, while snapshots accelerate replay only if bound to prefix hash and schema version. Event migrations must preserve semantic meaning.

## 2. Worked counterexample

A previous tool returned stock=3; today returns 0. Replaying by calling tool changes historical state. Recorded observation yields original decision, while a new execution may query current stock.

## 3. Layered experiment and research

Generate event histories with gaps, duplicates and unknown versions. Compare full replay vs snapshot+suffix for equality and cost; test migration old fixtures. Simulate model revision changes and prove replay invokes zero external tools.

Complete the original [exercise](exercise.py) with `python scripts/check.py 40-deterministic-replay --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Recorded events are add3, add5, subtract2. What is final state from0? What if replay calls a fresh random model?

<details><summary>Reference answer</summary>

6. A fresh model call may choose a different action and destroys deterministic replay. Use recorded observation/result, and validate event sequence/version. A new execution is separate from replay.

</details>

**Reference research design**

Record synthetic event log with sequence IDs, schema version and effects. Compare fresh replay hash with live state, test duplicate, missing, reordered and unknown event versions. Migrate event schemas explicitly; capture external outcomes once and avoid effect execution during reducer application.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
