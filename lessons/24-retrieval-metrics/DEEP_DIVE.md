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
