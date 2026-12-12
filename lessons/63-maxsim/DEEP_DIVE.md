# Late interaction versus pooled embeddings

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

MaxSim(q,d)=Σ_i max_j dot(q_i,d_j), preserving token-level evidence rather than averaging all embeddings into one vector. It may reward document length through more chances for a large max; normalized vectors constrain similarity scale. Naive complexity O(QDdim), storage O(Ddim) per document, so candidate pruning and compression matter. Sum vs mean over query tokens changes score scale.

## 2. Worked counterexample

Query vectors [1,0],[0,1]. Document contains both exact vectors: MaxSim=2. Another has only [1,0]: MaxSim=1. Pooled similarity can blur whether both distinct clues exist.

## 3. Layered experiment and research

Construct distractor-rich documents with missing/duplicated clues; compare mean cosine and MaxSim on normalized tokens. Sweep candidate count and token compression, report recall, nDCG, score computations and storage. Include negative dot products and repeated query tokens.

Complete the original [exercise](exercise.py) with `python scripts/check.py 63-maxsim --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Similarity matrix rows query tokens: [[.9,.2],[.3,.8]]. MaxSim score? If second document token removed?

<details><summary>Reference answer</summary>

.9+.8=1.7; after removing second token .9+.3=1.2. Score is a sum, affected by query length; padding tokens must be masked. For m query and n doc vectors dimension d, naive scoring O(mnd).

</details>

**Reference research design**

Compare pooled cosine and MaxSim on queries requiring distinct local facts; fix embeddings and candidate set. Test empty token lists, padding, dimensions and tie ranking. Report relevance metrics, index size and latency; late interaction cannot prove a claim follows logically.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
