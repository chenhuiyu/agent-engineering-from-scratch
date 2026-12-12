# Retrieval, embeddings, RAG and memory foundations (Part 2 of 3)

[中文讲义](04-retrieval-part-2.zh-CN.md)

Part 2 of 3. [← Part 1](04-retrieval.md) · [Foundations index](README.md)

## Retrieval pipeline

Ingestion → chunking → embedding/indexing → query → candidates → filtering/reranking → prompt packing → grounded answer. Keep source IDs and metadata attached throughout. Sparse methods such as BM25 reward exact terms and term rarity; dense methods can match paraphrases. Hybrid methods combine rankings. Reciprocal rank fusion uses `sum_r 1/(k + rank_r(d))` with a configurable constant k. Cross-encoder reranking can improve relevance but adds latency.

![the RAG pipeline. Filtering happens before ranking reaches the model; anything after the filter is already trusted to be shown.](../diagrams/mermaid/foundations-04-retrieval-part-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["Documents"] --> B["Chunk + embed + index"]
    C["User query"] --> D["Retrieve candidates: BM25 + dense"]
    D --> E["Filter by tenant / ACL"]
    E --> F["Rerank top candidates"]
    F --> G["Pack evidence into prompt"]
    G --> H["Model answers with citations"]
```
</details>

*Figure 1: the RAG pipeline. Filtering happens before ranking reaches the model; anything after the filter is already trusted to be shown.*

Each stage has a distinct job, and failures localize to stages: if the answer cites the wrong document, the fault is usually in retrieval or reranking, not in generation. Query rewriting (expanding "it" to "the refund policy", adding synonyms) belongs before retrieval; citation checking belongs after generation. Never let the generation step silently repair a retrieval failure by inventing a citation — if no evidence supports the answer, the correct output is an abstention ("I don't know from these documents"), measured as its own metric.

### Worked example: BM25, step by step

BM25 scores a document d for a query term q as:

`score = IDF(q) × f×(k1+1) / (f + k1×(1 − b + b×|d|/avgdl))`

with IDF(q) = ln(1 + (N − n + 0.5)/(n + 0.5)), where N is the number of documents, n the number containing q, f the term frequency in d, |d| the document length, avgdl the average length, and typical constants k1 = 1.2, b = 0.75.

Setup: N = 1,000 documents, the term "refund" appears in n = 50 of them, avgdl = 250 tokens. IDF = ln(1 + (1000 − 50 + 0.5)/(50 + 0.5)) = ln(1 + 950.5/50.5) = ln(19.822) = **2.987**. Rare terms score higher: if "refund" appeared in only 5 documents, IDF would be ln(1 + 995.5/5.5) = ln(181.9) = 5.204.

| Document | f ("refund") | Length | TF component | BM25 score |
|---|---|---|---|---|
| d1 | 3 | 200 tokens | 1.642 | 2.987 × 1.642 = **4.904** |
| d2 | 1 | 400 tokens | 0.803 | 2.987 × 0.803 = **2.398** |
| d3 | 3 | 100 tokens | 1.803 | 2.987 × 1.803 = **5.386** |

Check d1's TF component: 3×2.2 / (3 + 1.2×(0.25 + 0.75×200/250)) = 6.6 / (3 + 1.2×0.85) = 6.6/4.02 = 1.642. Two lessons: term frequency *saturates* — tripling f from 1 to 3 roughly doubles the score rather than tripling it, so keyword stuffing has diminishing returns; and length normalization matters — d3 beats d1 with the same term count purely because it is shorter. That is why exact IDs and rare terms dominate BM25, and why dense retrieval is needed for paraphrases BM25 cannot see. Full treatment in Lessons [22-bm25](../../lessons/22-bm25/README.md) and [23-hybrid](../../lessons/23-hybrid/README.md).
![BM25 step by step: IDF 2.987, d1 scores 4.904, d2 scores 2.398, d3 scores 5.386; term frequency saturates and length is normalized.](../diagrams/mermaid/foundations-04-retrieval-part-2-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["N = 1,000 docs, refund in n = 50<br/>avgdl = 250 tokens, k1 = 1.2, b = 0.75"] --> B["IDF = ln(1 + 950.5/50.5)<br/>= ln(19.822) = 2.987"]
    B --> C["d1: f = 3, length 200<br/>TF 1.642, score 4.904"]
    B --> D["d2: f = 1, length 400<br/>TF 0.803, score 2.398"]
    B --> E["d3: f = 3, length 100<br/>TF 1.803, score 5.386"]
    C --> F["Term frequency saturates:<br/>tripling f doubles the score"]
    E --> G["Length normalization: d3 beats d1<br/>same term count, shorter doc"]
    F --> H["Exact IDs and rare terms dominate BM25<br/>dense retrieval is needed for paraphrases"]
    G --> H
```
</details>

*Figure 2: BM25 step by step: IDF 2.987, d1 scores 4.904, d2 scores 2.398, d3 scores 5.386; term frequency saturates and length is normalized.*


### Worked example: reciprocal rank fusion (RRF), k = 60

RRF merges rankings without needing comparable scores: `RRF(d) = Σ 1/(k + rank(d))`. Two rankings of the same four documents:

| Doc | BM25 rank | Dense rank | RRF (k = 60) |
|---|---|---|---|
| A | 1 | 5 | 1/61 + 1/65 = 0.01639 + 0.01538 = **0.03178** |
| B | 2 | 3 | 1/62 + 1/63 = 0.01613 + 0.01587 = **0.03200** |
| C | 4 | 1 | 1/64 + 1/61 = 0.01563 + 0.01639 = **0.03202** |
| D | 3 | 2 | 1/63 + 1/62 = 0.01587 + 0.01613 = **0.03200** |

Fused order: C (0.03202) > B = D (0.03200) > A (0.03178). Note how flat the scores are — RRF deliberately compresses rank differences, so the constant k controls how much a single good rank matters: smaller k (e.g. 10) rewards top ranks more aggressively; k = 60 is the common default because it is forgiving when the two rankers disagree. If B and D tie, break the tie by the dense rank, by recency, or deterministically by document ID — but decide the rule in advance and write it down, because a silent tie-break is a source of flaky evals.

```python
def rrf_score(ranks, k=60):
    return sum(1 / (k + r) for r in ranks)

print(round(rrf_score([4, 1]), 5))  # 0.03202 -- doc C wins
print(round(rrf_score([2, 3]), 5))  # 0.032
```

![RAG pipeline](../diagrams/rag-pipeline.svg)
*Figure: the RAG pipeline — ingest once, retrieve every query; filters apply before the model sees anything.*

---

← [Previous: Part 1](04-retrieval.md) · [Foundations index](README.md) · [Next: Part 3](04-retrieval-part-3.md) →
