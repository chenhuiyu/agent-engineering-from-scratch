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
