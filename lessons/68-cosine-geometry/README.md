<!-- landing-page -->
# Cosine geometry and normalization

[中文版](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../09-rag-retrieval/README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L1 · **Suggested time:** 90–180 minutes with the exercises · **Prerequisites:** Lesson 09, especially retrieval

## What you will learn

- What a vector, a dot product, an L2 norm, a unit vector, and cosine similarity are, and how they fit together.
- How to compute cosine similarity by hand, and what the division by the norms removes.
- Why positive scaling leaves the cosine unchanged while negative scaling flips its sign.
- Why the squared distance between unit vectors is $2 - 2\cos$, and when cosine, dot product, and Euclidean distance rank the same way.
- Why the cosine always lies between $-1$ and $1$, and when it equals exactly $1$, $0$, or $-1$.
- What a zero vector, a length mismatch, and non-finite values each do to the computation.
- Why the naive norm overflows and underflows, and how scaling by the largest entry fixes both.
- Why the result is clamped into $[-1, 1]$, and what breaks if it is not.
- How to choose between cosine, dot product, and Euclidean distance for a given encoder.
- What this lesson does not cover: training the encoder, or a production vector index — the textbook names those as the next steps.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can compute a cosine by hand and state the angle in degrees.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `cosine(u, v)` in [exercise.py](exercise.py): it returns the normalized dot product, rejects incompatible, non-finite, or zero vectors with `ValueError`, and stays inside $[-1, 1]$.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 68-cosine-geometry

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 68-cosine-geometry --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: rank one query against several documents with cosine and with raw dot product, and report the queries where the two rankings disagree.
The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
