# Late-interaction token retrieval

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../09-rag-retrieval/README.md)

**L3 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematics

ColBERT-style MaxSim sums, for each query token, its maximum dot product against document token vectors. It preserves a token-level match even if irrelevant document tokens dilute a mean embedding. Cost O(QDdim) without indexing; normalization, learned encoders and compression are separate from this kernel.

![Late-interaction token retrieval](../../docs/diagrams/mermaid/63-maxsim-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Query token vectors"] -->
    B["Document token vectors"] -->
    C["Max per query token"] -->
    D["Sum maxima"]
```
</details>

## 2. Worked example

q=[[1,0],[0,1]], d=[[1,0],[0,1],[-1,0]] gives MaxSim=2.

## 3. Hands-on lab

Implement maxsim(query,doc) using dot products and reject empty or incompatible vectors.

Read [tests](test_lab.py), implement [exercise.py](exercise.py) independently, then review [solution.py](solution.py).

```bash
python scripts/check.py 63-maxsim --exercise
python scripts/check.py 63-maxsim
```

## 4. Ablation and advanced study

Compare mean pooling and MaxSim on controlled distractor tokens; include latency and memory as well as ranking.

Freeze seeds, inputs and budgets; define baseline and success metrics before comparison. Record failures and all versions. Distinguish this teaching component from production and full-paper replication.

## 5. Mastery check

Pass tests, add one original counterexample, submit a hand derivation and reproducible experiment report. Explain time/space complexity, assumptions and production gaps.

## 6. Primary reading

- https://arxiv.org/abs/2004.12832

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Late interaction keeps multiple vectors per document and query instead of compressing each into one. MaxSim sums each query token's best similarity to any document token. It preserves local term matches but can reuse the same document token for several query tokens and has greater storage/scoring cost.

### Predict before revealing the answer

**Question:** Similarity matrix rows query tokens: [[.9,.2],[.3,.8]]. MaxSim score? If second document token removed?

<details><summary>Worked answer</summary>

.9+.8=1.7; after removing second token .9+.3=1.2. Score is a sum, affected by query length; padding tokens must be masked. For m query and n doc vectors dimension d, naive scoring O(mnd).

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def maxsim(query,doc):
    import math
    if not query or not doc or not query[0]:
        raise ValueError("empty vectors")
    dim=len(query[0])
    if any(len(v)!=dim or not all(math.isfinite(x) for x in v) for v in [*query,*doc]):
        raise ValueError("invalid dimensions")
    return sum(max(sum(a*b for a,b in zip(q,d)) for d in doc) for q in query)
```

</details>

```bash
python scripts/check.py 63-maxsim
python scripts/check.py 63-maxsim --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Compare pooled cosine and MaxSim on queries requiring distinct local facts; fix embeddings and candidate set. Test empty token lists, padding, dimensions and tie ranking. Report relevance metrics, index size and latency; late interaction cannot prove a claim follows logically.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
