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
