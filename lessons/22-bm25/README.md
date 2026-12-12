<!-- landing-page -->
# Lexical retrieval with BM25

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 21, especially chunking and the unit of evidence

## What you will learn

- What term frequency, document frequency, IDF, saturation, and length normalization are, and how they fit together.
- How to score a document for a query with BM25, and how to rank a corpus by that score.
- Why a rare term in a short document beats a common term repeated in a long one.
- How fast repetition stops paying: the saturation curve and its ceiling.
- Why BM25 counts terms and never reads meaning, and what that implies for paraphrases and negations.
- How to tune the parameters on validation data, and what a production index adds on top of the teaching scan.
- How to test a ranker without any model: the scoring contract is checkable from the code alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can hand-compute a BM25 score and a ranking for a small corpus.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

Work from the repository root so the check script finds the lesson.

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `rank(query, docs, k)` in [exercise.py](exercise.py): it takes a query string and a dict of document id to text, lowercases and splits on whitespace, uses $k_1 = 1.2$ and $b = 0.75$, returns the top $k$ document ids by BM25 score, breaks ties by id, returns `[]` for an empty corpus, and rejects a negative $k$ with `ValueError`.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 22-bm25

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 22-bm25 --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: build an inverted index and evaluate lexical versus dense retrieval on error codes and paraphrases.
The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
