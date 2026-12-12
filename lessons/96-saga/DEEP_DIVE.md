# Compensation semantics and reconciliation

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

A saga composes local committed transactions with compensating business actions. On failure, reverse completed effects according to dependencies, not necessarily literal undo. A failed step may have an uncertain effect and should reconcile before compensation. Compensation itself is retryable only with idempotency; if irreversibility or compensation failure exists, expose reconciliation state. Durable orchestration persists events for recovery.

## 2. Worked counterexample

Reserve seat, reserve funds, fail ticket issuance. Release funds then seat only if those reserves completed. If issuing actually succeeded but acknowledgment lost, releasing both may create invalid booking; query receipt first.

## 3. Layered experiment and research

Build local fake reservation/payment/receipt services with crash injection before/after effect and compensation. Compare naive reverse compensation and reconciliation-aware saga. Assert invariant across states, record unresolved effects, duplicate compensation and recovery time. Explicitly model noncompensable steps and approval.

Complete the original [exercise](exercise.py) with `python scripts/check.py 96-saga --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
