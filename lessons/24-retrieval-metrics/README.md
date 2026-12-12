# Recall, MRR and nDCG

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L3 · 60–120 min**

## 1. Theory, mathematics and trade-offs

Recall@k=|retrieved∩relevant|/|relevant|; reciprocal rank is 1/rank of first relevant; nDCG discounts graded relevance by log2(rank+1) and normalizes by ideal ordering. Empty ground truth must have a declared policy; the lab rejects it. Report query-level macro averages and slices.

Figure: a labeled set turns retrieval into numbers — recall, MRR and nDCG each catch a different failure.

![Recall, MRR and nDCG — diagram](../../docs/diagrams/mermaid/24-retrieval-metrics.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Labeled queries"] --> B["Run retrieval"]
    B --> C["Compare to labels"]
    C --> D["Recall at k"]
    C --> E["MRR"]
    C --> F["nDCG"]
    D --> G["Report per query"]
    E --> G
    F --> G
```
</details>

## 2. Worked engineering example

Relevant {b,c}, retrieved [a,b] gives recall=.5 and RR=.5; a system returning b at rank 1 improves RR without necessarily improving recall.

Figure: moving the relevant document to rank 1 lifts reciprocal rank without changing recall.

![Worked example: recall and reciprocal rank](../../docs/diagrams/mermaid/24-retrieval-metrics-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Relevant: {b, c}"] --> B["Retrieved: [a, b]"]
    B --> C["Recall = 1/2 = 0.5"]
    B --> D["RR = 1/2 = 0.5"]
    E["Retrieved: [b, a]"] --> F["Recall still 0.5"]
    E --> G["RR = 1/1 = 1.0"]
    C --> H["Rank matters: RR improves"]
    D --> H
    F --> H
    G --> H
```
</details>

## 3. Hands-on implementation contract

Implement metrics(ids, relevant, k), relevant maps ID to nonnegative integer relevance; return recall, rr, ndcg; deduplicate ids.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 24-retrieval-metrics --exercise
```

## 4. Advanced assignment

Build labeled queries with hard negatives, compare quality by query slice and bootstrap paired differences.

Figure: recall, MRR and nDCG each catch a different failure — report all three, and declare the empty-ground-truth policy.

![What each metric catches](../../docs/diagrams/mermaid/24-retrieval-metrics-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Retrieval failure"] --> B["Misses relevant docs"]
    A --> C["Relevant doc ranked low"]
    A --> D["Top doc only partly relevant"]
    B --> E["Recall@k drops"]
    C --> F["MRR drops"]
    D --> G["nDCG drops"]
    E --> H["Report all three, per query, by slice"]
    F --> H
    G --> H
    I["Empty ground truth"] --> J["Declared policy: lab rejects it"]
    H --> J
```
</details>

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://nlp.stanford.edu/IR-book/

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Retrieval metrics measure different goals. Recall@k counts how much relevant material is found; precision counts relevant fraction of returned items; reciprocal rank emphasizes first relevant; nDCG weights graded relevance by rank. For missing judgments distinguish unknown from irrelevant according to benchmark protocol.

### Predict before revealing the answer

**Question:** Relevant {A,C}, retrieved [X,A,B], k=3. Compute recall, precision and RR.

<details><summary>Worked answer</summary>

One hit: recall=1/2, precision=1/3, RR=1/2. For binary nDCG, DCG=1/log2(3), ideal=1+1/log2(3), ratio≈.3869. A high first-hit score cannot prove multi-hop evidence complete.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
import math
def metrics(ids,relevant,k):
    if k<=0 or any(type(v) is not int or v<0 for v in relevant.values()): raise ValueError('labels')
    positives={i for i,v in relevant.items() if v>0}
    if not positives: raise ValueError('empty ground truth')
    ids=list(dict.fromkeys(ids))[:k]; gains=[relevant.get(i,0) for i in ids]
    dcg=lambda g:sum((2**v-1)/math.log2(j+2) for j,v in enumerate(g))
    return {'recall':len(set(ids)&positives)/len(positives),'rr':next((1/(j+1) for j,v in enumerate(gains) if v),0),'ndcg':dcg(gains)/dcg(sorted(relevant.values(),reverse=True)[:k])}
```

</details>

```bash
python scripts/check.py 24-retrieval-metrics
python scripts/check.py 24-retrieval-metrics --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Compute metrics per query, then macro-average; define empty-qrels policy and deduplicate predictions before ranking. Test graded relevance, k=0, ties, no relevant item and duplicate IDs. Compare task answer accuracy separately, use paired uncertainty on same queries.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
