<!-- landing-page -->
# Maximal marginal relevance for context diversity

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L3 · **Suggested time:** 90–180 min with the exercises · **Prerequisites:** Lessons 09, 22, and 23, especially RAG retrieval and hybrid retrieval

## What you will learn

- What relevance, similarity, redundancy, the trade-off weight, and greedy selection are, and how they fit together.
- How to run MMR by hand on five documents: at lambda 0.5 it selects [a, c, e], trading the second most relevant document for the least relevant one.
- How the selection changes with lambda: [a, b, c] at 1.0, [a, c, b] at 0.7, [a, c, e] at 0.5, [a, e, d] at 0.0.
- Why redundancy uses the maximum similarity, not the average: one near-duplicate already selected is enough.
- How each candidate's score is a straight line in lambda, and why the lines for b and c cross at lambda about 0.818.
- Why greedy selection is not optimal: on a three-document counterexample the greedy set is worth 0.5 while the best set is worth 0.99.
- Why the naive implementation costs O(n k^2) similarity lookups, and how caching the running maximum brings it to O(n k).
- What breaks when the scales do not match, when a similarity is missing, and when the pool is smaller than k.
- How MMR compares with top-k, clustering, determinantal point processes, and round-robin by source.
- How to test the selector's exits without a retriever: the contract is checkable from the code alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can compute an MMR score by hand, including the maximum-redundancy term.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `mmr(relevance, similarity, k, lam)` in [exercise.py](exercise.py): similarity maps unordered id pairs (frozenset) and defaults to 0; ties break alphabetically; invalid input raises `ValueError`.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 83-mmr

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 83-mmr --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: implement the cached-redundancy version and sweep lambda over the crossover points on a development split, reporting fact coverage, relevance, duplicate tokens, and latency.
The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
