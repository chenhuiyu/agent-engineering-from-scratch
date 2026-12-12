<!-- landing-page -->
# Expected calibration error: does 90 percent mean 90 percent?

[中文讲义](README.zh-CN.md) · [Previous lesson](../84-evidence-cover/) · [Course home](../../README.md) · [Next lesson](../86-mcnemar/)

**Level:** Core · **Suggested time:** 90–180 minutes · **Prerequisites:** Lessons 14 and 45, especially evaluation (Lesson 14) and calibration and abstention (Lesson 45)

## Read the full chapter

Start here: **[Textbook: Expected calibration error — does 90 percent mean 90 percent?](TEXTBOOK.md)** — the complete book-style chapter. It starts from a medical test whose 90 percent means 50 percent, defines the five ideas the chapter rests on (confidence, accuracy, bin, reliability diagram, expected calibration error), computes ECE by hand at one, two, five, and ten bins, proves why splitting a bin never decreases ECE, reads the reliability diagram, and ends with exercises and full solutions. ([中文完整教材](TEXTBOOK.zh-CN.md))

After this lesson you will be able to compute ECE by hand and in code, and say exactly why the binning is part of the measurement — see Done when below. One warning up front: the same predictions score 0.1 with one bin and 0.38 with ten, so an ECE number without a bin count is meaningless.

First pass: Sections 1–4, then the lab; second pass: Sections 5–9, then the deep dive — the mathematics in Sections 6 and 8 is the reason the code in Section 4 looks the way it does.

## What you will learn

- What calibration claims, and how ECE tests that claim bin by bin.
- Why the binning is part of the measurement, not a detail of it.
- Why splitting a bin can never decrease ECE.
- How to read a reliability diagram, and what it shows that ECE hides.
- What Brier score and log loss add beside ECE.
- Why small bins make ECE noisy, and what to report next to any ECE value.
- How equal-mass bins answer a different question from equal-width bins.

## Chapter map

Sections 1–4 build the measurement from five predictions; Sections 5–6 cover failure modes and the proof that splitting a bin never decreases ECE; Sections 7–9 cover the reliability diagram, perfect calibration, and the cost of small bins; Sections 10–13 compare scoring rules, list misunderstandings, work the exercises, and summarize.

The chapter is self-contained: every number in it is computed by hand first, then checked against the code.

## Hands-on lab

Implement `ece(rows, bins)` in [exercise.py](exercise.py), returning the ECE and the per-bin summary, with input validation. Read [test_lab.py](test_lab.py) first, implement the contract without copying the reference solution, then compare with [solution.py](solution.py). Python 3.11+ standard library only.

```bash
# From the repository root — run the reference checks
python scripts/check.py 85-ece
# Check your implementation against the acceptance tests
python scripts/check.py 85-ece --exercise
```

A confidence of exactly 1 lands in the last bin, and a confidence on a boundary belongs to the bin above it — check the edges first if your ECE moves when you reimplement the binning.

**Stretch:** compute ECE, Brier score, and log loss side by side on one dataset and explain which question each score answers, then add a bootstrap interval for the ECE.

## Done when

- [ ] I can explain why splitting a bin never decreases ECE.
- [ ] My exercise passes the provided tests.
- [ ] I added one original counterexample and a hand derivation with a reproducible experiment report.
- [ ] I can describe what is missing for production deployment.
- [ ] I can compute ECE at four different bin counts for the same five predictions.

## Links

- **Textbook:** [English](TEXTBOOK.md) · [中文](TEXTBOOK.zh-CN.md)
- **Lab:** [Exercise](exercise.py) · [Solution](solution.py) · [Tests](test_lab.py)
- **More:** [Deep dive](DEEP_DIVE.md)
- **Further reading:** [On Calibration of Modern Neural Networks (Guo et al.)](https://arxiv.org/abs/1706.04599)
- **Further reading:** [Verified Uncertainty Calibration (Kumar et al.)](https://arxiv.org/abs/1904.01685)
