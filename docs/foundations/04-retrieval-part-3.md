# Retrieval, embeddings, RAG and memory foundations (Part 3 of 3)

[中文讲义](04-retrieval-part-3.zh-CN.md)

Part 3 of 3. [← Part 2](04-retrieval-part-2.md) · [Foundations index](README.md)

## Evaluation metrics

- Recall@k: number of relevant documents in the top k divided by total labeled relevant documents.
- Precision@k: relevant retrieved documents divided by k (define handling of shorter result sets).
- MRR: mean reciprocal rank of the first relevant hit, zero for no hit.

Example: relevant docs A and C; retrieved order B,A,D. Recall@3 = 1/2; precision@3 = 1/3; reciprocal rank = 1/2. Retrieval success does not guarantee answer success. Measure grounded answer correctness, citation support and abstention separately.

### Worked example: recall, precision, MRR, nDCG on a 10-document labeled set

Ten documents d1–d10. Human labels say the relevant set for the query is {d2, d5, d7, d9} — four relevant documents. The system returns, in order, the top 5: **[d1, d2, d5, d3, d7]**.

- **Recall@5** = relevant retrieved / total relevant = 3/4 = **0.75**. One relevant document (d9) was missed entirely.
- **Precision@5** = relevant retrieved / 5 = 3/5 = **0.60**.
- **MRR** (single query) = 1 / rank of first relevant = 1/2 = **0.50**. MRR only cares about the first hit; it says nothing about d9.
- **nDCG@5**: gains are 1 for relevant, 0 otherwise, discounted by log₂(rank + 1). DCG = 0/log₂2 + 1/log₂3 + 1/log₂4 + 0/log₂5 + 1/log₂6 = 0 + 0.631 + 0.500 + 0 + 0.387 = **1.518**. Ideal ordering would be [d2, d5, d7, d9, …]: IDCG = 1/log₂2 + 1/log₂3 + 1/log₂4 + 1/log₂5 = 1 + 0.631 + 0.500 + 0.431 = **2.562**. nDCG@5 = 1.518/2.562 = **0.593**.

