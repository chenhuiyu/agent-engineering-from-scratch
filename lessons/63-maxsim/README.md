<!-- landing-page -->
# MaxSim: late-interaction token retrieval

[中文版](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../09-rag-retrieval/README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L3 · **Suggested time:** 90–180 minutes with the exercises · **Prerequisites:** Lesson 09, especially retrieval

## What you will learn

- What a token vector, a dot product, a similarity matrix, MaxSim, and late interaction are, and how they fit together.
- How to compute a MaxSim score by hand from a similarity matrix, and what the maximum and the sum each do.
- Why MaxSim keeps distinct clues separate while pooled cosine averages them away.
- Why the score grows with query length and favors long documents, and how the mean version fixes the first problem.
- What unit vectors imply for the score: a sum of cosines bounded by the query length.
- What empty inputs, dimension mismatches, non-finite values, and padding tokens each do to a score.
- What keeping every token costs: storage per document and scoring cost per pair.
- When late interaction is worth its cost, and when pooling is the right answer.
- What this lesson does not cover: training the encoder, building an index, or a production retriever — the textbook names those as the next steps.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can compute a MaxSim score by hand from a similarity matrix.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `maxsim(query, doc)` in [exercise.py](exercise.py): it takes lists of token vectors, returns the sum over query tokens of the maximum dot product over document tokens, and rejects empty or incompatible vectors with `ValueError`.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 63-maxsim

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 63-maxsim --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: build two documents that tie under pooled cosine but differ under MaxSim, and report both scores side by side with the storage cost.
The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
