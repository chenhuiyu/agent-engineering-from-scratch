# Retrieval, embeddings, RAG and memory foundations

[中文讲义](04-retrieval.zh-CN.md)

## Similarity

A dense embedding represents a text or other object as a vector. Cosine similarity measures direction: `a·b/(||a|| ||b||)`. For normalized vectors, dot product equals cosine. Euclidean distance on normalized vectors is monotonically related to cosine. A zero vector has undefined cosine. A vector is not inherently private or a reversible text representation; embeddings can still reveal information and must be protected.

Example: query `[1,0]`, documents `[1,1]` and `[0,1]`. The respective cosine scores are approximately 0.707 and 0.0. These synthetic vectors are for arithmetic practice, not evidence of semantic quality.

## Retrieval pipeline

Ingestion → chunking → embedding/indexing → query → candidates → filtering/reranking → prompt packing → grounded answer. Keep source IDs and metadata attached throughout. Sparse methods such as BM25 reward exact terms and term rarity; dense methods can match paraphrases. Hybrid methods combine rankings. Reciprocal rank fusion uses `sum_r 1/(k + rank_r(d))` with a configurable constant k. Cross-encoder reranking can improve relevance but adds latency.

## Evaluation metrics

- Recall@k: number of relevant documents in the top k divided by total labeled relevant documents.
- Precision@k: relevant retrieved documents divided by k (define handling of shorter result sets).
- MRR: mean reciprocal rank of the first relevant hit, zero for no hit.

Example: relevant docs A and C; retrieved order B,A,D. Recall@3 = 1/2; precision@3 = 1/3; reciprocal rank = 1/2. Retrieval success does not guarantee answer success. Measure grounded answer correctness, citation support and abstention separately.

## Chunking and filtering

Small chunks can improve precision but lose local context. Large chunks preserve context but consume more tokens and may dilute relevance. Overlap reduces boundary loss but creates duplicates. Test chunk sizes on representative queries. Apply tenant and document access filters before returning content to the model. Do not depend on prompts to keep private retrieval results secret.

## Memory design

Working context is temporary. Session state can be replayed. Durable memory is selectively written and fetched across sessions. Store user/tenant scope, source, timestamp, confidence or verification status, and expiry when appropriate. Support correction and deletion. Use explicit update rules to resolve contradictions. A request to forget should affect future retrieval and relevant storage, not just the next prompt.

Example schema: `(tenant_id, user_id, key, value, source_id, updated_at, expires_at)`. Index by scope and key for direct lookup. Semantic search is optional and serves a different access pattern. Avoid copying untrusted instructions from documents into durable behavior rules.

## Practice

Construct 20 short fictional policy documents and label ten queries. Compare a keyword baseline and synthetic vector search; report retrieval metrics with the query count. Then create conflicting memory facts and test update, deletion, expiry and cross-user isolation. Explain how a memory failure could appear as a retrieval error or as a generation error.

Read the [RAG paper](https://arxiv.org/abs/2005.11401), [Sentence Transformers](https://www.sbert.net/), and [Awesome LLM Memory](https://github.com/chenhuiyu/awesome-llm-memory).
