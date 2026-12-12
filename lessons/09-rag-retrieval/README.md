# Embeddings, retrieval and RAG

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/09-rag-retrieval/notebook.ipynb)

[中文讲义](README.zh-CN.md) · [Previous lesson](../08-context-engineering/) · [Course home](../../README.md) · [Next lesson](../10-memory/)

**Level:** Core · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/04-retrieval.md)

![RAG pipeline](../../docs/diagrams/rag-pipeline.svg)
*Figure: the RAG pipeline — ingest once, retrieve every query; filters apply before the model sees anything.*

## 1. Learn the foundations

Retrieval-augmented generation finds relevant external evidence and presents it to the model. Sparse search matches terms; dense search compares vector embeddings; hybrid search combines both. Cosine similarity is dot(a,b)/(||a|| ||b||), undefined for a zero vector. Retrieval has its own metrics: recall@k, precision@k, MRR. Generation correctness and citation grounding are separate. Chunking, filtering and reranking can matter more than changing the embedding model.

Figure: retrieval feeds generation — the query is embedded, candidates are reranked, and only packed evidence reaches the model.

![Embeddings, retrieval and RAG — diagram](../../docs/diagrams/mermaid/09-rag-retrieval.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Query"] --> B["Embed query"]
    B --> C["Retrieve top k"]
    C --> D["Rerank"]
    D --> E["Pack evidence"]
    E --> F["Generate answer"]
    F --> G["Cite sources"]
```
</details>

## 2. Walk through a concrete example

Implement exact cosine ranking over tiny fixed vectors, avoiding vector-database dependencies. A document ID remains attached to each score so the generation layer can cite it. This lab uses synthetic embeddings to isolate the algorithm. Later replace vectors with a real embedding provider and compare with BM25.

Figure: embed the query, score each document by cosine similarity, reject zero vectors and dimension mismatches, rank by score with ties broken by id, and keep the doc id attached for citations.

![search: cosine ranking step by step — diagram](../../docs/diagrams/mermaid/09-rag-retrieval-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["search query, documents, k"] --> B["Embed query"]
    B --> C["For each doc id: cosine"]
    C --> D["cosine = dot over norms"]
    D --> E["Zero vector or dim mismatch?"]
    E -->|"yes"| F["Reject"]
    E -->|"no"| G["Rank by score desc, tie by id"]
    G --> H["Return top k ids"]
    H --> I["Doc id stays attached for citations"]
```
</details>

## 3. Read and run the example

The reference implementation is in [solution.py](solution.py). Read it line by line and predict the output for the examples in [test_lab.py](test_lab.py) before running them.

```bash
# From the repository root
python -m unittest discover -s lessons/09-rag-retrieval -p 'test_lab.py' -v
```

## 4. Hands-on lab

Implement search(query, documents, k), where documents maps ID to vectors. Rank by descending cosine, break ties by ID, reject zero vectors and dimension mismatch, return IDs.

1. Open [exercise.py](exercise.py). Implement the contract without copying the reference solution.
2. Run the same acceptance tests against your work:

```bash
python scripts/check.py 09-rag-retrieval --exercise
```

3. Add at least two negative or boundary cases to the tests. Compare your approach with the reference only after attempting the lab.

## 5. Stretch assignment

Implement recall@k for ten labeled queries; compare sparse keyword ranking with dense vectors and reciprocal rank fusion.

## 6. Check your understanding

- Explain the core mechanism without using a framework name. Draw the input, state, output and failure path.
- Which assumption does this toy implementation make that would break at production scale?
- How would you measure correctness, latency and failure recovery? Give one concrete test case for each.

## 7. Further study (primary references where possible)

- [RAG paper](https://arxiv.org/abs/2005.11401)
- [Sentence Transformers semantic search](https://www.sbert.net/examples/sentence_transformer/applications/semantic-search/README.html)
- [Faiss](https://github.com/facebookresearch/faiss)

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Advanced engineering analysis

Exact dense search over N d-dimensional vectors costs O(Nd) for scoring plus O(N log N) for full sorting; top-k heaps reduce ranking cost to O(N log k). ANN reduces typical query work at a recall and index-maintenance cost.

## Run it

Two ways to run this lesson: locally with `python scripts/check.py 09-rag-retrieval` from the repository root, or click the **Open in Colab** badge at the top to run the interactive notebook in your browser — no setup needed. The notebook compares BM25, dense and RRF retrieval scores for the top-5 documents side by side.
