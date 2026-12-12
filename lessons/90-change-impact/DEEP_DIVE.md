# Reverse reachability and conservative invalidation

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

If A depends on B, change B may affect A; reverse adjacency allows BFS/DFS from changed nodes in O(V+E). Strongly connected components represent cyclic dependency groups and can be condensed to a DAG. Impact set is conservative only with complete modeled edges; dynamic dependencies and behavior-preserving changes complicate interpretation. Use as test-selection signal, not proof of safety.

## 2. Worked counterexample

A→B,B→C,C→B,D independent. Change C yields {A,B,C}; B/C form SCC. A textual comment-only change may not alter behavior, but conservative graph still selects all three.

## 3. Layered experiment and research

Implement reverse graph and SCC condensation; test cycles, missing external nodes and multiple changed files. Compare direct dependents, transitive closure and coverage-assisted selection on injected known regressions. Report missed failures, extra tests and latency; always retain full release regression.

Complete the original [exercise](exercise.py) with `python scripts/check.py 90-change-impact --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** A→B,B→C,C→B,D independent. Change C. Impact set?

<details><summary>Reference answer</summary>

{A,B,C}; B/C form SCC. D unaffected under modeled graph. A comment-only change still selects affected nodes, illustrating conservative overapproximation. Missing dynamic edge can cause false negatives.

</details>

**Reference research design**

Implement reverse reachability and SCC condensation, test cycles, multiple changes and missing modules. Compare direct vs transitive vs coverage-assisted tests on seeded regressions, report missed failures and extra tests. Retain full release regression and document unknown dependencies.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
