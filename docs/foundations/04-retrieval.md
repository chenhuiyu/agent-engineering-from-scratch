# Retrieval, embeddings, RAG and memory foundations

[中文讲义](04-retrieval.zh-CN.md)

> New to the prerequisites? Start with the plain-language companion page: [Retrieval basics](../basics/retrieval-basics.md). It explains vectors, embeddings, and similarity with no assumed background, then points back here.

## What this is and why it matters

Retrieval is how an agent answers from *your* documents instead of from what the model memorized during training. You store documents, turn the user's question into a search, pull back the most relevant passages, and hand them to the model as evidence. That pattern — retrieve, then generate from the evidence — is called RAG (retrieval-augmented generation). Memory is retrieval stretched across time: facts the agent remembers from earlier sessions, fetched the same way.

Why this matters for you: an ungrounded model invents plausible-sounding facts, and no amount of prompt engineering fixes that — the knowledge simply is not in the weights, or it is out of date. Retrieval fixes it by putting the facts in the context window. But retrieval can also fail quietly: it returns the wrong passage, returns a passage from another tenant, or returns nothing useful while the model answers confidently anyway. This chapter gives you the arithmetic to measure retrieval quality, so you can tell the difference between "the model is wrong" and "the retriever gave it the wrong evidence".

## Before the jargon: vectors, embeddings, similarity

**What is a vector?** A vector is a list of numbers, like `[0.8, 0.6, 0.0]`. You can picture a 2-number vector as an arrow on a flat page (direction + length); a 3-number vector as an arrow in a room. Embedding vectors have hundreds or thousands of numbers, so you cannot picture them — but the arithmetic is the same: compare directions, compare lengths.

**What is an embedding?** An embedding is a vector that represents a piece of text (or an image, or audio) as numbers, produced by a model trained so that similar meanings land near each other. "How do I reset my password?" and "I forgot my login credentials" should embed close together even though they share almost no words; "How do I reset my password?" and "How do I reset my tent?" should land further apart. Two warnings: embeddings from different models live in different spaces — same dimension does not mean compatible — and an embedding is not a reversible copy of the text, but it can still leak information, so treat stored embeddings as sensitive data.

**What does similarity mean?** Similarity is a number that says how close two vectors are. The usual one is *cosine similarity*: the cosine of the angle between two arrows. Same direction → 1; perpendicular (unrelated) → 0; opposite → −1. If both vectors are normalized to length 1, cosine similarity is just the dot product. The worked example below does the arithmetic by hand, because every ranking decision in this chapter is one of these calculations repeated thousands of times.

## Similarity

A dense embedding represents a text or other object as a vector. Cosine similarity measures direction: `a·b/(||a|| ||b||)`. For normalized vectors, dot product equals cosine. Euclidean distance on normalized vectors is monotonically related to cosine. A zero vector has undefined cosine. A vector is not inherently private or a reversible text representation; embeddings can still reveal information and must be protected.

Example: query `[1,0]`, documents `[1,1]` and `[0,1]`. The respective cosine scores are approximately 0.707 and 0.0. These synthetic vectors are for arithmetic practice, not evidence of semantic quality.

### Worked example: cosine similarity in three dimensions

Query q = `[0.6, 0.8, 0]`, document d1 = `[0.8, 0.6, 0]`, document d2 = `[1, 0, 0]`. All three have length 1 (0.6² + 0.8² = 1), so cosine equals dot product:

- cos(q, d1) = 0.6×0.8 + 0.8×0.6 + 0×0 = 0.48 + 0.48 = **0.96**
- cos(q, d2) = 0.6×1 + 0.8×0 + 0×0 = **0.60**

d1 ranks above d2. Now a non-normalized case, to show why normalization matters: document d3 = `[8, 6, 0]` points in exactly the same direction as d1, but its length is 10. Its dot product with q is 0.6×8 + 0.8×6 = 9.6 — ten times larger than d1's — yet cos(q, d3) = 9.6 / (1 × 10) = **0.96**, identical to d1. Raw dot product rewards long vectors; cosine does not. If your index stores unnormalized vectors and you rank by dot product, long documents win for free. Normalize at index time, or rank by cosine explicitly.

```python
import math

def dot(a, b):
    return sum(x * y for x, y in zip(a, b))

def norm(a):
    return math.sqrt(sum(x * x for x in a))

def cosine(a, b):
    na, nb = norm(a), norm(b)
    if na == 0 or nb == 0:
        raise ValueError("cosine is undefined for a zero vector")
    return dot(a, b) / (na * nb)

print(round(cosine([0.6, 0.8, 0], [0.8, 0.6, 0]), 3))  # 0.96
print(round(cosine([0.6, 0.8, 0], [8, 6, 0]), 3))      # 0.96
print(round(cosine([1, 0], [1, 1]), 3))                # 0.707
```

## Retrieval pipeline

Ingestion → chunking → embedding/indexing → query → candidates → filtering/reranking → prompt packing → grounded answer. Keep source IDs and metadata attached throughout. Sparse methods such as BM25 reward exact terms and term rarity; dense methods can match paraphrases. Hybrid methods combine rankings. Reciprocal rank fusion uses `sum_r 1/(k + rank_r(d))` with a configurable constant k. Cross-encoder reranking can improve relevance but adds latency.

```mermaid
flowchart LR
    A["Documents"] --> B["Chunk + embed + index"]
    C["User query"] --> D["Retrieve candidates: BM25 + dense"]
    D --> E["Filter by tenant / ACL"]
    E --> F["Rerank top candidates"]
    F --> G["Pack evidence into prompt"]
    G --> H["Model answers with citations"]
```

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
