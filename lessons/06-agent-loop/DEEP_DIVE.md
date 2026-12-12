# Bounded state transitions and progress

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

State includes task, observations, pending action, budget and terminal reason. Policy proposes; runtime validates; environment transitions. Every iteration consumes budget, and no terminal state executes actions. Independent per-step success p over H steps yields p^H, illustrating compounding error, not a literal model of correlated failures.

## 2. Worked counterexample

At p=.95,H=20, all-step success ≈.358. Repeated action alone is not necessarily a loop: legitimate polling observes a changing state; identical action and observation with no progress are stronger evidence.

## 3. Layered experiment and research

Add explicit terminal reasons, step/token/deadline budgets and normalized action+observation progress detection. Inject malformed actions, errors and legitimate polling; measure premature stops as well as saved calls. Verify final state, not just fluent text.

Complete the original [exercise](exercise.py) with `python scripts/check.py 06-agent-loop --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Three polls produce pending,pending,ready. Why is detecting repeated action names wrong, and what limitation remains if pairs are used?

<details><summary>Reference answer</summary>

Action-only stops early despite a changing future observation. Pair-based threshold three tolerates two pending observations but falsely stops three-pending-then-ready. It is a progress heuristic, not a proof. A hard step/deadline budget is still necessary.

</details>

**Reference research design**

Use a frozen set of fast success, slow success, permanent pending and tool failure fixtures. Compare budget-only, action-only and progress-aware loops with the same budget. Report true state success, false stops and calls; classify unknown side effects and reconcile rather than blindly retry.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
