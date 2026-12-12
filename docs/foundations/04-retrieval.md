# Retrieval, embeddings, RAG and memory foundations

[中文讲义](04-retrieval.zh-CN.md)

## In this reading

- [Part 1: What this is and why it matters; Before the jargon: vectors, embeddings, similarity; Similarity](04-retrieval.md)
- [Part 2: Retrieval pipeline](04-retrieval-part-2.md)
- [Part 3: Evaluation metrics; Chunking and filtering; Memory design; Common failure modes; Practice](04-retrieval-part-3.md)

> New to the prerequisites? Start with the plain-language companion page: [Retrieval basics](../basics/retrieval-basics.md). It explains vectors, embeddings, and similarity with no assumed background, then points back here.

## What this is and why it matters

Retrieval is how an agent answers from *your* documents instead of from what the model memorized during training. You store documents, turn the user's question into a search, pull back the most relevant passages, and hand them to the model as evidence. That pattern — retrieve, then generate from the evidence — is called RAG (retrieval-augmented generation). Memory is retrieval stretched across time: facts the agent remembers from earlier sessions, fetched the same way.

Why this matters for you: an ungrounded model invents plausible-sounding facts, and no amount of prompt engineering fixes that — the knowledge simply is not in the weights, or it is out of date. Retrieval fixes it by putting the facts in the context window. But retrieval can also fail quietly: it returns the wrong passage, returns a passage from another tenant, or returns nothing useful while the model answers confidently anyway. This chapter gives you the arithmetic to measure retrieval quality, so you can tell the difference between "the model is wrong" and "the retriever gave it the wrong evidence".

## Before the jargon: vectors, embeddings, similarity

**What is a vector?** A vector is a list of numbers, like `[0.8, 0.6, 0.0]`. You can picture a 2-number vector as an arrow on a flat page (direction + length); a 3-number vector as an arrow in a room. Embedding vectors have hundreds or thousands of numbers, so you cannot picture them — but the arithmetic is the same: compare directions, compare lengths.

**What is an embedding?** An embedding is a vector that represents a piece of text (or an image, or audio) as numbers, produced by a model trained so that similar meanings land near each other. "How do I reset my password?" and "I forgot my login credentials" should embed close together even though they share almost no words; "How do I reset my password?" and "How do I reset my tent?" should land further apart. Two warnings: embeddings from different models live in different spaces — same dimension does not mean compatible — and an embedding is not a reversible copy of the text, but it can still leak information, so treat stored embeddings as sensitive data.
![embedding warnings: different models live in different spaces, and embeddings can leak information.](../diagrams/mermaid/foundations-04-retrieval-3.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Embeddings from different models<br/>live in different spaces"] --> B["Same dimension does NOT mean<br/>compatible: never mix versions<br/>in one index"]
    B --> C["Model upgrade:<br/>re-embed the whole corpus"]
    D["An embedding is not a reversible<br/>copy of the text"] --> E["But it can still leak information"]
    E --> F["Treat stored embeddings<br/>as sensitive data"]
    A --> G["Similar meanings land near<br/>each other: reset my password<br/>near forgot my login credentials"]
```
</details>

*Figure 3: embedding warnings: different models live in different spaces, and embeddings can leak information.*


**What does similarity mean?** Similarity is a number that says how close two vectors are. The usual one is *cosine similarity*: the cosine of the angle between two arrows. Same direction → 1; perpendicular (unrelated) → 0; opposite → −1. If both vectors are normalized to length 1, cosine similarity is just the dot product. The worked example below does the arithmetic by hand, because every ranking decision in this chapter is one of these calculations repeated thousands of times.

## Similarity

A dense embedding represents a text or other object as a vector. Cosine similarity measures direction: `a·b/(||a|| ||b||)`. For normalized vectors, dot product equals cosine. Euclidean distance on normalized vectors is monotonically related to cosine. A zero vector has undefined cosine. A vector is not inherently private or a reversible text representation; embeddings can still reveal information and must be protected.

Example: query `[1,0]`, documents `[1,1]` and `[0,1]`. The respective cosine scores are approximately 0.707 and 0.0. These synthetic vectors are for arithmetic practice, not evidence of semantic quality.
![cosine similarity: the cosine of the angle between two vectors; 1 is the same direction, 0 is unrelated, -1 is opposite.](../diagrams/mermaid/foundations-04-retrieval-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Query vector 1, 0"] --> B["Doc 1, 1: cosine 0.707<br/>partly the same direction"]
    A --> C["Doc 0, 1: cosine 0.0<br/>perpendicular, unrelated"]
    B --> D["Cosine = cosine of the angle<br/>1 = same direction<br/>0 = unrelated<br/>-1 = opposite"]
    C --> D
    D --> E["Normalized vectors:<br/>cosine = dot product"]
    E --> F["Zero vector:<br/>cosine is undefined"]
```
</details>

*Figure 1: cosine similarity: the cosine of the angle between two vectors; 1 is the same direction, 0 is unrelated, -1 is opposite.*


### Worked example: cosine similarity in three dimensions

Query q = `[0.6, 0.8, 0]`, document d1 = `[0.8, 0.6, 0]`, document d2 = `[1, 0, 0]`. All three have length 1 (0.6² + 0.8² = 1), so cosine equals dot product:

- cos(q, d1) = 0.6×0.8 + 0.8×0.6 + 0×0 = 0.48 + 0.48 = **0.96**
- cos(q, d2) = 0.6×1 + 0.8×0 + 0×0 = **0.60**

d1 ranks above d2. Now a non-normalized case, to show why normalization matters: document d3 = `[8, 6, 0]` points in exactly the same direction as d1, but its length is 10. Its dot product with q is 0.6×8 + 0.8×6 = 9.6 — ten times larger than d1's — yet cos(q, d3) = 9.6 / (1 × 10) = **0.96**, identical to d1. Raw dot product rewards long vectors; cosine does not. If your index stores unnormalized vectors and you rank by dot product, long documents win for free. Normalize at index time, or rank by cosine explicitly.
![cosine on [0.6, 0.8, 0]: d1 scores 0.96, d2 scores 0.60, and d3's dot product of 9.6 still gives cosine 0.96.](../diagrams/mermaid/foundations-04-retrieval-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Query q = 0.6, 0.8, 0<br/>length 1"] --> B["d1 = 0.8, 0.6, 0<br/>cos = 0.48 + 0.48 = 0.96"]
    A --> C["d2 = 1, 0, 0<br/>cos = 0.60"]
    A --> D["d3 = 8, 6, 0<br/>same direction as d1, length 10"]
    B --> E["Ranking: d1 (0.96)<br/>above d2 (0.60)"]
    D --> F["Dot product with q = 9.6<br/>ten times d1, yet cos = 0.96"]
    F --> G["Raw dot product rewards long vectors<br/>cosine does not<br/>normalize at index time"]
    E --> G
```
</details>

*Figure 2: cosine on [0.6, 0.8, 0]: d1 scores 0.96, d2 scores 0.60, and d3's dot product of 9.6 still gives cosine 0.96.*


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

---

[Foundations index](README.md) · [Next: Part 2](04-retrieval-part-2.md) →
