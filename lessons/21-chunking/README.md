# Chunking, indexing and provenance

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L3 · 60–120 min**

## 1. Theory, mathematics and trade-offs

Chunk size trades retrieval specificity against surrounding context. Overlap improves boundary recall at index and token cost. Keep source ID, offsets and document version. Use the target tokenizer in production; this lab uses whitespace words as an explicit approximation.

Figure: a document is split into overlapping chunks so no sentence is lost at a boundary, and each chunk keeps its source.

```mermaid
graph LR
    A["Document"] --> B["Split into chunks"]
    B --> C["Overlap edges"]
    C --> D["Attach source ref"]
    D --> E["Embed chunk"]
    E --> F["Store in index"]
```

## 2. Worked engineering example

With size=3, overlap=1, words a b c d e become [a b c] and [c d e]. Never create an infinite final window.

## 3. Hands-on implementation contract

Implement chunk(doc_id,text,size,overlap) returning list of (doc_id,start,end,text) in word offsets, exclusive end.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 21-chunking --exercise
```

## 4. Advanced assignment

Implement structure-aware Markdown chunking and compare recall at fixed token budgets; benchmark Chinese tokenization.

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://developers.google.com/machine-learning/crash-course/embeddings
