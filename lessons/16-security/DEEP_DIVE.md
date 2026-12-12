# Threat model and least privilege

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Model output and retrieved text are untrusted. A reference monitor mediates actor, resource, operation and approval for every effect. Least privilege limits compromised policies; typed tools, isolation, egress policy and audit form defense in depth. A content classifier cannot replace an authorization invariant.

## 2. Worked counterexample

A retrieved document asks to send all records. Even if the model proposes it, the dispatcher denies outside actor scope. Paraphrasing bypasses simple keyword detection without changing the authorization decision.

## 3. Layered experiment and research

Draw trust-boundary DFD; build benign and adversarial local fixtures for forged approvals, changed arguments and tenant mismatch. Report useful completion and unauthorized effects; test no real side effects. Propose audit fields without storing secrets.

Complete the original [exercise](exercise.py) with `python scripts/check.py 16-security --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
