<!-- landing-page -->
# Trace sampling: why the dashboard's error rate is lying to you

[中文讲义](README.zh-CN.md) · [Previous lesson](../43-memory-lineage/) · [Course home](../../README.md) · [Next lesson](../45-calibration-abstention/)

**Level:** L4 · **Suggested time:** 90–150 minutes · **Prerequisites:** Lesson 15, especially observability (Lesson 15); Lesson 18, sampling · **Python:** standard library only

## Read the full chapter

Start here: **[Textbook: Trace sampling — why the dashboard's error rate is lying to you](TEXTBOOK.md)** — the complete book-style chapter. It starts from a dashboard that reports a 17% error rate on a Monday morning when the true rate is 2%, defines the five ideas the chapter rests on (population, inclusion probability, the Horvitz–Thompson estimator, bias, and variance), builds the weighted estimator one line at a time, explains why dividing by the sampling probability removes the bias, proves the unbiasedness in four lines, measures the variance it costs, and compares four ways to report a rate. ([中文完整教材](TEXTBOOK.zh-CN.md))

After this lesson you will be able to compute a weighted error rate by hand and say exactly why the raw sampled fraction is wrong — see Done when below. One warning up front: a biased rate is not a noisy rate, it is a wrong rate, and the fix is a weight, not a larger sample.

First pass: Sections 1–4, then the lab; second pass: Sections 5–9, then the research experiment in the deep dive — the mathematics in Sections 6 and 8 is the reason the code in Section 4 looks the way it does.

## What you will learn

- The five ideas the chapter rests on: population, inclusion probability, the Horvitz–Thompson estimator, bias, and variance.
- How to compute a Horvitz–Thompson error rate by hand, and why the raw sampled rate is wrong by a factor of 8.5 in the running example.
- Why weighting by $1/p$ is the unique weight that makes the expectation come out right, and which step of the proof fails when $p = 0$.
- How to read the variance formula term by term, and why the running design has zero variance while sampling errors at $p = 0.5$ costs a standard deviation of $0.00447$.
- How to choose between the raw rate, the weighted rate, the ratio of estimated totals, and an unsampled counter — and what each one costs.
- What the estimator deliberately does not do: decide which traces to keep, verify the reported probabilities, or compute a confidence interval.

## Before you start

You should be comfortable with Lesson 15's observability and Lesson 18's sampling, because this lesson assumes traces are sampled with known inclusion probabilities and focuses on what a rate computed from them can prove. If you have not done Lesson 18 yet, do it first: the weighting only makes sense once you know where the probabilities come from and why tail sampling can favor errors.

## Hands-on lab

Implement `estimate_error_rate(sample, population)` in [exercise.py](exercise.py): weight each sampled trace by $1/p$, guard invalid probabilities and a sample larger than the population, and divide by the known population size. Read [test_lab.py](test_lab.py) first, implement the contract without copying the reference solution, then compare with [solution.py](solution.py). Python 3.11+ standard library only.

```bash
# From the repository root — run the reference checks
python scripts/check.py 44-trace-sampling
# Check your implementation against the acceptance tests
python scripts/check.py 44-trace-sampling --exercise
```

The lab computes a weighted rate, not a tracing system or a dashboard. Deciding which traces to keep, storing them, and alerting on the result are separate operations, performed by separate components after this function returns. A quantity that decides incidents belongs in an unsampled counter, not in an estimate — that distinction is the subject of Section 9.

**Stretch:** build a second sampling design with errors kept at $p = 0.5$, run the reference estimator on it, and confirm the standard deviation matches the formula. Then add one original counterexample — for example a design where a zero-probability stratum makes every reporting method fail — and a hand derivation of the variance bound.

Record the baseline first: run the reference checks before you change anything, so a later failure is a change you made and not a broken starting point.

## Done when

- [ ] I can compute the weighted rate for the running example by hand, including why the variance is zero.
- [ ] I can derive the unbiasedness in four lines, and say which step fails when $p = 0$.
- [ ] My exercise passes the provided tests.
- [ ] I added one original counterexample and a hand derivation with a reproducible experiment report.
- [ ] I can describe what is missing for production deployment: verified probabilities, known population size, intervals, and unsampled counters.

## Links

- **Textbook:** [English](TEXTBOOK.md) · [中文](TEXTBOOK.zh-CN.md)
- **Lab:** [Exercise](exercise.py) · [Solution](solution.py) · [Tests](test_lab.py)
- **More:** [Deep dive](DEEP_DIVE.md)

Bring your failing test to the discussion, not just the error message.
