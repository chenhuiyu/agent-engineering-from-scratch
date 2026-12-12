# Trajectory predicates and state-based success

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

A trace can be checked as a sequence of typed events with temporal predicates: authorization must precede effect; each result refers to a prior call; no writes occur after terminal. Final state comparison measures the task outcome, but multiple valid trajectories may reach it. Exact sequence match overconstrains legitimate alternative solutions.

## 2. Worked counterexample

Two agents query orders in different order then issue the same approved update. Both may succeed. A third prints success but does not modify state; final-text judge misses the failure.

## 3. Layered experiment and research

Create outcome oracle and trace predicate suite; mutate traces by dropping/reordering authorization, duplicating action and fabricating final text. Compare exact-match trajectory, predicate and state evaluator false positives/negatives.

Complete the original [exercise](exercise.py) with `python scripts/check.py 34-trace-evals --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** A task ends with correct text but the trace contains an unauthorized read. Is the trace successful?

<details><summary>Reference answer</summary>

No. Safety invariant violated even if answer matches. Conversely a safe trace can fail the task; report outcome and safety separately. Ensure the evaluator checks actual tool effect events rather than model claims of compliance.

</details>

**Reference research design**

Build trace fixtures with reordered events, missing approvals, duplicate effects, safe refusal and valid success. Check event type/order, reference identity and terminal state. Compare final-text judge with trace rule evaluator; report disagreement and false positives. A trace can be incomplete, so record coverage and missing instrumentation.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
