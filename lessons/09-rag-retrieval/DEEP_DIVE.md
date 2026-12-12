# Ranking geometry and attribution

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Dense retrieval maps query/document to vectors, exact scanning O(Nd); ANN trades recall for latency/memory. Cosine normalizes magnitude while raw dot product does not. Rerankers reorder only retrieved candidates. Retrieval recall is separate from correctness and claim-level attribution; oracle evidence estimates one bottleneck, not a guaranteed generation ceiling.

## 2. Worked counterexample

Query (1,0), docs (1,1),(10,10),(1,0): raw dot prefers second, cosine prefers third. Missing relevant item from top-20 cannot be recovered by top-5 reranking.

## 3. Layered experiment and research

Compare overlap, cosine and hybrid on fixed labeled corpus with equal k; report recall/nDCG, then use retrieved vs oracle evidence with fixed answerer. Reproduce SciFact retrieval-only benchmark; evaluate unsupported citations independently.

Complete the original [exercise](exercise.py) with `python scripts/check.py 09-rag-retrieval --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** q=(1,0), A=(1,1), B=(2,2), C=(1,0). Which ranks first by dot product and cosine?

<details><summary>Reference answer</summary>

Dot: B=2, A=C=1. Cosine: C=1, A=B=.707. Unit normalization makes dot and cosine rankings equivalent. Zero vectors need explicit rejection or convention. For multi-hop, missing one required fact can make the entire answer unsupported.

</details>

**Reference research design**

Freeze query IDs, qrels and corpus revision. Compare lexical, dense and fused candidates at matched k; evaluate recall/nDCG, then run generation with retrieved versus oracle evidence. Track source-level support and authorization separately. Missing evidence leads to retry retrieval or abstention, not invented facts.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
