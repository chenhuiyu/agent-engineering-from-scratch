# Prefix reuse and cache isolation

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../55-kv-memory/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematics

Autoregressive causal attention allows KV reuse for an identical prefix under identical model weights, tokenizer, position and adapter settings. A cache key must include the execution namespace; cross-tenant reuse can leak information. This teaching cache stores token tuples, not KV tensors. Longest cached prefix saves that many prefill tokens in an idealized count.

![Prefix reuse and cache isolation](../../docs/diagrams/mermaid/56-prefix-cache-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Trusted namespace"] -->
    B["Cached token prefix"] -->
    C["Longest match"] -->
    D["Prefill savings"]
```
</details>

## 2. Worked example

Cache (tenant-A, model-v1, [1,2,3]); [1,2,4] reuses two tokens only if the cache includes that prefix, same tenant and model.

## 3. Hands-on lab

Implement Cache.add(namespace,tokens) and Cache.reused(namespace,tokens); treat namespace as trusted immutable identity, support overlapping prefixes.

Read [tests](test_lab.py), implement [exercise.py](exercise.py) independently, then review [solution.py](solution.py).

```bash
python scripts/check.py 56-prefix-cache --exercise
python scripts/check.py 56-prefix-cache
```

## 4. Ablation and advanced study

Replace linear prefix scanning with a radix trie and LRU byte budget; report hit rate and saved tokens separately from latency.

Freeze seeds, inputs and budgets; define baseline and success metrics before comparison. Record failures and all versions. Distinguish this teaching component from production and full-paper replication.

## 5. Mastery check

Pass tests, add one original counterexample, submit a hand derivation and reproducible experiment report. Explain time/space complexity, assumptions and production gaps.

## 6. Primary reading

- https://arxiv.org/abs/2312.07104
