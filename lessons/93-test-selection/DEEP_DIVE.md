# Risk-based regression selection under time budgets

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Given changed code units and historical test coverage, budgeted selection maximizes covered changed units using costs, but coverage is execution evidence, not assertion adequacy. Greedy marginal coverage/time can favor cheap shallow tests and miss expensive critical tests. Treat safety-critical suites as mandatory and preserve a full-suite release gate. Historical coverage may become stale after refactoring.

## 2. Worked counterexample

Budget3s: smoke test covers A,B,C in1s but asserts nothing; focused test covers A in3s and catches injected bug. Coverage-greedy prefers smoke; mutation testing exposes assertion gap.

## 3. Layered experiment and research

Inject seeded mutations into trusted toy repository; compare full suite, coverage-greedy and risk-weighted selection. Report runtime, mutation kill rate, uncovered changed units and false green rate. Simulate stale coverage and enforce mandatory checks before discretionary budget.

Complete the original [exercise](exercise.py) with `python scripts/check.py 93-test-selection --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Budget3s: smoke1s covers A,B,C but no assertions; focused3s covers A and catches bug. Which is better for bug detection?

<details><summary>Reference answer</summary>

Focused. Coverage greedy would favor smoke but mutation testing exposes its weakness. Select risk-critical tests first and use coverage as a heuristic for remaining budget, not proof of correctness.

</details>

**Reference research design**

Seed mutations in a trusted toy repo; compare full, coverage-greedy and risk-weighted test sets at fixed time. Report mutation kill, false green, runtime and uncovered changed units. Simulate stale coverage; keep mandatory and full release checks.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
