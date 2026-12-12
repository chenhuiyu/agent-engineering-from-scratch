# Optimistic concurrency and conflict semantics

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Atomic compare-and-set commits only if expected revision matches. It prevents lost updates to one record, not cross-record invariants. Revision order is not event time. Independent field updates may merge, competing corrections need an explicit policy; last-writer-wins can discard valid facts.

## 2. Worked counterexample

A/B read v7. A changes language to zh at v8; B's timezone update using v7 fails, rereads and may merge. If both change language, merging is not automatic.

## 3. Layered experiment and research

Simulate interleavings and implement SQLite conditional UPDATE CAS. Compare LWW, field merge and conflict rejection; test stale versions, duplicate events and out-of-order observations. Preserve provenance and discuss transactions across linked facts.

Complete the original [exercise](exercise.py) with `python scripts/check.py 25-memory-versioning --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
