# Interval alignment, uncertainty and modality clocks

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

For half-open intervals A=[a,b),B=[c,d), overlap=max(0,min(b,d)−max(a,c)); IoU=overlap/(lenA+lenB−overlap). Timestamp alignment presupposes shared clock origin and scale; offset and drift require calibration. Nearest-frame retrieval is not semantic alignment; retain source time ranges and uncertainty. Tolerance broadens recall but can introduce unrelated evidence.

## 2. Worked counterexample

Window[2,5), clip[1,3): overlap1, union4, IoU .25. Clip[5,7) touches but overlap0. A clock offset+1 could turn a true nonoverlap into apparent overlap; score must record calibration assumption.

## 3. Layered experiment and research

Simulate audio segments and frames with known event truth, offset, drift and jitter; compare nearest timestamp, interval overlap and tolerance-expanded windows. Report event precision/recall, time error and wrong-source citations; test boundary touch and duplicate modalities.

Complete the original [exercise](exercise.py) with `python scripts/check.py 99-temporal-alignment --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** A=[2,5), B=[1,3), C=[5,7). Overlap and IoU for A/B and A/C?

<details><summary>Reference answer</summary>

A/B overlap1, union4, IoU .25; A/C touch only, overlap0, IoU0. Clock offset can make apparent overlap without real coincidence. Align clocks before matching and define tolerance.

</details>

**Reference research design**

Simulate true audio/video events with offsets/drift/jitter; compare nearest-frame, interval overlap and tolerance expansion. Report event precision/recall, time error and wrong-source citations. Test exact boundaries and duplicate modalities, separate temporal and semantic labels.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
