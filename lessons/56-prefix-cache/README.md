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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Prefix caching reuses intermediate KV states only when the effective prefix and model execution configuration match. It is not semantic response caching. Cache identity may include tokenizer/model revisions, adapter, positional configuration, and tenant scope. Sharing mutable or unauthorized state is unsafe.

### Predict before revealing the answer

**Question:** Requests share first 1000 tokens, then suffix lengths 20 and 30. Assuming exact prefix reuse, how many prefill tokens are avoided on second?

<details><summary>Worked answer</summary>

1000 tokens of repeated prefix processing in the idealized accounting, not necessarily 1000/1030 of wall-clock time. If tokenizer, adapter, model or scope differ, reuse may be invalid. Prefix identity is based on exact token sequence and configuration.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
class Cache:
    def __init__(self):
        self.entries={}
    def add(self,namespace,tokens):
        t=tuple(tokens)
        self.entries.setdefault(namespace,set()).add(t)
    def reused(self,namespace,tokens):
        t=tuple(tokens);best=0
        for old in self.entries.get(namespace,()):
            n=0
            for a,b in zip(old,t):
                if a!=b:break
                n+=1
            best=max(best,n)
        return best
```

</details>

```bash
python scripts/check.py 56-prefix-cache
python scripts/check.py 56-prefix-cache --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Replay shared-prefix, near-match and disjoint requests, compare no cache and exact-prefix cache with byte budget. Measure reused tokens, lookup/eviction cost, TTFT and isolation. Invalidate version changes and test tenant collision; do not infer correctness from cache-hit rate.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
