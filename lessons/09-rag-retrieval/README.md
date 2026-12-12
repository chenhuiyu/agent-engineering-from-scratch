# Embeddings, retrieval and RAG

<!-- landing-page -->
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/09-rag-retrieval/notebook.ipynb)

[中文讲义](README.zh-CN.md) · [Previous lesson](../08-context-engineering/) · [Course home](../../README.md) · [Next lesson](../10-memory/)

**Level:** Core · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/04-retrieval.md)

## Read the full chapter

Start here: **[Textbook: RAG — find evidence before asking the model to answer](TEXTBOOK.md)** — the complete book-style chapter. It starts from a question whose answer went stale, separates retrieval failure from generation failure, walks through one complete retrieval run, explains what an embedding is, and builds exact cosine retrieval from scratch.

Then it shows how one synonym changes everything in a research experiment, measures retrieval with recall, rank and discounted gain, explains why lexical and dense retrieval belong together, catalogues everything that can go wrong and five common misunderstandings, and ends with worked exercises and full solutions. ([中文完整教材](TEXTBOOK.zh-CN.md))

After this lesson you will be able to build a small exact retriever, judge whether its evidence is good enough, and say where a wrong RAG answer broke down — see Done when below.

![RAG pipeline](../../docs/diagrams/rag-pipeline.svg)
*Figure: the RAG pipeline — ingest once, retrieve every query; filters apply before the model sees anything.*

## Hands-on lab

Implement `search(query, documents, k)` in [exercise.py](exercise.py). `documents` maps a document ID to its embedding vector.

- Return the top-k document IDs ranked by descending cosine similarity, with ties broken by ascending ID.
- Raise `ValueError` for a negative `k`, a zero query or document vector, or a dimension mismatch.
- `k=0` returns an empty list.

Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py) first, write down the inputs, outputs, invariants and error paths, and implement the contract without copying the reference solution.

```bash
# From the repository root — run the reference checks
python scripts/check.py 09-rag-retrieval
# Check your implementation against the acceptance tests
python scripts/check.py 09-rag-retrieval --exercise
```

Or click the **Open in Colab** badge above to run the interactive notebook in your browser — no setup needed. The notebook compares BM25, dense and RRF retrieval scores for the top-5 documents side by side.

After finishing, compare with [solution.py](solution.py) and explain why each branch exists.

Then run the research experiment in [research.py](research.py): it compares lexical overlap, a handcrafted synonym rewrite and top-k on four synthetic questions, and reports whether all required facts were retrieved. Its all_evidence metric checks fact coverage, not answer accuracy — the textbook shows how to freeze the generator and the evidence separately to find the real bottleneck.

**Stretch:** implement recall@k for ten labeled queries; compare sparse keyword ranking with dense vectors and reciprocal rank fusion. Then extend the comparison with BM25, a reranker and an ANN index, and evaluate on a held-out labeled set. Add at least two negative or boundary cases to the tests.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Links

- **Textbook:** [English](TEXTBOOK.md) · [中文](TEXTBOOK.zh-CN.md)
- **Lab:** [Exercise](exercise.py) · [Solution](solution.py) · [Tests](test_lab.py) · [Research code](research.py)
- **More:** [Deep dive](DEEP_DIVE.md) · [Core notebook](notebook.ipynb) · [Research notebook](research.ipynb) · [Foundation reading](../../docs/foundations/04-retrieval.md)
- **Further reading:** [RAG paper](https://arxiv.org/abs/2005.11401) · [Sentence Transformers semantic search](https://www.sbert.net/examples/sentence_transformer/applications/semantic-search/README.html) · [Faiss](https://github.com/facebookresearch/faiss)
