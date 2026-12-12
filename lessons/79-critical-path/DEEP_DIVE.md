# Precedence bounds and finite-resource schedules

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Earliest finish EF(v)=duration(v)+max EF(parent), computed topologically in O(V+E). Critical path CP=max EF is a lower bound on makespan with unlimited workers. For W identical workers, makespan≥max(CP,total work/W); resource affinities, network latency and precedence can make this loose. Slack measures how much an activity can slip without delaying a fixed project end under the assumed schedule model.

## 2. Worked counterexample

A=4,B=3,C=2 independent, D=5 after A and B. CP=9, work=14, W=2 bound=max(9,7)=9. One worker needs14; poor ordering can delay A and push actual makespan beyond9.

## 3. Layered experiment and research

Implement reverse latest-start/slack pass and bounded-worker list scheduler. Compare FIFO, longest-duration and critical-path priority on same DAGs; report makespan/lower-bound ratio, idle time and dependency violations. Inject task failure and mark descendants blocked rather than treating bound as achievable.

Complete the original [exercise](exercise.py) with `python scripts/check.py 79-critical-path --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** A=4,B=3,C=2 independent; D=5 after A,B. Critical path and total work? Two-worker bound?

<details><summary>Reference answer</summary>

CP=max(4,3)+5=9, work14, two-worker bound max(9,7)=9. This particular graph can attain9 by starting A/B, then C while D runs. A different order may delay D.

</details>

**Reference research design**

Compute topological earliest finish and reverse latest start/slack; compare FIFO, longest-duration and critical-path-priority finite scheduling. Report makespan/lower-bound ratio, idle time and dependency violations; inject task failure and mark descendants blocked. Test cycles and zero durations.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
