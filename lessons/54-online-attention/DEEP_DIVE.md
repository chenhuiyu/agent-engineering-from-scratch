# Deriving online softmax and stable attention

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

For block scores, maintain m=max score, l=Σexp(s−m), u=Σexp(s−m)v. Merge blocks A,B with m'=max(mA,mB), l'=e^(mA−m')lA+e^(mB−m')lB and analogous u'. Then output u/l. This follows by factoring the common exponential and is associative in exact arithmetic, enabling tiled reductions without materializing a full score matrix. GPU speed depends on memory traffic, tiling and hardware, not only arithmetic.

## 2. Worked counterexample

Block A score 1000,value2; B score 999,value4. m=1000,l=1+e^-1,u=2+4e^-1, output≈2.538. Naive exp(1000) overflows. For all-masked rows define explicit policy, not inf-inf arithmetic.

## 3. Layered experiment and research

Implement block-state merge and compare sequential, reversed and tree merge against stable full softmax on random and extreme scores. Record error versus block size, peak intermediate elements and mask behavior. Optional GPU experiment with fixed dtype/shape/warmup and synchronization; do not infer hardware speed from CPU operation count.

Complete the original [exercise](exercise.py) with `python scripts/check.py 54-online-attention --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Scores [1000,999], scalar values [2,4]. Compute stable output and explain why naive exp fails.

<details><summary>Reference answer</summary>

Weights proportional [1,e^-1], normalized [.7311,.2689]; output≈2.53788. Direct exp(1000) exceeds ordinary floating range. For vector values, u is a vector and uses the same rescale factor componentwise.

</details>

**Reference research design**

Compare dense stable reference, streaming recurrence and tiled merges over fixed random shapes and extreme scores; test empty/all-masked input policy and dimensions. Check sequential/reverse/tree reduction tolerance by dtype. GPU IO/latency requires real kernel and synchronized profiling, not a CPU loop inference.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
