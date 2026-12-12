# Chunking, indexing and provenance

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L3 · 60–120 min**

## 1. Theory, mathematics and trade-offs

Chunk size trades retrieval specificity against surrounding context. Overlap improves boundary recall at index and token cost. Keep source ID, offsets and document version. Use the target tokenizer in production; this lab uses whitespace words as an explicit approximation.

Figure: a document is split into overlapping chunks so no sentence is lost at a boundary, and each chunk keeps its source.

![Chunking, indexing and provenance — diagram](../../docs/diagrams/mermaid/21-chunking.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Document"] --> B["Split into chunks"]
    B --> C["Overlap edges"]
    C --> D["Attach source ref"]
    D --> E["Embed chunk"]
    E --> F["Store in index"]
```
</details>

## 2. Worked engineering example

With size=3, overlap=1, words a b c d e become [a b c] and [c d e]. Never create an infinite final window.

Figure: words a b c d e become [a b c] and [c d e], sliding by size minus overlap; each chunk keeps doc_id, start, end and text with exclusive-end word offsets.

![Chunking worked example: size 3, overlap 1 — diagram](../../docs/diagrams/mermaid/21-chunking-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Words: a b c d e"] --> B["size 3, overlap 1"]
    B --> C["Window 1: a b c"]
    C --> D["Slide by size minus overlap = 2"]
    D --> E["Window 2: c d e"]
    E --> F["Stop: no infinite final window"]
    G["Each chunk"] --> H["doc_id, start, end, text"]
    H --> I["Word offsets, exclusive end"]
```
</details>

## 3. Hands-on implementation contract

Implement chunk(doc_id,text,size,overlap) returning list of (doc_id,start,end,text) in word offsets, exclusive end.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 21-chunking --exercise
```

## 4. Advanced assignment

Implement structure-aware Markdown chunking and compare recall at fixed token budgets; benchmark Chinese tokenization.

Figure: chunks too small lose surrounding context, chunks too large dilute specificity, overlap buys boundary recall at index and token cost, and every chunk keeps source id, offsets and doc version.

![Chunk size trade-offs — diagram](../../docs/diagrams/mermaid/21-chunking-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Chunk too small"] --> B["Loses surrounding context"]
    C["Chunk too large"] --> D["Dilutes specificity"]
    E["Overlap"] --> F["Better boundary recall"]
    E --> G["Costs index size and tokens"]
    H["Provenance"] --> I["Source id, offsets, doc version"]
    J["Production"] --> K["Use target tokenizer, not words"]
```
</details>

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://developers.google.com/machine-learning/crash-course/embeddings
