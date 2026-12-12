# Hybrid search and reciprocal rank fusion

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L3 · 60–120 min**

## 1. Theory, mathematics and trade-offs

Lexical and dense scores are not directly comparable. Reciprocal Rank Fusion combines ranked lists with score(d)=sum_i 1/(c+rank_i(d)), ranks start at 1. This is robust to score scaling but ignores score magnitude and may amplify duplicates unless deduplicated. Rerankers can improve precision at additional cost.

Figure: sparse and dense retrieval run in parallel, reciprocal rank fusion merges them, and a reranker orders the final list.

![Hybrid search and reciprocal rank fusion — diagram](../../docs/diagrams/mermaid/23-hybrid.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Query"] --> B["BM25 search"]
    A --> C["Dense search"]
    B --> D["RRF fusion"]
    C --> D
    D --> E["Rerank top k"]
    E --> F["Final ranked list"]
```
</details>

## 2. Worked engineering example

A document ranked second by both retrievers may beat one ranked first by just one.

Figure: doc X ranked 2nd by both retrievers scores 1/(60+2) + 1/(60+2) = 0.0323, beating doc Y ranked 1st by one at 1/(60+1) = 0.0164; ranks start at 1 and c = 60.

![RRF worked example: second place twice beats first place once — diagram](../../docs/diagrams/mermaid/23-hybrid-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Doc X: rank 2 by BM25, rank 2 by dense"] --> B["1/(60+2) + 1/(60+2) = 0.0323"]
    C["Doc Y: rank 1 by BM25 only"] --> D["1/(60+1) = 0.0164"]
    B --> E["X beats Y"]
    D --> E
    F["Rule"] --> G["Ranks start at 1, c = 60"]
    G --> H["Deduplicate each list first"]
    H --> I["Deterministic tie-break"]
```
</details>

## 3. Hands-on implementation contract

Implement fuse(rankings,k,c=60), deduplicate each list preserving first rank, return ranked IDs with deterministic ties.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 23-hybrid --exercise
```

## 4. Advanced assignment

Compare RRF and learned reranking on recall@20, nDCG@10 and latency; calibrate on dev data only.

Figure: RRF is robust to score scaling but ignores magnitude; score fusion needs normalization first; a reranker buys precision at extra latency and cost.

![RRF vs score fusion vs reranker — diagram](../../docs/diagrams/mermaid/23-hybrid-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["RRF"] --> B["Robust to score scaling"]
    A --> C["Ignores score magnitude"]
    D["Score fusion"] --> E["Needs normalization first"]
    F["Reranker"] --> G["Better precision"]
    F --> H["Extra latency and cost"]
    I["Rule"] --> J["Lexical and dense scores are not comparable"]
```
</details>

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Hybrid retrieval combines complementary signals, often lexical precision and dense semantic recall. Raw scores may have different scales; rank-based fusion avoids assuming comparable units. Reciprocal rank fusion adds 1/(c+rank) for each list in which a document appears. Candidate truncation still matters.

### Predict before revealing the answer

**Question:** Lexical ranks A,B,C; dense ranks C,A,D. With c=60, compare A and C.

<details><summary>Worked answer</summary>

A=1/61+1/62≈.03252; C=1/63+1/61≈.03227, so A wins. Missing list contributes zero; do not assign it arbitrary raw score. Deterministic ties use stable IDs.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
from collections import defaultdict
def fuse(rankings,k,c=60):
    if k<0 or c<=0: raise ValueError('policy')
    scores=defaultdict(float)
    for ids in rankings:
        for rank,i in enumerate(dict.fromkeys(ids),1): scores[i]+=1/(c+rank)
    return sorted(scores,key=lambda i:(-scores[i],i))[:k]
```

</details>

```bash
python scripts/check.py 23-hybrid
python scripts/check.py 23-hybrid --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Evaluate lexical-only,dense-only,RRF on identical holdout, at fixed candidate budget and top-k. Tune fusion constant on validation. Track unique relevant additions, duplicate candidates, query class (ID vs synonym), latency and downstream coverage. Reranking cannot recover documents excluded from both lists.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
