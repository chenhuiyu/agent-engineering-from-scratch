# Trace sampling and unbiased metrics

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../15-observability/README.md)

**L4 · 90–150 minutes · standard-library Python**

## 1. Why this matters and how it works

Head sampling decides before a trace finishes; tail sampling can preserve errors and slow traces after observing the outcome. Oversampling failures makes the raw sampled error rate biased. For known nonzero inclusion probability p_i, the Horvitz–Thompson total estimates sum(y_i/p_i); divide by the known full population size N for an unbiased rate under the sampling design. A self-normalized ratio uses an estimated denominator and is not generally exactly unbiased. Rare inclusion probabilities inflate variance, so keep unsampled aggregate counters for critical SLOs. This lab analyzes a sampling design, not an OpenTelemetry collector.

## 2. Worked example

For 1000 traces, retain all 20 errors (p=1) and 98 sampled successes (p=.1). The observed sample error rate is 20/118≈16.95%; the design-weighted estimate is 20/1000=2%. Individual realized estimates may fall outside [0,1] when sampling is variable; clipping changes bias.

## 3. Implementation lab

Implement estimate_error_rate(sample, population) where each item is (is_error: bool, inclusion_probability). Validate population and probabilities; return the Horvitz–Thompson estimate without clipping.

Read the [tests](test_lab.py) and implement [exercise.py](exercise.py) before inspecting [solution.py](solution.py).

```bash
python scripts/check.py 44-trace-sampling --exercise
python scripts/check.py 44-trace-sampling
```

## 4. Failure-driven advanced assignment

Use seeded simulations to compare bias and variance for uniform vs outcome-dependent sampling. Derive a variance estimator for independent Bernoulli inclusion, then explain why correlated or adaptive sampling changes assumptions.

## 5. Mastery check

Submit the passing tests, at least one original counterexample, an experiment or failure trace, and a short design review explaining assumptions, trade-offs and limitations. Distinguish what the code proves from production guarantees it does not provide.

## 6. Primary reading

- https://opentelemetry.io/docs/concepts/sampling/

Read the primary source and compare its production contract with the teaching implementation; record the version or access date.
