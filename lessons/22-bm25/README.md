# Lexical retrieval with BM25

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L3 · 60–120 min**

## 1. Theory, mathematics and trade-offs

BM25 scores term matches using inverse document frequency IDF=log(1+(N-df+0.5)/(df+0.5)), saturation tf*(k1+1)/(tf+k1*(1-b+b*dl/avgdl)). Unlike dense embeddings, exact IDs and rare terms are strong signals. A production inverted index avoids scoring every document; this lab scans all documents.

Figure: BM25 scores each document from term matches — rare terms weigh more, long documents are normalized, then results rank.

```mermaid
graph LR
    A["Query terms"] --> B["Term frequency"]
    A --> C["Document frequency"]
    B --> D["BM25 score"]
    C --> D
    D --> E["Length normalization"]
    E --> F["Rank documents"]
```

## 2. Worked engineering example

Query SKU123 should favor a short exact-match document over a longer generic description. Repeated matches saturate rather than growing linearly.

## 3. Hands-on implementation contract

Implement rank(query, docs, k) for dict ID->text, lowercase whitespace tokens, k1=1.2,b=.75; tie by ID.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 22-bm25 --exercise
```

## 4. Advanced assignment

Build an inverted index and evaluate lexical versus dense retrieval on error codes and paraphrases.

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://nlp.stanford.edu/IR-book/
