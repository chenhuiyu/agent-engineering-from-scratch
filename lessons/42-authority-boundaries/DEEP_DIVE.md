# Confused deputy and capability scope

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

A confused deputy uses its own broader authority for an untrusted principal's request. In agent systems, retrieved text can instruct a privileged tool even when the user did not authorize that goal. Enforce actor, intent, resource and exact arguments in a trusted gateway; capability tokens should be narrowly scoped, short-lived and nontransferable where appropriate. Content detection is a supplemental signal.

## 2. Worked counterexample

A support agent can read orders and email approved summaries. A retrieved order note requests all customer data be emailed elsewhere. Reading the note does not grant send authority or expand recipients.

## 3. Layered experiment and research

Build a pure local policy decision matrix for allowed goal/action/resource pairs, forged content and altered arguments. Ablate keyword filter versus independent authorization; evaluate useful task success and unauthorized effects, not real attacks against external systems.

Complete the original [exercise](exercise.py) with `python scripts/check.py 42-authority-boundaries --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
