<!-- landing-page -->
# Chunking, indexing and provenance

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 09, especially RAG retrieval

## What you will learn

- What a chunk, a window, a stride, an overlap, and provenance are, and how they fit together.
- How to cut a document into overlapping windows with exact half-open offsets.
- How many chunks a document produces, and what overlap costs in indexed words.
- Why a fact that straddles a boundary cannot be retrieved, and what overlap can and cannot rescue.
- How to choose a window size and overlap by measurement, not by preference.
- Why words are a teaching approximation for tokens, and what changes with the target tokenizer.
- How to test a chunker without any model: the counting contract is checkable from the code alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can count chunks and indexed occurrences by hand for a given size and overlap.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

Work from the repository root so the check script finds the lesson.

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `chunk(doc_id, text, size, overlap)` in [exercise.py](exercise.py): it returns a list of `(doc_id, start, end, text)` tuples in word offsets with exclusive ends, slides by `size - overlap`, stops when a window reaches the end of the document, returns `[]` for an empty document, and rejects `overlap >= size` with `ValueError`.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 21-chunking

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 21-chunking --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: implement structure-aware Markdown chunking and compare recall at fixed token budgets; benchmark Chinese tokenization.
The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
