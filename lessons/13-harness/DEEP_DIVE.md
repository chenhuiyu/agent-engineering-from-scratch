# Ambiguous effects and durable execution

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

A harness owns state, tools, budgets, checkpoints and evaluation. External success before local acknowledgement creates an uncertain interval. Exactly-once external effects require idempotency or reconciliation provided by the external service; local checkpoint alone cannot ensure it. Replay must use recorded nondeterministic outputs.

## 2. Worked counterexample

Persist intent k, execute fake payment k, crash before ack. Recover by querying status or retrying same k; if neither is supported mark unknown for reconciliation, never use a new key blindly.

## 3. Layered experiment and research

Inject failures before/after intent, effect and ack. Compare naive retry vs idempotent service vs reconciliation; assert zero duplicate mutations and explicit unknown states. Design versioned event schema and reducer separated from executor.

Complete the original [exercise](exercise.py) with `python scripts/check.py 13-harness --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
