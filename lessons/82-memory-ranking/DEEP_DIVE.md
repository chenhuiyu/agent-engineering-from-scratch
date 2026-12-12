# Multi-signal retrieval and temporal decay

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Score=w_r·relevance+w_i·importance+w_t·2^(−age/half_life). Half-life controls exponential decay, not eligibility. Signals need normalization; changing a score scale silently changes effective weight. For two candidates, solve weighted score difference to find when newer evidence overtakes older relevance. Explicit corrections and temporal validity should be hard filters or version policy, not merely recency bonuses.

## 2. Worked counterexample

Old relevance .9, age10; new relevance .7, age0, half-life10, equal importance. Old/new difference=.2w_r−.5w_t; new wins if w_t>.4w_r. A revoked fact must not win at any weight.

## 3. Layered experiment and research

Create labeled retrieval queries requiring current facts, historical facts and stable preferences. Sweep half-life and weights on dev; ablate each signal and measure top-k recall, stale retrieval and downstream use separately on frozen test. Include future timestamps and incomparable score scales.

Complete the original [exercise](exercise.py) with `python scripts/check.py 82-memory-ranking --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Old relevance .9, age10; new .7,age0, T10, equal importance. When does new outrank old?

<details><summary>Reference answer</summary>

Old−new=.2w_r−.5w_t, so new wins if w_t>.4w_r. A revoked fact must never win regardless of weights. Historical queries may intentionally seek old eligible revisions.

</details>

**Reference research design**

Label current, historical and stable preference queries; tune half-life/weights only on dev and ablate each signal. Report top-k relevant recall, stale retrieval and downstream use separately, including future timestamps, scale shifts and hard scope constraints.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
