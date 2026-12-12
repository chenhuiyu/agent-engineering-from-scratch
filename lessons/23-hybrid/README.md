<!-- landing-page -->
# Hybrid search and reciprocal rank fusion

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 21–22, especially chunking and BM25

## What you will learn

- What a ranking, fusion, a reciprocal rank, the fusion constant, and a candidate are, and how they fit together.
- How to merge two or more rankings with reciprocal rank fusion.
- Why a document ranked second by both retrievers can beat one ranked first by just one.
- What the fusion constant does, and how deep into the rankings agreement still counts.
- Why a document missing from a ranking contributes exactly zero, and why duplicates count once.
- When fusion helps, when score fusion fits better, and when a reranker is worth its cost.
- How to test a fusion function without any model: the ranking contract is checkable from the code alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can hand-compute a fused ranking for two small lists.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

Work from the repository root so the check script finds the lesson.

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `fuse(rankings, k, c=60)` in [exercise.py](exercise.py): it takes a list of rankings, deduplicates each list keeping the first occurrence, adds $1/(c + rank)$ per ranking with ranks starting at 1, returns the top $k$ document ids by fused score, breaks ties by id, returns `[]` for no rankings, and rejects a negative $k$ or a non-positive $c$ with `ValueError`.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 23-hybrid

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 23-hybrid --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: compare RRF and learned reranking on recall@20, nDCG@10 and latency; calibrate on dev data only.
The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
