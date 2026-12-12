# Admissibility, consistency and optimality

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

A* prioritizes f(n)=g(n)+h(n). Admissibility h(n)≤true remaining cost and h(goal)=0 supports optimality with nonnegative edges and reopen-on-improvement graph search. Consistency h(u)≤cost(u,v)+h(v) is stronger and permits simpler closed-set handling. Heuristic overestimation may yield faster but suboptimal search. Heap entries can be stale; compare against current best g before expansion.

## 2. Worked counterexample

S→A=4,S→B=1,B→A=1,A→G=1. True optimal cost3 via B. If h(B)=100 and h(A)=0, A* can pop G cost5 first. With h=0 A* becomes Dijkstra.

## 3. Layered experiment and research

Generate weighted grids with a known shortest-path oracle. Compare zero, admissible Manhattan scaled by minimum edge and deliberately overestimated heuristics. Record expanded nodes, heap peak and optimality gap; test reopen with inconsistent admissible h, unreachable goal and negative-edge rejection.

Complete the original [exercise](exercise.py) with `python scripts/check.py 77-a-star --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** S→A=4,S→B=1,B→A=1,A→G=1. Optimal path? If h(B)=100 and h(A)=0?

<details><summary>Reference answer</summary>

S-B-A-G cost3. An overestimate can pop G via A cost5 first, losing optimality. With h=0, A* becomes Dijkstra. Goal-on-pop optimality relies on appropriate assumptions and reopening when needed.

</details>

**Reference research design**

Use weighted grids with exact Dijkstra oracle; compare zero, admissible Manhattan and overestimate. Report expansions, heap peak and optimality gap; test unreachable, stale entries and improved path reopening. Reject negative edges for this implementation.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
