# Diversity as a greedy marginal objective

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

MMR chooses the remaining document maximizing λ·rel−(1−λ)·max similarity to selected set. λ=1 gives relevance-only ranking; λ=0 after first selection favors least redundant but may choose irrelevant content. The first selection should have an explicit tie/relevance policy. With precomputed similarities, naive repeated scans cost O(k²N); maintaining each candidate's maximum similarity updates in O(kN). Greedy MMR is not a proof of global coverage optimality.

## 2. Worked counterexample

A=.95,B=.9,C=.7 relevance; sim(A,B)=.98,sim(A,C)=.1. λ=.5 after A: B=.45−.49=−.04; C=.35−.05=.30. C adds diversity but must still support task.

## 3. Layered experiment and research

Implement cached-max similarity and compare to naive recomputation using random symmetric matrices. On redundant evidence fixtures sweep λ, report recall, unique facts, duplicate tokens and latency; compare relevance-only with MMR under equal context budget. Test all ties and negative similarities with declared scale.

Complete the original [exercise](exercise.py) with `python scripts/check.py 83-mmr --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
