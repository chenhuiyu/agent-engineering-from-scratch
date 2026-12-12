# Speculative sampling distribution correction

<!-- landing-page -->

[中文讲义](README.zh-CN.md) · [Previous lesson](../56-prefix-cache/) · [Course home](../../README.md) · [Next lesson](../58-continuous-batching/)

**Level:** L5 (Advanced) · **Suggested time:** 90–180 minutes · **Prerequisites:** [Lesson 18 (sampling)](../18-sampling/) · **Stack:** Python 3.11+ standard library

## Read the full chapter

Start here: **[Textbook: Speculative sampling](TEXTBOOK.md)** — the complete book-style chapter. It starts from a draft that is too eager, separates two distributions into three quantities — accepted, rejected and residual — works one complete example by hand, proves accepted plus residual equals the target exactly, then measures acceptance across four drafts, walks the code line by line, and asks what acceptance buys when the draft grows from one token to a block. It closes with five misunderstandings and exercises Q1–Q5 with full solutions. ([中文完整教材](TEXTBOOK.zh-CN.md))

After this lesson you will be able to explain why a wrong draft cannot bias the target, implement the correction, and judge when speculative sampling actually helps — see Done when below.

![Three steps: draw from q, accept with min(1, p/q), sample the residual](../../docs/diagrams/textbook/57-concept.svg)
*Figure: the correction — draw from the draft q, accept with probability min(1, p/q), and on rejection sample from the residual.*

## Hands-on lab

Implement `correction(p, q)` in [exercise.py](exercise.py): it returns the acceptance mass and the residual (unnormalized), and rejects invalid distributions with `ValueError`. Read [test_lab.py](test_lab.py) first, implement the contract independently, then review [solution.py](solution.py). This is a single-token analytic exercise — it does not implement multi-token draft verification or actual speedup.

```bash
# From the repository root — run the reference checks
python scripts/check.py 57-speculative-sampling
# Check your implementation against the acceptance tests
python scripts/check.py 57-speculative-sampling --exercise
```

After finishing, compare with [solution.py](solution.py) and explain why each branch exists.

**Stretch:** sample from the corrected mixture and compare empirical frequencies to the target with confidence intervals; measure acceptance as draft divergence increases. Extend to a two-step conditional tree and enumerate the sequence oracle.

Then run the experiment in [research.py](research.py): freeze seeds, inputs and budgets, define a baseline and success metrics before comparing, and record failures and all versions.

## Done when

- [ ] I can explain why accepted plus residual equals the target exactly.
- [ ] My `correction(p, q)` passes the provided tests.
- [ ] I added one original counterexample, plus a hand derivation and a reproducible experiment report.
- [ ] I can explain the time/space complexity, assumptions, and production gaps.

## Links

- **Textbook:** [English](TEXTBOOK.md) · [中文](TEXTBOOK.zh-CN.md)
- **Lab:** [Exercise](exercise.py) · [Solution](solution.py) · [Tests](test_lab.py) · [Research code](research.py)
- **More:** [Deep dive](DEEP_DIVE.md) · [Research notebook](research.ipynb)
- **Further reading:** [Speculative decoding paper](https://arxiv.org/abs/2211.17192)
