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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

BM25 is lexical ranking: rare query terms have high inverse document frequency; term-frequency gain saturates and document length normalization prevents long documents from winning simply by repetition. Tokenization, corpus statistics and parameters are part of the retrieval contract. BM25 is not a semantic entailment model.

### Predict before revealing the answer

**Question:** Two equal-length documents contain a query term once and ten times. With k1=1.2 and length factor1, compare tf multiplier.

<details><summary>Worked answer</summary>

f(k1+1)/(f+k1) gives 1 for f=1 and 22/11.2≈1.964 for f=10, not 10. Rare IDs still benefit from high IDF; negated text can score highly without supporting the answer.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
import math
from collections import Counter
def rank(query,docs,k):
    if k<0: raise ValueError('k')
    tokens={i:d.lower().split() for i,d in docs.items()}; n=len(tokens)
    if not n: return []
    avg=sum(map(len,tokens.values()))/n or 1; q=set(query.lower().split()); scores={}
    df={t:sum(t in v for v in tokens.values()) for t in q}
    for i,words in tokens.items():
        c=Counter(words); norm=1.2*(.25+.75*len(words)/avg)
        scores[i]=sum(math.log1p((n-df[t]+.5)/(df[t]+.5))*c[t]*2.2/(c[t]+norm) for t in q)
    return sorted(scores,key=lambda i:(-scores[i],i))[:k]
```

</details>

```bash
python scripts/check.py 22-bm25
python scripts/check.py 22-bm25 --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Compare overlap, TF and BM25 with fixed tokenizer and qrels. Sweep k1,b on validation only; report recall/nDCG and query latency on held-out data. Add empty docs, unseen terms and length extremes. Use real corpus counts rather than invented IDF or answer accuracy.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
