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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Autoregressive decoding caches key/value vectors for previously processed tokens. KV bytes depend on layers, sequence length, key-value heads, head dimension, batch and dtype. Grouped-query attention reduces KV head count relative to query heads. Cache storage differs from model weights, temporary activations and allocator overhead.

### Predict before revealing the answer

**Question:** 32 layers, 8 KV heads, head dim128, BF16=2 bytes, 4096 tokens, batch1. Estimate KV storage.

<details><summary>Worked answer</summary>

2(K,V)×32×8×128×2×4096=536,870,912 bytes =512 MiB. Doubling batch or tokens doubles this ideal storage. With 16-token pages, allocated slots round up per sequence; real GPU memory also includes metadata and workspaces.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def memory(lengths,layers,kv_heads,head_dim,element_bytes,block):
    args=(layers,kv_heads,head_dim,element_bytes,block)
    if any(type(x) is not int or x<=0 for x in args):
        raise ValueError("invalid model geometry")
    lengths=list(lengths)
    if any(type(x) is not int or x<0 for x in lengths):
        raise ValueError("invalid length")
    per=2*layers*kv_heads*head_dim*element_bytes
    return sum(lengths)*per,sum((t+block-1)//block*block for t in lengths)*per
```

</details>

```bash
python scripts/check.py 55-kv-memory
python scripts/check.py 55-kv-memory --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Sweep context lengths, batch, KV heads and dtype in formula, compare page rounding to exact tokens and report fragmentation. For hardware measure allocated/reserved peak with fixed model, engine, warm-up and synchronized runs; separate weights, KV and temporary memory. Check tenant ownership and capacity rejection.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
