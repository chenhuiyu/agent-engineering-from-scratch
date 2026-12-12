# Lifecycle and temporal consistency

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Working, episodic, semantic and procedural memory represent different uses, not exclusive storage types. Separate write, retrieval, correction and deletion policies. Store provenance, scope, observation time and confidence. Explicit current constraints override retrieved defaults; avoid promoting an inferred preference to a confirmed permanent fact.

## 2. Worked counterexample

A user prefers English generally but requests Chinese today. Session override should not erase the long-term preference. A permanent correction creates a new version and invalidates derived artifacts.

## 3. Layered experiment and research

Generate multi-session users with corrections, temporary preferences and deletion. Compare no memory, latest-only and version-aware strategies. Measure stale-fact errors, correct use, false memory injection and deletion impact. Filter tenant/scope before ranking.

Complete the original [exercise](exercise.py) with `python scripts/check.py 10-memory --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
