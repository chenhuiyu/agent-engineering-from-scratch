# Metric derivations and averaging

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Recall@k divides unique hits by relevant count; reciprocal rank uses first relevant position; nDCG divides discounted gains by ideal DCG. Declare binary/graded gain and empty-qrels policy. Macro weights queries equally, micro recall weights relevant-item counts. Unjudged documents need careful interpretation.

## 2. Worked counterexample

R={A,B}, ranking [X,A,C,B], k=3: recall=.5, RR=.5, nDCG=(1/log2(3))/(1+1/log2(3))≈.387.

## 3. Layered experiment and research

Implement metric tests for duplicates, graded labels, short rankings and no relevant items. Compare macro/micro and paired ranker deltas, bootstrap by query and report judgment coverage; never equate retrieval score with answer accuracy.

Complete the original [exercise](exercise.py) with `python scripts/check.py 24-retrieval-metrics --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Relevant {A,C}, retrieved [X,A,B], k=3. Compute recall, precision and RR.

<details><summary>Reference answer</summary>

One hit: recall=1/2, precision=1/3, RR=1/2. For binary nDCG, DCG=1/log2(3), ideal=1+1/log2(3), ratio≈.3869. A high first-hit score cannot prove multi-hop evidence complete.

</details>

**Reference research design**

Compute metrics per query, then macro-average; define empty-qrels policy and deduplicate predictions before ranking. Test graded relevance, k=0, ties, no relevant item and duplicate IDs. Compare task answer accuracy separately, use paired uncertainty on same queries.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
