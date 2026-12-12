# Claim-level evidence and abstention

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

A citation is a pointer; grounding requires that accessible source text actually supports a claim. Split an answer into atomic factual claims, align each to versioned spans, and distinguish support, contradiction and insufficient evidence. Retrieval relevance alone cannot establish entailment. Multi-hop conclusions need all premise links plus a valid inference.

## 2. Worked counterexample

Source says latency decreased, no accuracy measured. Answer claims latency and accuracy improved citing same source; first supported, second insufficient. Citation existence metric would wrongly pass both.

## 3. Layered experiment and research

Build labeled claim–span fixtures with negation, numerical units, partial support and multi-hop chains. Compare citation-existence baseline and support checker; report precision/recall of unsupported claims and abstention coverage. Require source versions and exact spans.

Complete the original [exercise](exercise.py) with `python scripts/check.py 37-grounding --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
