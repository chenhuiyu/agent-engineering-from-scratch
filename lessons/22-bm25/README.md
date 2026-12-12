# Lexical retrieval with BM25

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L3 · 60–120 min**

## 1. Theory, mathematics and trade-offs

BM25 scores term matches using inverse document frequency IDF=log(1+(N-df+0.5)/(df+0.5)), saturation tf*(k1+1)/(tf+k1*(1-b+b*dl/avgdl)). Unlike dense embeddings, exact IDs and rare terms are strong signals. A production inverted index avoids scoring every document; this lab scans all documents.

Figure: BM25 scores each document from term matches — rare terms weigh more, long documents are normalized, then results rank.

![Lexical retrieval with BM25 — diagram](../../docs/diagrams/mermaid/22-bm25.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Query terms"] --> B["Term frequency"]
    A --> C["Document frequency"]
    B --> D["BM25 score"]
    C --> D
    D --> E["Length normalization"]
    E --> F["Rank documents"]
```
</details>

## 2. Worked engineering example

Query SKU123 should favor a short exact-match document over a longer generic description. Repeated matches saturate rather than growing linearly.

Figure: a short document with the exact rare term SKU123 outranks a long generic description: high IDF, plus length normalization favoring the short doc; repeated matches saturate instead of growing linearly.

![BM25 worked example: SKU123 — diagram](../../docs/diagrams/mermaid/22-bm25-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Query: SKU123"] --> B["Doc 1: short, exact SKU123"]
    A --> C["Doc 2: long generic description"]
    B --> D["High IDF: rare term"]
    C --> E["Low IDF: common terms"]
    D --> F["Length norm favors short doc"]
    E --> G["Long doc penalized"]
    F --> H["Doc 1 ranks first"]
    I["Repeated matches"] --> J["Saturate, not linear growth"]
```
</details>

## 3. Hands-on implementation contract

Implement rank(query, docs, k) for dict ID->text, lowercase whitespace tokens, k1=1.2,b=.75; tie by ID.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 22-bm25 --exercise
```

## 4. Advanced assignment

Build an inverted index and evaluate lexical versus dense retrieval on error codes and paraphrases.

Figure: BM25 wins on exact IDs and rare terms but cannot match paraphrases; dense embeddings win on meaning but can miss exact codes; production uses an inverted index instead of scanning all documents.

![BM25 vs dense retrieval — diagram](../../docs/diagrams/mermaid/22-bm25-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["BM25 lexical"] --> B["Exact IDs and rare terms win"]
    A --> C["No paraphrase matching"]
    D["Dense embeddings"] --> E["Paraphrase and meaning win"]
    D --> F["Exact codes can be missed"]
    G["Lab"] --> H["Scan all documents"]
    I["Production"] --> J["Inverted index avoids full scan"]
```
</details>

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://nlp.stanford.edu/IR-book/
