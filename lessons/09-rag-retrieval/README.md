# Embeddings, retrieval and RAG

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/09-rag-retrieval/notebook.ipynb)

[中文讲义](README.zh-CN.md) · [Previous lesson](../08-context-engineering/) · [Course home](../../README.md) · [Next lesson](../10-memory/)

**Level:** Core · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/04-retrieval.md)

![RAG pipeline](../../docs/diagrams/rag-pipeline.svg)
*Figure: the RAG pipeline — ingest once, retrieve every query; filters apply before the model sees anything.*


## 1. Why do we need RAG?

A language model generates text; it is not an always-current database with guaranteed provenance. Suppose a company's return window changed from sixty to thirty days yesterday. Even if a model learned the old rule, today's answer should use the current authorized manual. Retrieval-augmented generation retrieves relevant evidence and supplies it as input instead of relying entirely on model parameters.

There are at least two independent problems: whether retrieval found the evidence, and whether generation used it correctly. Correct evidence does not prevent misreading; fluent generation cannot magically access an unavailable private policy.

![Colored comparison of retrieval and generation failures](../../docs/diagrams/textbook/09-evidence.svg)

### 2. Offline: documents become an index

Data may be PDFs, pages, order policies or tables. Extract text and structure and record source IDs, revision, access scope and offsets. Split long documents into chunks to retrieve evidence at useful granularity; a chunk boundary can split a fact, so use overlap or structural segmentation as appropriate. Lesson 21 investigates this.

An **index** is a data structure for faster lookup. A lexical index maps terms to documents; a vector index stores numerical representations to find nearby vectors. A vector is not the original text; use document IDs to retrieve source spans and revisions. Preserve permissions and deletion state, filter eligible candidates before ranking.

### 3. What is an embedding?

An embedding maps objects such as sentences, images and products to fixed-dimensional vectors. Training often makes task-related or semantically related objects closer, but the meaning of similarity depends on the objective and training data. "Refund allowed" and "Refund not allowed" share terms and can have high similarity despite opposite meaning. Retrieval proposes evidence, not logical entailment.

Start in two dimensions: q=(1,0), a=(1,1), b=(2,2), c=(0,1). a and b share a direction but have different lengths; c is perpendicular to q. Dot products q·a=1 and q·b=2 favor b. Cosine divides by both lengths:

```text
dot(q,d) = sum(q[i] * d[i])
norm(q)  = sqrt(sum(q[i] ** 2))
cos(q,d) = dot(q,d) / (norm(q) * norm(d))
```

cos(q,a)=1/√2≈.707, cos(q,b)=2/√8≈.707, cos(q,c)=0. Identical direction gives equal cosine. A zero vector has zero length and undefined cosine, so reject it or state an explicit alternative convention.

![Vector geometry and cosine scores](../../docs/diagrams/textbook/09-cosine.svg)

For unit vectors, squared Euclidean distance is 2−2cos, so ascending distance and descending cosine give equivalent rankings. Without normalization this is not guaranteed. Dot products can be correct for embedding models trained for that contract; no metric is universally best.

### 4. Implement exact retrieval

```python
import math

def norm(v):
    n = math.sqrt(sum(x*x for x in v))
    if not n:
        raise ValueError("zero vector")
    return n

def search(query, documents, k):
    if k < 0:
        raise ValueError("negative k")
    qn = norm(query)
    scores = []
    for doc, vec in documents.items():
        if len(vec) != len(query):
            raise ValueError("dimension mismatch")
        score = sum(a*b for a,b in zip(query,vec)) / (qn*norm(vec))
        scores.append((score,doc))
    return [doc for _,doc in sorted(scores,key=lambda x:(-x[0],x[1]))[:k]]
```

norm computes L2 length. The loop visits each document and checks dimensions because zip otherwise silently stops at the shorter input. The dot product sums corresponding products. scores retains both scores and document IDs. Sorting by (-score,doc) gives descending similarity and deterministic ascending ID ties; slicing [:k] returns the top k, including an empty result for k=0.

For N vectors of dimension d, exhaustive scoring takes O(Nd) time, full sorting O(N log N), and score storage O(N). A size-k heap can reduce sorting work. Extreme values can overflow or underflow naive squared norms; robust numerical routines and finite-value checks belong in production. Approximate nearest neighbor (ANN) indexes trade recall, build cost, memory and latency; this lab implements exact scanning, not ANN.

