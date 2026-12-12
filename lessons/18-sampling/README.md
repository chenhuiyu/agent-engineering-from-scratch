<!-- landing-page -->
# Numerical stability and sampling

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 04–05, especially model outputs and tool calling

## What you will learn

- What a logit, a softmax distribution, a temperature, and entropy are, and how they fit together.
- How to compute a numerically stable softmax by subtracting the maximum before exponentiating.
- How temperature reshapes a distribution by dividing the gaps between logits, without reordering them.
- How to measure the spread of a distribution with entropy, and what entropy does and does not say.
- How greedy decoding, temperature sampling, top-k, and nucleus (top-p) sampling differ, and when each one fits.
- Why a sharp distribution over a wrong token is still wrong, and why temperature is a policy, not a measurement.
- How the lab's guard clause rejects empty logits, non-finite values, and non-positive temperatures.
- What production adds on top of the teaching distribution: seeded sampling, top-p, and held-out generation evaluation.
- What this lesson does not cover: drawing tokens from the distribution — the textbook names that as the next step.
- How to test a distribution without any model: the overflow case is checkable from the numbers alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can compute a stable softmax and an entropy by hand.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `distribution(logits, temperature=1)` in [exercise.py](exercise.py): it returns normalized probabilities, subtracts the maximum before exponentiating, and rejects invalid inputs with `ValueError`.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 18-sampling

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 18-sampling --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: implement top-p sampling with sorted probabilities and deterministic seeded draws, and compare empirical frequencies with the analytic distribution.
The reference design is in the textbook, §12, Q4–Q5.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
