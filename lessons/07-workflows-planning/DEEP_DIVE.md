# Precedence, critical paths and replanning

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

DAGs describe precedence, not full policy. Topological sort takes O(V+E); critical path bounds makespan with unlimited workers, and work/W gives another lower bound for W workers. Model-generated plans need validation and tool mapping; concurrent conflicting writes require ordering or explicit concurrency control.

## 2. Worked counterexample

A=2s,B=5s independent; C=3s depends on both. Serial 10s, ideal parallel 8s. If B fails C is blocked, not complete.

## 3. Layered experiment and research

Implement READY/RUNNING/SUCCEEDED/FAILED/BLOCKED scheduler, cycle rejection and worker cap. Compare static plan and replan after a fake retrieval failure; record dependency evidence and critical-path gap.

Complete the original [exercise](exercise.py) with `python scripts/check.py 07-workflows-planning --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** A and B independently take 2 and 3 seconds; C takes 4 and depends on both. What is the critical path with unlimited workers?

<details><summary>Reference answer</summary>

max(2,3)+4=7 seconds; serial work totals 9. If A fails, C is blocked even if B succeeds. A missing dependency or a cycle is a plan error, not a reason to execute remaining nodes blindly.

</details>

**Reference research design**

Validate node IDs, dependencies, cycles and allowed tools before starting. Use Kahn topological scheduling and bounded workers; propagate failure to blocked descendants, allow independent branches to finish when policy permits. Compare serial and parallel makespan and dependency violations on identical DAGs.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
