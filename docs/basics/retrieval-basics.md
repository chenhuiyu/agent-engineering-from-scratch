# Retrieval basics: vectors, embeddings, and similarity

[中文版](retrieval-basics.zh-CN.md) · [Back to the full chapter](../foundations/04-retrieval.md)

This page is the on-ramp to [Retrieval foundations](../foundations/04-retrieval.md). No background assumed. Each concept gets one plain explanation and one tiny example.

## What is retrieval?

Looking up information before answering, instead of answering from memory. You ask a question, the system searches your documents for relevant passages, and the model answers using those passages as evidence. If the documents do not contain the answer, the honest output is "I don't know" — not a guess.
![Retrieval in one picture: search first, then answer from the passages](../diagrams/mermaid/basics-retrieval-basics-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["Question"] --> B["Search documents"]
    B --> C["Relevant passages"]
    C --> D["Model answers<br/>from the passages"]
    D --> E["No answer in docs?<br/>say I don't know"]
```
</details>


## What is a vector?

A list of numbers, like `[0.8, 0.6, 0.0]`. With two numbers you can picture it as an arrow on a page: it has a direction and a length. With three numbers, an arrow in a room. Embedding vectors have hundreds of numbers, so you cannot picture them — but the arithmetic (comparing directions and lengths) is exactly the same.

## What is an embedding?

A vector that stands for a piece of text (or an image, or audio). A model produces it, trained so that similar meanings land near each other.

- "How do I reset my password?" and "I forgot my login credentials" share almost no words, but their embeddings should be close together.
- "How do I reset my password?" and "How do I pitch a tent?" should be far apart.

Two warnings: embeddings from different models live in different spaces — the same number of dimensions does not mean they are compatible, so never mix them in one index. And an embedding is not a copy of the text, but it can still leak information about it, so protect stored embeddings like any other sensitive data.

## What does similarity mean?

A number saying how close two vectors are. The usual one is *cosine similarity*: the cosine of the angle between two arrows.

- Same direction → 1 (most similar).
- Perpendicular, unrelated → 0.
- Opposite direction → −1.

Tiny example: query `[1, 0]`, document A `[1, 1]`, document B `[0, 1]`. Cosine with A is 0.707; cosine with B is 0.0. So A is more similar to the query than B is — the query points along the x-axis, and A partly points that way while B points straight up.

## What is the dot product?

Multiply the matching numbers and add: `[0.6, 0.8] · [0.8, 0.6]` = 0.6×0.8 + 0.8×0.6 = 0.96. If both vectors have length 1, the dot product *is* the cosine similarity. If they do not, the dot product also rewards long vectors — a long document can outscore a short relevant one purely by being long. That is why vectors are usually normalized to length 1 before comparison.

## What is BM25?

A keyword scoring method. It rewards documents that contain the query words, rewards rare words more than common ones, and corrects for document length so long documents do not win automatically. It is excellent for exact terms — order IDs, product names, error codes — and blind to paraphrases: it cannot know that "forgot my login" and "reset my password" are related. That is the gap dense retrieval fills.

## What is dense retrieval?

Searching by embedding similarity instead of by keywords. The query is embedded, every document chunk is embedded, and the nearest vectors win. It catches paraphrases BM25 misses, but it can miss rare exact terms (a part number that embeds near nothing in particular). Most production systems use both — that combination is called hybrid retrieval.
![BM25 vs dense retrieval: exact terms vs paraphrases](../diagrams/mermaid/basics-retrieval-basics-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TB
    subgraph BM25["BM25: keywords"]
        B1["Great for exact terms<br/>order IDs, error codes"]
        B2["Blind to paraphrases"]
    end
    subgraph Dense["Dense: embeddings"]
        D1["Catches paraphrases<br/>forgot login = reset password"]
        D2["Can miss rare exact terms"]
    end
    H["Most systems use both<br/>that is hybrid retrieval"]
```
</details>


## What is RAG?

Retrieval-augmented generation: retrieve relevant passages, then generate the answer *from those passages*. The pipeline is: documents → chunks → embeddings → search → filter → rerank → pack evidence into the prompt → answer with citations. The key discipline: the answer must be supported by the retrieved evidence. A citation to a document that does not support the claim is worse than no citation, because it looks verified.
![The RAG pipeline: documents to chunks to embeddings to an answer with citations](../diagrams/mermaid/basics-retrieval-basics-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["Documents"] --> B["Chunks"]
    B --> C["Embeddings"]
    C --> D["Search"]
    D --> E["Filter and rerank"]
    E --> F["Pack evidence<br/>into the prompt"]
    F --> G["Answer<br/>with citations"]
```
</details>


## What is a chunk?

A piece of a document small enough to embed and retrieve. A 10,000-token policy document might become 45 chunks of 256 tokens, or 12 chunks of 1,024 tokens. Small chunks are precise but can split an answer across a boundary; large chunks preserve context but cost more tokens and dilute relevance. There is no universal best size — measure it on your own queries.

## What is reranking?

A second, more careful pass over the top candidates. The first pass (BM25 + dense) is fast and coarse; a reranker reads each candidate together with the query and scores relevance more accurately. It typically examines only the top 10–20, because it is much slower — in the worked budget in the full chapter, reranking is 180 ms out of 241 ms total retrieval time.

## What is memory, in this context?

Facts the agent remembers across sessions — "the user moved to Berlin", "the user prefers concise answers" — stored with their source, timestamp, and expiry, and fetched by the same retrieval machinery. Memory is not a transcript: it is selectively written, versioned (new facts supersede old ones), and deletable. A delete request must remove the fact from the store *and* from any summaries derived from it.

## Where to go next

Read [Retrieval foundations](../foundations/04-retrieval.md) for the worked cosine, BM25, RRF, and nDCG examples, the chunk-size budget table, and failure modes. Then try Lessons [09-rag-retrieval](../../lessons/09-rag-retrieval/README.md), [22-bm25](../../lessons/22-bm25/README.md), and [23-hybrid](../../lessons/23-hybrid/README.md).
