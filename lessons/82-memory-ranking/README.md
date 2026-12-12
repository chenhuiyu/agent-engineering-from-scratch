<!-- landing-page -->
# Memory ranking: relevance, importance, and decay

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L3 · **Suggested time:** 90–180 min with the exercises · **Prerequisites:** Lesson 81 (memory TTL), especially expiry and stale reads

## What you will learn

- What relevance, importance, recency, half-life, and a weighted score mean, and how they fit together.
- Why the decay halves every half-life and never reaches zero.
- How one score per memory turns three signals into one order.
- Why a tie is broken by identifier, and why that matters.
- How a newer memory can overcome a relevance gap, and where the flip happens.
- How the flip point is computed from the scores, in weights and in half-life.
- Why equal weights do not mean equal influence without normalization.
- Why a revoked fact can still rank first, and why that needs a hard filter.
- What ranking costs at scale, and why cached rankings go stale.
- How recency-only, relevance-only, weighted sum, and hard filters compare, and when to add each.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can compute two scores and a flip point by hand.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `rank` in [exercise.py](exercise.py): validate settings and signals, score with the weighted sum, and sort by score with the identifier as tie-break.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 82-memory-ranking

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 82-memory-ranking --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: sweep half-life and weights on labeled queries and ablate each signal; report per-type top-k recall and the chosen setting. The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
