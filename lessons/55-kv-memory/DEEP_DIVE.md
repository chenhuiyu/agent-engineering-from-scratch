# KV geometry, fragmentation and admission

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

For decoder-only attention, KV bytes/token=2×layers×KV_heads×head_dim×bytes_element. GQA reduces KV heads relative to query heads. A block allocator reserves ceil(length/block)×block slots per sequence, wasting less than one block per active sequence before metadata and sharing. Admission must account for future generated tokens or preemption; model weights and workspaces also consume device memory.

## 2. Worked counterexample

32 layers,8 KV heads,128 dim,2 bytes ⇒131072 bytes/token=128KiB. 8192 tokens ≈1GiB KV; with block16,length17 reserves32 slots, waste15/32≈46.9%.

## 3. Layered experiment and research

Sweep block sizes and length distributions, measuring allocated/used ratio, allocator metadata proxy and admission failures. Add shared-prefix refcounts and copy-on-write for diverging continuations. Compare MHA vs GQA estimates, explicitly excluding weights and workspace; reconcile with an actual engine if available.

Complete the original [exercise](exercise.py) with `python scripts/check.py 55-kv-memory --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** 32 layers, 8 KV heads, head dim128, BF16=2 bytes, 4096 tokens, batch1. Estimate KV storage.

<details><summary>Reference answer</summary>

2(K,V)×32×8×128×2×4096=536,870,912 bytes =512 MiB. Doubling batch or tokens doubles this ideal storage. With 16-token pages, allocated slots round up per sequence; real GPU memory also includes metadata and workspaces.

</details>

**Reference research design**

Sweep context lengths, batch, KV heads and dtype in formula, compare page rounding to exact tokens and report fragmentation. For hardware measure allocated/reserved peak with fixed model, engine, warm-up and synchronized runs; separate weights, KV and temporary memory. Check tenant ownership and capacity rejection.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
