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
