# Lossy compression and invariant preservation

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Compaction is a lossy map from history to a smaller state. Separate hard constraints, pending actions, verified evidence and optional narrative. A summary is not authoritative merely because it is shorter. Maintain immutable source IDs and evaluate semantic equivalence for required fields rather than string similarity. A budget infeasible for mandatory facts should trigger explicit failure or retrieval, never silent dropping.

## 2. Worked counterexample

A user says do not submit without approval, then sends ten irrelevant messages. A summary that preserves topic but omits approval changes the action policy. Compress prose, not the obligation.

## 3. Layered experiment and research

Create long histories with corrections, negations and pending actions. Compare FIFO, summary-only and structured invariant+summary policies at equal token budget; score constraint retention, stale facts and evidence ID preservation, including repeated compaction drift.

Complete the original [exercise](exercise.py) with `python scripts/check.py 26-compaction --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
