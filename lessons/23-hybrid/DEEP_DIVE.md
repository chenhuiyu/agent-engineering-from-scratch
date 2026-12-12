# Rank fusion and score calibration

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

RRF sums 1/(k+rank) for lists containing a document. It avoids comparing different score scales but loses score gaps. Score fusion needs normalization or learned weights on validation. Authorization before union is mandatory; use deterministic ties and report candidate recall separately from final ordering.

## 2. Worked counterexample

k=60: A rank 1 in one list gives .01639; B rank 3 in two gives .03175. Lower k emphasizes head ranks.

## 3. Layered experiment and research

Build complementary lexical/dense query slices; compare individual rankers, RRF and normalized score fusion with equal candidate budgets. Measure Recall, nDCG, latency and per-query wins/losses; test empty lists.

Complete the original [exercise](exercise.py) with `python scripts/check.py 23-hybrid --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Lexical ranks A,B,C; dense ranks C,A,D. With c=60, compare A and C.

<details><summary>Reference answer</summary>

A=1/61+1/62≈.03252; C=1/63+1/61≈.03227, so A wins. Missing list contributes zero; do not assign it arbitrary raw score. Deterministic ties use stable IDs.

</details>

**Reference research design**

Evaluate lexical-only,dense-only,RRF on identical holdout, at fixed candidate budget and top-k. Tune fusion constant on validation. Track unique relevant additions, duplicate candidates, query class (ID vs synonym), latency and downstream coverage. Reranking cannot recover documents excluded from both lists.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
