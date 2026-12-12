# RAG: find evidence before asking the model to answer

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**First pass: sections 1–4 and one small change. Second pass: sections 5–7 and research.**

## 1. Start with the problem

A language model can produce plausible text without knowing a private manual. Retrieval-augmented generation first searches documents and supplies the relevant passages as input. Retrieval is like looking in a manual; generation is like writing an answer based on what you found. Both can fail independently.

![All-evidence fraction](../../docs/diagrams/textbook/09-concept.svg)

**Figure 9.1.** Retrieval and generation can fail independently.

## 2. Predict on paper

Question: 'How long is the return window?' Document A says 'return window 30 days'; document B mentions shipping but not returns. If the retriever gives only B, even a perfect source-constrained answerer must abstain. If A is retrieved, an answer saying 60 days is still wrong. We use annotated synthetic fact IDs to measure the retrieval bottleneck, not an actual language model.

![All-evidence fraction](../../docs/diagrams/textbook/09-worked.svg)

**Figure 9.2.** A handcrafted alias maps reimbursement to refund; it is not a trained embedding.

## 3. Run from scratch

```bash
python lessons/09-rag-retrieval/research.py
```

No API key or GPU. Or [run in Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/09-rag-retrieval/research.ipynb). Complete code:

```python
import re,statistics
DOCS={"a":("return window 30 days",{"return"}),
      "b":("shipping delivery 5 days",{"shipping"}),
      "c":("refund processed after inspection",{"refund"}),
      "d":("exchange store credit",{"exchange"})}
QUERIES=[("return window",{"a"},{"return"}),
         ("delivery",{"b"},{"shipping"}),
         ("reimbursement status",{"c"},{"refund"}),
         ("return and reimbursement",{"a","c"},{"return","refund"})]
ALIASES={"reimbursement":"refund"}

def words(text,rewrite):
    w=re.findall(r"[a-z]+",text.lower())
    return {ALIASES.get(t,t) if rewrite else t for t in w}

def rank(query,rewrite,k):
    q=words(query,rewrite)
    return sorted(DOCS,key=lambda d:(-len(q&words(DOCS[d][0],False)),d))[:k]

def experiment():
    result={}
    for rewrite in (False,True):
        for k in (1,2):
            rows=[]
            for q,relevant,required in QUERIES:
                found=rank(q,rewrite,k)
                facts=set().union(*(DOCS[d][1] for d in found))
                rows.append({"query":q,"retrieved":found,"recall":len(relevant&set(found))/len(relevant),
                             "all_evidence":required<=facts})
            result[f"rewrite={rewrite},k={k}"]={"mean_recall":statistics.mean(r["recall"] for r in rows),
                   "evidence_coverage":statistics.mean(r["all_evidence"] for r in rows),"rows":rows}
    return result

def verify():
    assert rank("reimbursement status",True,1)==["c"]
    r=experiment()
    assert r["rewrite=True,k=2"]["evidence_coverage"]==1
    assert r["rewrite=False,k=1"]["evidence_coverage"]<1
verify()
print(experiment())
```

![All-evidence fraction](../../docs/diagrams/textbook/09-quantitative.svg)

**Figure 9.3.** Four synthetic queries; one requires two sources, so k=1 cannot cover all facts.

## 4. Walk through the code

The dictionary DOCS stores text and the facts it covers. words converts text to a set; the optional alias rewrites one synonym. rank counts overlapping words, with ID as deterministic tie-break. The ideal checker compares required fact IDs to the union from retrieved documents. Its evidence coverage is not answer accuracy. The alias is handcrafted for this toy dataset, not a learned semantic retriever.

## 5. Mathematics and engineering depth

Let R be the relevant set and C_k the top-k candidates. Recall@k=|R∩C_k|/|R|. A reranker only permutes C_k and cannot recover a missing relevant document. A multi-hop question with required facts F succeeds in an ideal evidence-only checker only if every fact is covered. Real generation can fail even when all facts are retrieved. Evaluate lexical and semantic retrieval on shared labeled tasks, then use oracle evidence to isolate the generator; test data must not select retrieval parameters.

## 6. Three levels of practice

**Beginner:** Predict the result, run it, explain each output field and change one input.

**Intermediate:** Add distractors with repeated query terms, negated statements and a missing-source question. Report retrieval recall, all-evidence coverage and unsupported-answer rate separately. Run the repository's SciFact benchmark to compare real BM25 and overlap; then design a held-out synonym test rather than tuning aliases on the same four queries.

**Expert:** Submit a report with seed, revision, baseline, counterexamples, results and limits; specify production invariants and recovery. Synthetic experiments are not production measurements.

### Worked answers and acceptance criteria

<details><summary>Beginner: explain the example and figure</summary>

A handcrafted alias maps reimbursement to refund; it is not a trained embedding. Four synthetic queries; one requires two sources, so k=1 cannot cover all facts.

</details>

<details><summary>Intermediate and expert: reference derivation and experimental design</summary>

Repeated words do not increase set overlap. Negation can score highly but fail claim support. Add a missing-source fixture and expect abstention. Freeze qrels and compare BM25/dense/RRF on holdout; separate recall and support.

The original coding answer is [solution.py](solution.py); [research.py](research.py) provides the executable research baseline. Open research tasks have reference designs, not a claim that every extension was implemented or measured.

</details>

## 7. Self-check

Explain the mechanism independently and write a failing test that catches an incorrect implementation. Complete the [original exercise](exercise.py), review [reference](solution.py), then proceed to the deep dive.
