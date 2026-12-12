# Evaluation leakage and grouped holdouts

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../33-paired-evals/README.md)

**L5 · 90–150 minutes · standard-library Python**

## 1. Why this matters and how it works

Agent benchmarks frequently contain related examples: paraphrases of a ticket, turns from a conversation, or tasks derived from one document. Random row splitting allows near-duplicates to cross the train/test boundary, overstating generalization. Split by a stable group ID, or a connected component of multiple provenance relationships. A seeded hash gives deterministic assignment independent of input ordering; it balances groups only in expectation, not exact row counts. For temporal deployment drift, hold out later groups chronologically instead. The lab audits overlap; it cannot detect semantically related examples with incorrectly labeled groups.

## 2. Worked example

All three variants of ticket A share one split even when shuffled. A new unrelated ticket does not move existing groups. Validation and test sets must remain independent of prompt and model selection.

## 3. Implementation lab

Implement split(rows, seed, test_fraction) for rows (group_id: str, item). Return train and test lists preserving original order inside each. Validate a fraction strictly between 0 and 1 and nonempty group IDs; use SHA-256 with unambiguous seed/group serialization.

Read the [tests](test_lab.py) and implement [exercise.py](exercise.py) before inspecting [solution.py](solution.py).

```bash
python scripts/check.py 46-grouped-eval-splits --exercise
python scripts/check.py 46-grouped-eval-splits
```

## 4. Failure-driven advanced assignment

Compare row-level and group-level scores on a synthetic paraphrase dataset. Add time-based holdout and report group counts, class imbalance and confidence intervals clustered by group. Freeze an evaluation manifest with its hash.

## 5. Mastery check

Submit the passing tests, at least one original counterexample, an experiment or failure trace, and a short design review explaining assumptions, trade-offs and limitations. Distinguish what the code proves from production guarantees it does not provide.

## 6. Primary reading

- https://scikit-learn.org/stable/modules/cross_validation.html#cross-validation-iterators-for-grouped-data

Read the primary source and compare its production contract with the teaching implementation; record the version or access date.
