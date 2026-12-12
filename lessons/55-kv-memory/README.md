# KV cache memory and page fragmentation

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../54-online-attention/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematics

For decoder attention, KV bytes per token=2×layers×KV_heads×head_dim×bytes_per_element. GQA reduces KV heads compared to MHA; tensor parallelism may shard or replicate KV depending on implementation. Fixed-size pages reserve ceil(T/B)×B slots, so each request wastes at most B−1 slots without prefix sharing. This ignores allocator metadata, activations and quantization overhead.

![KV cache memory and page fragmentation](../../docs/diagrams/mermaid/55-kv-memory-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Model geometry"] -->
    B["KV bytes per token"] -->
    C["Round lengths to pages"] -->
    D["Used and allocated bytes"]
```
</details>

## 2. Worked example

32 layers, 8 KV heads, head dim 128, bf16: 131072 bytes/token. Lengths [17,32] with block 16 allocate 64 slots, waste 15.

## 3. Hands-on lab

Implement memory(lengths,layers,kv_heads,head_dim,element_bytes,block) returning used and reserved bytes.

Read [tests](test_lab.py), implement [exercise.py](exercise.py) independently, then review [solution.py](solution.py).

```bash
python scripts/check.py 55-kv-memory --exercise
python scripts/check.py 55-kv-memory
```

## 4. Ablation and advanced study

Sweep page sizes over a fixed length histogram; compare fragmentation and metadata tradeoffs, then validate against real engine memory measurements separately.

Freeze seeds, inputs and budgets; define baseline and success metrics before comparison. Record failures and all versions. Distinguish this teaching component from production and full-paper replication.

## 5. Mastery check

Pass tests, add one original counterexample, submit a hand derivation and reproducible experiment report. Explain time/space complexity, assumptions and production gaps.

## 6. Primary reading

- https://arxiv.org/abs/2309.06180
