# Term saturation and length normalization

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

BM25 sums IDF times f(k1+1)/(f+k1(1−b+b·dl/avgdl)). Positive IDF commonly log(1+(N−df+.5)/(df+.5)); as f grows, factor approaches k1+1. b=0 removes length penalty. Lexical mismatch remains even with optimal term weighting.

## 2. Worked counterexample

k1=1.2 at average length f=1,2,10 gives 1,1.375,1.964; f=1 and double length with b=.75 gives 2.2/3.1≈.710.

## 3. Layered experiment and research

Hand-calculate tiny corpus scores, compare reference, choose k1,b on validation then freeze test configuration. Run SciFact and inspect per-query changes for overlap, b=0, no title; record tokenizer and tie rule.

Complete the original [exercise](exercise.py) with `python scripts/check.py 22-bm25 --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Two equal-length documents contain a query term once and ten times. With k1=1.2 and length factor1, compare tf multiplier.

<details><summary>Reference answer</summary>

f(k1+1)/(f+k1) gives 1 for f=1 and 22/11.2≈1.964 for f=10, not 10. Rare IDs still benefit from high IDF; negated text can score highly without supporting the answer.

</details>

**Reference research design**

Compare overlap, TF and BM25 with fixed tokenizer and qrels. Sweep k1,b on validation only; report recall/nDCG and query latency on held-out data. Add empty docs, unseen terms and length extremes. Use real corpus counts rather than invented IDF or answer accuracy.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
