# Byte-budgeted LRU cache

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../56-prefix-cache/README.md)

**L4 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

A count-limited cache fails when entries have unequal sizes. Weighted LRU evicts least-recently accessed entries until total bytes fit the budget. Reads update recency, replacing an entry subtracts its old weight, and oversize entries must not silently violate the budget. This single-process implementation does not address concurrency or distributed coherence.

![Byte-budgeted LRU cache](../../docs/diagrams/mermaid/80-weighted-lru-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Incoming value bytes"] -->
    B["Check byte budget"] -->
    C["Evict oldest"] -->
    D["Store and update weight"]
```
</details>

## 2. Worked example

Budget 5, a=2,b=3; access a, insert c=3 → evict b.

## 3. Hands-on lab

Cache(capacity), get(key)→bytes or None, put(key,value:bytes)→bool; oversized value rejected without modifying cache.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 80-weighted-lru --exercise
python scripts/check.py 80-weighted-lru
```

## 4. Ablation and research assignment

Replay a skewed access trace under entry-count LRU and byte-budget LRU; report byte hit rate and eviction count.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://docs.python.org/3/library/collections.html#collections.OrderedDict

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

A cache bounded by entry count can exceed memory when entries vary in size. Weighted LRU tracks total byte cost and evicts least recently used items until the new one fits. An oversized object should be rejected without evicting useful entries; actual memory includes metadata and pinned references.

### Predict before revealing the answer

**Question:** Capacity10, a,b,c each3 bytes, insert x size9. What evicted? What if x size11?

<details><summary>Worked answer</summary>

All three must be evicted for x9. x11 cannot fit even alone; reject without mutation. Admission policy may avoid x9 if expected value low. A hit and each eviction amortized O(1) with hash+ordered list.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
class Cache:
    def __init__(self,capacity):
        from collections import OrderedDict
        if type(capacity) is not int or capacity<1:raise ValueError("invalid capacity")
        self.capacity=capacity;self.size=0;self.data=OrderedDict()
    def get(self,key):
        if key not in self.data:return None
        self.data.move_to_end(key);return self.data[key]
    def put(self,key,value):
        if type(value) is not bytes:raise ValueError("bytes required")
        if len(value)>self.capacity:return False
        if key in self.data:self.size-=len(self.data.pop(key))
        while self.size+len(value)>self.capacity:
            _,old=self.data.popitem(last=False);self.size-=len(old)
        self.data[key]=value;self.size+=len(value);return True
```

</details>

```bash
python scripts/check.py 80-weighted-lru
python scripts/check.py 80-weighted-lru --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Replay mixed-size Zipf, scans and repeated large objects; compare count LRU, byte LRU and size-aware admission at equal byte caps. Measure object/byte hit rates, saved work and churn. Test replacement size, oversize, zero size and pinned entries; distinguish payload and actual memory.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
