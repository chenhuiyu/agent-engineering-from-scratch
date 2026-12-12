<!-- landing-page -->
# Information theory: entropy, cross-entropy, and the direction of KL

[中文讲义](README.zh-CN.md) · [Previous lesson](../66-masked-nll/) · [Course home](../../README.md) · [Next lesson](../68-cosine-geometry/)

**Level:** Core · **Suggested time:** 90–180 minutes · **Prerequisites:** Lessons 49 and 66, especially the PPO objective (Lesson 49) and masked NLL (Lesson 66)

## Read the full chapter

Start here: **[Textbook: Information theory — entropy, cross-entropy, and the direction of KL](TEXTBOOK.md)** — the complete book-style chapter. It starts from two weather forecasters, one confident and one hedging, defines the five ideas the chapter rests on (distribution, entropy, cross-entropy, KL divergence, support), computes entropy and both KL directions by hand, proves KL is never negative, works through temperature and the chain rule for trajectories, and ends with exercises and full solutions. ([中文完整教材](TEXTBOOK.zh-CN.md))

After this lesson you will be able to compute entropy and KL divergence by hand and in code, and say exactly why KL is not symmetric — see Done when below. One warning up front: KL has a direction, and the price of using the wrong distribution depends on which way round you use it.

First pass: Sections 1–4, then the lab; second pass: Sections 5–9, then the deep dive — the mathematics in Sections 6 and 8 is the reason the code in Section 4 looks the way it does.

## What you will learn

- How entropy, cross-entropy, and KL divergence fit together as one family.
- Why KL divergence has a direction, and what each direction punishes.
- Why KL is never negative, and where equality holds.
- What temperature does to a distribution, read off the entropy curve.
- How the chain rule extends KL divergence from one step to a whole trajectory.
- Why distributions estimated from finite samples need their sample size reported.
- How to convert between nats and bits without mixing the two up.

## Chapter map

Sections 1–4 build the measurement from one pair of distributions; Sections 5–6 cover failure modes and the proof that KL is non-negative; Sections 7–9 cover temperature, the chain rule, and the cost of estimating from samples; Sections 10–13 compare ways to compare distributions, list misunderstandings, work the exercises, and summarize.

The chapter is self-contained: every number in it is computed by hand first, then checked against the code.

## Hands-on lab

Implement `information(p, q)` in [exercise.py](exercise.py), returning the entropy and KL divergence, with input validation. Read [test_lab.py](test_lab.py) first, implement the contract without copying the reference solution, then compare with [solution.py](solution.py). Python 3.11+ standard library only.

```bash
# From the repository root — run the reference checks
python scripts/check.py 67-information-theory
# Check your implementation against the acceptance tests
python scripts/check.py 67-information-theory --exercise
```

A model probability of zero where the true probability is positive makes the KL divergence infinite — and that infinity is the correct answer, returned as a value, not an error.

**Stretch:** sweep temperature on fixed logits and explain the entropy curve, then compute the two-step chain-rule KL from Section 8 by direct enumeration and check the two routes agree.

## Done when

- [ ] I can explain why forward KL and reverse KL are different numbers for the same pair.
- [ ] My exercise passes the provided tests.
- [ ] I added one original counterexample and a hand derivation with a reproducible experiment report.
- [ ] I can describe what is missing for production deployment.
- [ ] I can prove KL is non-negative from one logarithm inequality.

## Links

- **Textbook:** [English](TEXTBOOK.md) · [中文](TEXTBOOK.zh-CN.md)
- **Lab:** [Exercise](exercise.py) · [Solution](solution.py) · [Tests](test_lab.py)
- **More:** [Deep dive](DEEP_DIVE.md)
- **Further reading:** [Elements of Information Theory (Cover & Thomas)](https://www.wiley.com/en-us/Elements+of+Information+Theory%2C+2nd+Edition-p-9780471241959)
- **Further reading:** [A Mathematical Theory of Communication (Shannon, 1948)](https://people.math.harvard.edu/~ctm/home/text/others/shannon/entropy/entropy.pdf)
