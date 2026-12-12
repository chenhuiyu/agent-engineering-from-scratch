# Evaluation leakage and grouped holdouts

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../33-paired-evals/README.md)

**L5 · 90–150 minutes · standard-library Python**

## 1. Why this matters and how it works

Agent benchmarks frequently contain related examples: paraphrases of a ticket, turns from a conversation, or tasks derived from one document. Random row splitting allows near-duplicates to cross the train/test boundary, overstating generalization. Split by a stable group ID, or a connected component of multiple provenance relationships. A seeded hash gives deterministic assignment independent of input ordering; it balances groups only in expectation, not exact row counts. For temporal deployment drift, hold out later groups chronologically instead. The lab audits overlap; it cannot detect semantically related examples with incorrectly labeled groups.

Figure: a seeded SHA-256 hash of the group ID assigns every row of a group to one split, independent of input order.

![Split by group, not by row](../../docs/diagrams/mermaid/46-grouped-eval-splits-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Rows: (group_id, item)"] --> B["Hash: SHA-256(seed, group_id)"]
    B --> C["Deterministic assignment"]
    C --> D["All rows of a group share one split"]
    D --> E["Train and test, order preserved"]
    E --> F["Balances groups only in expectation"]
    G["Temporal drift"] --> H["Hold out later groups chronologically"]
```
</details>

## 2. Worked example

All three variants of ticket A share one split even when shuffled. A new unrelated ticket does not move existing groups. Validation and test sets must remain independent of prompt and model selection.

Figure: all three paraphrases of ticket A share one split even when shuffled; a new ticket does not move existing groups.

![Worked example: ticket A's three variants stay together](../../docs/diagrams/mermaid/46-grouped-eval-splits-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Ticket A: 3 paraphrase variants"] --> B["Same group_id"]
    B --> C["All three land in one split, even shuffled"]
    D["New ticket B"] --> E["Hash assigns B independently"]
    E --> F["Existing groups do not move"]
    C --> G["Validation and test stay independent"]
    F --> G
```
</details>

## 3. Implementation lab

Implement split(rows, seed, test_fraction) for rows (group_id: str, item). Return train and test lists preserving original order inside each. Validate a fraction strictly between 0 and 1 and nonempty group IDs; use SHA-256 with unambiguous seed/group serialization.

Read the [tests](test_lab.py) and implement [exercise.py](exercise.py) before inspecting [solution.py](solution.py).

```bash
python scripts/check.py 46-grouped-eval-splits --exercise
python scripts/check.py 46-grouped-eval-splits
```

## 4. Failure-driven advanced assignment

Compare row-level and group-level scores on a synthetic paraphrase dataset. Add time-based holdout and report group counts, class imbalance and confidence intervals clustered by group. Freeze an evaluation manifest with its hash.

Figure: near-duplicates crossing the train/test boundary inflate the score; mislabeled groups escape the lab's audit.

![Random row split leaks near-duplicates](../../docs/diagrams/mermaid/46-grouped-eval-splits-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Random row split"] --> B["Near-duplicates cross train/test"]
    B --> C["Inflated generalization score"]
    D["Group split"] --> E["No leakage across boundary"]
    F["Mislabeled groups"] --> G["Lab cannot detect semantic links"]
    G --> H["Audit groups, freeze manifest with hash"]
    E --> H
```
</details>

## 5. Mastery check

Submit the passing tests, at least one original counterexample, an experiment or failure trace, and a short design review explaining assumptions, trade-offs and limitations. Distinguish what the code proves from production guarantees it does not provide.

## 6. Primary reading

- https://scikit-learn.org/stable/modules/cross_validation.html#cross-validation-iterators-for-grouped-data

Read the primary source and compare its production contract with the teaching implementation; record the version or access date.

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Random row splits can leak related tasks across training and test. Group by user, document, repository or connected similarity components; split whole groups, or use temporal holdout for future deployment. Duplicate detection alone may miss paraphrases. Freeze test before model selection.

### Predict before revealing the answer

**Question:** Three paraphrases share one source, two are training and one test. Why inflated score?

<details><summary>Worked answer</summary>

Model may memorize source-specific answer rather than generalize. Assign all three to one group; if overlap relations chain A~B~C, connected components keep all together. Monitor group size imbalance and task distribution after split.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def split(rows, seed, test_fraction):
    import hashlib, json, math
    if not isinstance(seed,str) or not math.isfinite(test_fraction) or not 0 < test_fraction < 1:
        raise ValueError("invalid split parameters")
    train,test=[],[]
    for row in rows:
        group,_ = row
        if not isinstance(group,str) or not group:
            raise ValueError("invalid group")
        key=json.dumps([seed,group],ensure_ascii=False,separators=(",",":")).encode()
        bucket=int.from_bytes(hashlib.sha256(key).digest()[:8],"big")/2**64
        (test if bucket < test_fraction else train).append(row)
    return train,test
```

</details>

```bash
python scripts/check.py 46-grouped-eval-splits
python scripts/check.py 46-grouped-eval-splits --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Construct duplicate/paraphrase groups, compare row-random, group and temporal splits with a memorizing baseline. Assert no group crosses boundaries; freeze IDs and version. Report group counts, class balance, time range and task performance. If giant components make split impossible, revise corpus or state limitation.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
