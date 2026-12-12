# Hybrid search and reciprocal rank fusion

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L3 · 60–120 min**

## 1. Theory, mathematics and trade-offs

Lexical and dense scores are not directly comparable. Reciprocal Rank Fusion combines ranked lists with score(d)=sum_i 1/(c+rank_i(d)), ranks start at 1. This is robust to score scaling but ignores score magnitude and may amplify duplicates unless deduplicated. Rerankers can improve precision at additional cost.

Figure: sparse and dense retrieval run in parallel, reciprocal rank fusion merges them, and a reranker orders the final list.

```mermaid
graph LR
    A["Query"] --> B["BM25 search"]
    A --> C["Dense search"]
    B --> D["RRF fusion"]
    C --> D
    D --> E["Rerank top k"]
    E --> F["Final ranked list"]
```

## 2. Worked engineering example

A document ranked second by both retrievers may beat one ranked first by just one.

## 3. Hands-on implementation contract

Implement fuse(rankings,k,c=60), deduplicate each list preserving first rank, return ranked IDs with deterministic ties.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 23-hybrid --exercise
```

## 4. Advanced assignment

Compare RRF and learned reranking on recall@20, nDCG@10 and latency; calibrate on dev data only.

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf
