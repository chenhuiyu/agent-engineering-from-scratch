<!-- landing-page -->
# Recall, MRR and nDCG

[中文版](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../09-rag-retrieval/README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L3 · **Suggested time:** 60–120 minutes with the exercises · **Prerequisites:** Lesson 09, especially retrieval

## What you will learn

- What the relevant set, a relevance grade, rank, the cutoff $k$, and qrels are, and how they fit together.
- How to compute Recall@k, reciprocal rank, Precision@k, and nDCG@k by hand, and what each one punishes.
- Why the DCG gain grows exponentially with the grade while the discount shrinks only logarithmically with rank.
- Why the ideal DCG makes nDCG comparable across queries, and why it always lies between $0$ and $1$.
- How macro-averaging and micro-averaging answer different questions about the same system.
- What an empty ground truth, duplicate IDs, short rankings, and unjudged documents each do to a score.
- Why a retrieval score is not an answer score, and why the qrels themselves are part of the measurement.
- How to test a metric implementation without any retriever: the contract is checkable from the ranking alone.
- What this lesson does not cover: building a retriever, judging relevance, or a production evaluation pipeline — the textbook names those as the next steps.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can compute Recall@k, reciprocal rank, and nDCG@k by hand.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `metrics(ids, relevant, k)` in [exercise.py](exercise.py): it maps document IDs to relevance grades, returns recall, reciprocal rank, and nDCG, deduplicates IDs, and rejects an empty ground truth with `ValueError`.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 24-retrieval-metrics

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 24-retrieval-metrics --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: compute per-query metrics over a small labeled set, report macro-recall and micro-recall side by side, and slice the per-query scores by query type.
The reference design is in the textbook, §12, Q5.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