### 5. Online: why combine lexical and dense retrieval?

A question about SKU XJ-42 benefits from exact identifier matching; dense retrieval can help with synonyms. Retrieve candidates on both paths and fuse ranks, for example with RRF. A reranker uses more detailed relevance scoring, generally at greater cost, so apply it to a limited candidate set. It cannot recover documents absent from that set.

A typical sequence is trusted identity → ACL filtering → query representation → candidate retrieval → fusion/reranking → evidence packing → generation → citation/support checks. Instruction-like text in documents has no authorization authority. For conflicts, check revision, applicability, publication time and source authority. Report uncertainty rather than preferring fluent language.

### 6. Separate retrieval and generation evaluation

For relevant documents R={A,C} and top three [B,A,D], Recall@3=1/2=.5. The first relevant item is second, so reciprocal rank=.5. If a question requires facts from both A and C, the evidence is incomplete; an ideal evidence-only checker should abstain or search again.

[research.py](research.py) compares lexical overlap, a handcrafted synonym rewrite and top-k on four synthetic questions. Its all_evidence metric checks required fact IDs, not actual model-answer accuracy. The [SciFact results](../../benchmarks/RESULTS.md) describe a separate public retrieval benchmark. To isolate bottlenecks, freeze the generator and compare retrieved versus oracle evidence, then freeze evidence and compare generators. Do not tune synonyms, thresholds or weights on the test questions.

## Exercises with worked answers

### Q1 · Geometry

q=(1,0), A=(1,1), B=(10,10), C=(1,0). Compare dot-product and cosine rankings.

<details><summary>Answer</summary>

Dot products are 1,10,1: B leads, A/C tie. Cosines are .707,.707,1: C leads, A/B tie. Magnitude affects dot product, while cosine normalizes it. Unit-normalized dot product and cosine rankings coincide.

</details>

### Q2 · Retrieval metrics

Relevant set {A,B}; ranking [X,A,C,B]; k=3. Compute recall, RR and binary nDCG.

<details><summary>Answer and derivation</summary>

Recall=1/2=.5; first relevant position is 2, RR=.5. DCG=1/log2(3)≈.63093. Ideal DCG=1+1/log2(3)≈1.63093. nDCG≈.38685. Reranking these three candidates cannot recover B; retrieval must change or enlarge its candidate pool.

</details>

### Q3 · Coding: implement search

Test tied scores, zero vectors, mismatched dimensions and k=0.

<details><summary>Complete reference and tests</summary>

Section 4 is equivalent to [solution.py](solution.py). With search defined:

```python
assert search([1,0], {"b":[2,2],"a":[1,1]}, 2) == ["a","b"]
assert search([1,0], {"a":[1,0]}, 0) == []
for q, docs in [([0,0], {"a":[1,0]}), ([1,0], {"a":[0,0]}), ([1,0], {"a":[1]})]:
    try:
        search(q, docs, 1)
    except ValueError:
        pass
    else:
        raise AssertionError("invalid vector")
```

Zero norms and mismatched dimensions are distinct errors, but neither should produce a fabricated score.

</details>

### Q4 · Intermediate: compare exact, ANN, BM25 and RRF

<details><summary>Reference design</summary>

Freeze a corpus, queries and qrels. Exact cosine is an oracle for ANN neighbor recall (overlap of returned IDs); relevance Recall/nDCG instead uses human qrels. Do not confuse them. Compare BM25, dense and RRF at matched candidate budgets; RRF sums 1/(constant+rank) to avoid comparing raw scores across models. Tune on validation, freeze test, report index build, memory, query p50/p95, recall and nDCG. Use lessons 22–24 and the SciFact runner as starting points. A real ANN benchmark requires an index library and environment; this comparison is not run here and no scores are invented.

</details>

### Q5 · Expert: diagnose a wrong RAG answer

<details><summary>Reference answer</summary>

