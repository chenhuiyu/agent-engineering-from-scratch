# Contracts, identity and serialization

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Parsing bytes into an object, validating the schema and granting authority are distinct operations. Assignment binds a name to an object; a shallow copy shares nested objects. JSON decoding and a complete validation walk take O(n) time and worst-case space in input bytes. Bound the input before decoding, and reject duplicate keys when canonical interpretation matters.

## 2. Worked counterexample

a={"events":[]}; b=a.copy(); b["events"].append(1) changes a too. JSON with two role keys may keep the last one; a role supplied by the caller is not trusted.

## 3. Layered experiment and research

Add UTF-8 byte limits, duplicate-key detection and mutation-isolation tests. Compare copy strategies on nested state; record memory vs message size. Explain why type hints cannot enforce an authorization boundary.

Complete the original [exercise](exercise.py) with `python scripts/check.py 01-python-data --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
