# Byte-pair encoding: one merge step

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../04-llm-foundations/README.md)

**L1 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

BPE repeatedly counts adjacent symbol pairs in a corpus and merges the highest-frequency pair. Counts are weighted by word frequency. Merges never cross word boundaries in this teaching variant; ties must be deterministic. This is one training step on symbol tuples, not a full byte-level tokenizer or Unicode pretokenizer.

![Byte-pair encoding: one merge step](../../docs/diagrams/mermaid/65-bpe-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Weighted word counts"] -->
    B["Adjacent pairs"] -->
    C["Deterministic max"] -->
    D["Merge occurrences"]
```
</details>

## 2. Worked example

('a','b') with count 3 and ('a','c') with count 1 choose ('a','b'); replace non-overlapping occurrences left to right.

## 3. Hands-on lab

merge_step(corpus): map symbol tuples to positive integer counts; return selected pair and new corpus, or None and unchanged counts.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 65-bpe --exercise
python scripts/check.py 65-bpe
```

## 4. Ablation and research assignment

Train ten merges on a multilingual toy corpus; compare token counts and discuss byte fallback and vocabulary collisions.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://arxiv.org/abs/1508.07909

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Byte-pair encoding builds a vocabulary by repeatedly merging frequent adjacent symbol pairs. Corpus word frequency weights counts. Training learns merge rules; inference applies those learned rules deterministically under tokenizer conventions. This toy word-symbol variant is not a full Unicode/byte tokenizer.

### Predict before revealing the answer

**Question:** Corpus ('a','b','a','b') frequency2 and ('a','c') frequency3. Which adjacent pair has highest weighted count?

<details><summary>Worked answer</summary>

('a','b') appears twice in first word×2=4; ('b','a')=2; ('a','c')=3, so merge a+b. Replace nonoverlapping occurrences left to right, yielding ('ab','ab') count2. Preserve deterministic tie rule.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def merge_step(corpus):
    from collections import Counter
    pairs=Counter()
    for word,n in corpus.items():
        if type(n) is not int or n<1:raise ValueError("invalid count")
        for p in zip(word,word[1:]):pairs[p]+=n
    if not pairs:return None,dict(corpus)
    pair=min(pairs,key=lambda p:(-pairs[p],p))
    result=Counter()
    for word,n in corpus.items():
        out=[];i=0
        while i<len(word):
            if tuple(word[i:i+2])==pair:
                out.append("".join(pair));i+=2
            else:
                out.append(word[i]);i+=1
        result[tuple(out)]+=n
    return pair,dict(result)
```

</details>

```bash
python scripts/check.py 65-bpe
python scripts/check.py 65-bpe --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Train a sequence of merges on small multilingual symbol corpus, persist rule order, compare token counts before/after. Check collisions between concatenated symbols, unseen text, tie and no-pair terminal. Explain byte fallback and normalization; do not claim compatibility with a production tokenizer.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