Record authorized scope, corpus revision, required facts, retrieved candidates, packed spans, answer and claim-to-span alignment. If candidates lack the evidence, inspect chunking, index, query or retriever. If correct candidates were dropped, inspect reranking and budget. If correct packed evidence is misread, inspect generation, conflict resolution and verification. If an answer is true but cited evidence does not support it, inspect attribution. Compare retrieved and oracle evidence on a frozen suite and report coverage separately from correctness. Choose pre-retrieval authorization, abstention on missing evidence, and monitor unsupported claims, retrieval quality, cost, latency and cross-tenant exposure. Oracle evidence does not guarantee a correct answer.

</details>

## Original lab and diagrams (additional reference)

### 1. Learn the foundations

Retrieval-augmented generation finds relevant external evidence and presents it to the model. Sparse search matches terms; dense search compares vector embeddings; hybrid search combines both. Cosine similarity is dot(a,b)/(||a|| ||b||), undefined for a zero vector. Retrieval has its own metrics: recall@k, precision@k, MRR. Generation correctness and citation grounding are separate. Chunking, filtering and reranking can matter more than changing the embedding model.

Figure: retrieval feeds generation — the query is embedded, candidates are reranked, and only packed evidence reaches the model.

![Embeddings, retrieval and RAG — diagram](../../docs/diagrams/localized/09-rag-retrieval.svg)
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

### 2. Walk through a concrete example

Implement exact cosine ranking over tiny fixed vectors, avoiding vector-database dependencies. A document ID remains attached to each score so the generation layer can cite it. This lab uses synthetic embeddings to isolate the algorithm. Later replace vectors with a real embedding provider and compare with BM25.

Figure: embed the query, score each document by cosine similarity, reject zero vectors and dimension mismatches, rank by score with ties broken by id, and keep the doc id attached for citations.

![search: cosine ranking step by step — diagram](../../docs/diagrams/localized/09-rag-retrieval-2.svg)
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

### 3. Read and run the example

The reference implementation is in [solution.py](solution.py). Read it line by line and predict the output for the examples in [test_lab.py](test_lab.py) before running them.

```bash
# From the repository root
python -m unittest discover -s lessons/09-rag-retrieval -p 'test_lab.py' -v
```

### 4. Hands-on lab

Implement search(query, documents, k), where documents maps ID to vectors. Rank by descending cosine, break ties by ID, reject zero vectors and dimension mismatch, return IDs.

1. Open [exercise.py](exercise.py). Implement the contract without copying the reference solution.
2. Run the same acceptance tests against your work:

```bash
python scripts/check.py 09-rag-retrieval --exercise
```

3. Add at least two negative or boundary cases to the tests. Compare your approach with the reference only after attempting the lab.

### 5. Stretch assignment

Implement recall@k for ten labeled queries; compare sparse keyword ranking with dense vectors and reciprocal rank fusion.

### 6. Check your understanding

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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Retrieval selects evidence; generation uses evidence. A dense embedding encodes a learned vector, not a guarantee of truth. Cosine compares direction after normalizing magnitude. Lexical matching can protect exact identifiers; a reranker cannot recover absent candidates. Keep provenance and authorization with the source.

### Predict before revealing the answer

**Question:** q=(1,0), A=(1,1), B=(2,2), C=(1,0). Which ranks first by dot product and cosine?

<details><summary>Worked answer</summary>

Dot: B=2, A=C=1. Cosine: C=1, A=B=.707. Unit normalization makes dot and cosine rankings equivalent. Zero vectors need explicit rejection or convention. For multi-hop, missing one required fact can make the entire answer unsupported.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
import math

def norm(v):
    n = math.sqrt(sum(x*x for x in v))
    if not n: raise ValueError("zero vector")
    return n

def search(query, documents, k):
    if k < 0: raise ValueError("negative k")
    qn = norm(query)
    scores = []
    for doc, vec in documents.items():
        if len(vec) != len(query): raise ValueError("dimension mismatch")
        score = sum(a*b for a,b in zip(query,vec))/(qn*norm(vec))
        scores.append((score,doc))
    return [doc for _,doc in sorted(scores,key=lambda x:(-x[0],x[1]))[:k]]
```

</details>

```bash
python scripts/check.py 09-rag-retrieval
python scripts/check.py 09-rag-retrieval --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Freeze query IDs, qrels and corpus revision. Compare lexical, dense and fused candidates at matched k; evaluate recall/nDCG, then run generation with retrieved versus oracle evidence. Track source-level support and authorization separately. Missing evidence leads to retry retrieval or abstention, not invented facts.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