Read the four numbers together: recall says "we found 3 of 4", precision says "40% of what we showed was irrelevant", MRR says "the first good hit was second", nDCG says "and the ranking is mediocre overall, 0.59 of ideal". No single metric tells the story. And none of them measures whether the final *answer* was right — a system can retrieve perfectly and still generate an unsupported claim. Measure grounded answer correctness, citation support, and abstention rate separately, on the same labeled queries. Lesson [24-retrieval-metrics](../../lessons/24-retrieval-metrics/README.md) goes deeper, including how many labeled queries you need before a 0.05 metric difference means anything.
![the metrics worked example: recall@5 0.75, precision@5 0.60, MRR 0.50, nDCG@5 0.593 — no single metric tells the story.](../diagrams/mermaid/foundations-04-retrieval-part-3-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Relevant set: d2, d5, d7, d9<br/>Retrieved top 5: d1, d2, d5, d3, d7"] --> B["Recall@5 = 3/4 = 0.75<br/>d9 was missed entirely"]
    A --> C["Precision@5 = 3/5 = 0.60<br/>40% of what we showed<br/>was irrelevant"]
    A --> D["MRR = 1/2 = 0.50<br/>first good hit was second"]
    A --> E["nDCG@5 = 1.518 / 2.562 = 0.593<br/>ranking is mediocre overall"]
    B --> F["No single metric tells the story<br/>and none measures whether<br/>the final answer was right"]
    C --> F
    D --> F
    E --> F
```
</details>

*Figure 1: the metrics worked example: recall@5 0.75, precision@5 0.60, MRR 0.50, nDCG@5 0.593 — no single metric tells the story.*


```python
import math

def recall_at_k(retrieved, relevant, k):
    return len(set(retrieved[:k]) & set(relevant)) / len(relevant)

def precision_at_k(retrieved, relevant, k):
    return len(set(retrieved[:k]) & set(relevant)) / k

def dcg(relevance_by_rank):
    return sum(rel / math.log2(i + 2) for i, rel in enumerate(relevance_by_rank))

retrieved = ["d1", "d2", "d5", "d3", "d7"]
relevant = {"d2", "d5", "d7", "d9"}
print(recall_at_k(retrieved, relevant, 5))     # 0.75
print(precision_at_k(retrieved, relevant, 5))  # 0.6
print(round(dcg([0, 1, 1, 0, 1]) / dcg([1, 1, 1, 1, 0]), 3))  # 0.593
```

## Chunking and filtering

Small chunks can improve precision but lose local context. Large chunks preserve context but consume more tokens and may dilute relevance. Overlap reduces boundary loss but creates duplicates. Test chunk sizes on representative queries. Apply tenant and document access filters before returning content to the model. Do not depend on prompts to keep private retrieval results secret.

### Worked example: chunk-size token budget

One 10,000-token policy document, chunked three ways. New tokens per chunk = chunk size − overlap; chunk count = 1 + ceil((10,000 − size)/(size − overlap)).

| Chunk size | Overlap | Chunks | Tokens if top-5 retrieved | Cost/query at $2/M input |
|---|---|---|---|---|
| 256 | 32 | 45 | 5 × 256 = 1,280 | $0.0026 |
| 512 | 64 | 23 | 5 × 512 = 2,560 | $0.0051 |
| 1024 | 128 | 12 | 5 × 1024 = 5,120 | $0.0102 |

Check the first row: (10,000 − 256)/224 = 43.5 → 44 steps + 1 = 45 chunks. The trade-off is visible in the last column: 1024-token chunks cost 4× the 256-token chunks per query in context tokens, and they also dilute the signal — a 40-token answer buried in a 1024-token chunk is 4% of what the model reads. But 256-token chunks risk splitting the answer across a boundary, which is why overlap exists and why chunking should follow document structure (sections, paragraphs) rather than blind character counts. Lesson [21-chunking](../../lessons/21-chunking/README.md) covers structure-aware splitting. The filtering rule is non-negotiable and independent of chunk size: tenant and ACL filters run *before* ranking, on metadata, so a document the user may not see can never score its way into the prompt. A prompt instruction ("don't show other tenants' data") is not a filter.
![chunk-size budget on a 10,000-token document: 256-token chunks cost $0.0026 per query, 1024-token chunks cost $0.0102.](../diagrams/mermaid/foundations-04-retrieval-part-3-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["One 10,000-token document<br/>chunked three ways"] --> B["256 tokens, overlap 32<br/>45 chunks, top-5 = 1,280 tokens<br/>$0.0026 per query"]
    A --> C["512 tokens, overlap 64<br/>23 chunks, top-5 = 2,560 tokens<br/>$0.0051 per query"]
    A --> D["1024 tokens, overlap 128<br/>12 chunks, top-5 = 5,120 tokens<br/>$0.0102 per query"]
    B --> E["1024-token chunks cost 4x<br/>the 256-token chunks"]
    D --> F["A 40-token answer in a 1024-token<br/>chunk is 4% of what the model reads"]
    E --> G["Chunk by document structure,<br/>not blind character counts<br/>filter by tenant BEFORE ranking"]
    F --> G
```
</details>

*Figure 2: chunk-size budget on a 10,000-token document: 256-token chunks cost $0.0026 per query, 1024-token chunks cost $0.0102.*


### Worked example: hybrid retrieval latency budget

| Stage | Latency |
|---|---|
| BM25 (inverted index) | 15 ms |
| Dense ANN search | 40 ms |
| RRF fusion | 1 ms |
| Cross-encoder rerank of top 20 | 180 ms |
| Prompt packing | 5 ms |
| **Total** | **241 ms** |
| Total without reranking | 61 ms |

The reranker is 75% of the budget. That is the decision: reranking top 20 buys relevance at 3× the retrieval latency. If your end-to-end budget is 500 ms including generation TTFT, 241 ms of retrieval leaves little room; options are reranking top 10 instead of 20 (~90 ms), using a bi-encoder reranker, or skipping reranking for queries where BM25 and dense agree on the top 3. Measure the relevance gain per millisecond on your labeled set before paying for it — Lesson [09-rag-retrieval](../../lessons/09-rag-retrieval/README.md) works through this trade-off.

![记忆系统](../diagrams/memory-system.svg)
*Figure: three memory layers — working context is temporary, session state replays, long-term facts are versioned and scoped.*

## Memory design

Working context is temporary. Session state can be replayed. Durable memory is selectively written and fetched across sessions. Store user/tenant scope, source, timestamp, confidence or verification status, and expiry when appropriate. Support correction and deletion. Use explicit update rules to resolve contradictions. A request to forget should affect future retrieval and relevant storage, not just the next prompt.

Example schema: `(tenant_id, user_id, key, value, source_id, updated_at, expires_at)`. Index by scope and key for direct lookup. Semantic search is optional and serves a different access pattern. Avoid copying untrusted instructions from documents into durable behavior rules.

Three memory types, three access patterns: *working memory* is what is in the context window right now; *episodic memory* is what happened (events, dated, per user); *semantic memory* is what is true (facts, versioned, updatable). The most common design error is treating semantic memory as append-only: the user says "I moved to Berlin" and the store now holds both "lives in Singapore" and "lives in Berlin" with no resolution rule, so retrieval returns whichever embeds closer and the agent answers with the stale fact half the time. Lesson [25-memory-versioning](../../lessons/25-memory-versioning/README.md) covers supersede-and-expire rules; Lesson [10-memory](../../lessons/10-memory/README.md) covers the overall design. Deletion must propagate: removing a fact means removing it from the store *and* from derived summaries and indexes, or a later compaction step will resurrect it from a summary that still contains it.

## Common failure modes

1. **Chunk-boundary answer loss — the answer exists but retrieval never sees it whole.**
   Symptom: recall is fine on short documents, near zero on a query whose answer spans a section break. Root cause: fixed-size chunking split the answer sentence across two chunks, neither of which scores well alone. Detect: log queries with zero relevant hits and inspect where the gold answer sits relative to chunk boundaries. Fix: structure-aware chunking with overlap, plus a "neighbor expansion" step that fetches the chunk before/after a top hit (Lesson [21-chunking](../../lessons/21-chunking/README.md)).
2. **Stale or poisoned memory retrieval — the agent confidently repeats an old or planted fact.**
   Symptom: correct retrieval, wrong answer, because memory returned a superseded or injected fact. Root cause: append-only memory with no versioning, or untrusted document text copied into durable rules. Detect: versioned memory with `superseded_by` links; test with conflicting-fact scenarios. Fix: explicit update rules (newer verified fact supersedes), expiry, and never write tool/document content into behavior rules without a human-verified source (Lessons [10-memory](../../lessons/10-memory/README.md), [25-memory-versioning](../../lessons/25-memory-versioning/README.md)).
3. **Cross-tenant leakage via retrieval — tenant B's document in tenant A's answer.**
   Symptom: an answer cites a document the user has no access to. Root cause: filters applied after ranking, or in the prompt instead of in the query. Detect: synthetic cross-tenant tests with near-duplicate documents per tenant; assert the wrong tenant's doc never appears. Fix: filter by tenant/ACL in the retrieval query itself, before scoring; test it as a security regression (Lessons [16-security](../../lessons/16-security/README.md), [30-tenant-isolation](../../lessons/30-tenant-isolation/README.md)).
4. **Reranker latency blowup — p95 triples after "just adding reranking".**
   Symptom: retrieval latency jumps from ~60 ms to ~250 ms at p95. Root cause: cross-encoder reranking is O(candidates) model calls; top-50 reranking at peak load queues. Detect: per-stage latency spans in traces (Lesson [15-observability](../../lessons/15-observability/README.md)). Fix: rerank top 10, not top 50; cache rerank scores for repeated queries; add a latency budget that skips reranking when the deadline is near.
5. **Eval leakage — retrieval metrics look great because the test set is in the index.**
   Symptom: recall@5 of 0.95 in eval, 0.6 in production. Root cause: eval queries or their gold documents were indexed, or few-shot examples came from the eval set. Detect: hold out a test corpus indexed separately; check for near-duplicate overlap between eval queries and indexed text. Fix: separate dev/test corpora, version the index with the eval set, and re-run evals whenever the index changes (Lessons [13-harness](../../lessons/13-harness/README.md), [14-evaluation](../../lessons/14-evaluation/README.md)).
6. **Embedding-space mismatch — "same dimension, zero relevance."**
   Symptom: dense retrieval returns near-random results after a model upgrade. Root cause: query embedded with model v2, documents embedded with model v1; same dimension, different space. Detect: track embedding-model version per vector; a canary query set whose expected top-1 is known. Fix: re-embed the whole corpus on model change (or dual-index during migration); never mix versions in one index.

## Practice

Construct 20 short fictional policy documents and label ten queries. Compare a keyword baseline and synthetic vector search; report retrieval metrics with the query count. Then create conflicting memory facts and test update, deletion, expiry and cross-user isolation. Explain how a memory failure could appear as a retrieval error or as a generation error.

1. Reproduce the cosine example by hand, then add a document `[0, 0, 1]` and explain why its cosine with the query is 0.
2. Recompute the BM25 table with k1 = 2.0 and b = 0.0; state in one sentence what each parameter controls.
3. Build the 10-document labeled set from the metrics example, implement recall@5, precision@5, and nDCG@5, and verify you get 0.75, 0.60, and 0.593.
4. Take the RRF table and re-run it with k = 10; report whether the fused winner changes and why.
5. Chunk a 10,000-token document at 256/512/1024 tokens and measure top-5 prompt tokens and cost; pick a size and justify it with a recall number, not a feeling.
6. Write a cross-tenant test: two tenants with near-identical documents. Prove the wrong tenant's document never reaches the prompt.
7. Create two conflicting memory facts ("lives in Singapore" vs "lives in Berlin") with timestamps; implement supersede-and-expire and show which fact retrieval returns after the update.
8. Design a reranker latency experiment: rerank top 10 vs top 20 vs none, and report relevance gain per millisecond on your labeled queries.

Read the [RAG paper](https://arxiv.org/abs/2005.11401), [Sentence Transformers](https://www.sbert.net/), and [Awesome LLM Memory](https://github.com/chenhuiyu/awesome-llm-memory).

---

← [Previous: Part 2](04-retrieval-part-2.md) · [Foundations index](README.md)
