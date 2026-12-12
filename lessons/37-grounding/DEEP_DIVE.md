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

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Source says return window30 days; answer says 30 days and free shipping. Is the entire answer grounded?

<details><summary>Reference answer</summary>

Only first claim supported. The second needs evidence or removal/uncertainty. A single citation cannot cover unrelated claims. Evaluate supported claims/checked claims and necessary fact completeness separately.

</details>

**Reference research design**

Create claims with direct support, missing evidence, negation, conflicting versions and correct-but-unsupported guesses. Map each claim to authorized spans. Compare citation-presence baseline and claim-level verifier; calibrate on human annotations and measure abstention, precision and coverage. Handle conflicts by authoritative version not recency alone.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
