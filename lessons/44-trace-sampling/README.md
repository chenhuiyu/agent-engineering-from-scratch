# Trace sampling and unbiased metrics

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../15-observability/README.md)

**L4 · 90–150 minutes · standard-library Python**

## 1. Why this matters and how it works

Head sampling decides before a trace finishes; tail sampling can preserve errors and slow traces after observing the outcome. Oversampling failures makes the raw sampled error rate biased. For known nonzero inclusion probability p_i, the Horvitz–Thompson total estimates sum(y_i/p_i); divide by the known full population size N for an unbiased rate under the sampling design. A self-normalized ratio uses an estimated denominator and is not generally exactly unbiased. Rare inclusion probabilities inflate variance, so keep unsampled aggregate counters for critical SLOs. This lab analyzes a sampling design, not an OpenTelemetry collector.

Figure: oversampling failures biases the raw rate; weighting by 1/p and dividing by N restores an unbiased estimate.

![Head vs tail sampling and the Horvitz-Thompson fix](../../docs/diagrams/mermaid/44-trace-sampling-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Head sampling: decide before trace ends"] --> B["Tail sampling: keep errors and slow traces"]
    B --> C["Oversampling failures biases raw rate"]
    C --> D["Horvitz-Thompson: sum(y_i / p_i)"]
    D --> E["Divide by known N"]
    E --> F["Unbiased rate under the design"]
    G["Rare p_i"] --> H["Variance inflates"]
    H --> I["Keep unsampled counters for SLOs"]
```
</details>

## 2. Worked example

For 1000 traces, retain all 20 errors (p=1) and 98 sampled successes (p=.1). The observed sample error rate is 20/118≈16.95%; the design-weighted estimate is 20/1000=2%. Individual realized estimates may fall outside [0,1] when sampling is variable; clipping changes bias.

Figure: keeping all 20 errors and 98 of 980 successes makes the sample look 16.95 percent wrong; the design-weighted rate is 2 percent.

![Worked example: naive 16.95 percent vs true 2 percent](../../docs/diagrams/mermaid/44-trace-sampling-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["1000 traces, 20 errors"] --> B["Keep all 20 errors, p=1"]
    A --> C["Sample 98 successes, p=0.1"]
    B --> D["Naive rate: 20/118 = 16.95 percent"]
    C --> D
    B --> E["HT estimate: 20/1000 = 2 percent"]
    C --> E
    E --> F["Weight by 1/p, divide by N"]
```
</details>

## 3. Implementation lab

Implement estimate_error_rate(sample, population) where each item is (is_error: bool, inclusion_probability). Validate population and probabilities; return the Horvitz–Thompson estimate without clipping.

Read the [tests](test_lab.py) and implement [exercise.py](exercise.py) before inspecting [solution.py](solution.py).

```bash
python scripts/check.py 44-trace-sampling --exercise
python scripts/check.py 44-trace-sampling
```

## 4. Failure-driven advanced assignment

Use seeded simulations to compare bias and variance for uniform vs outcome-dependent sampling. Derive a variance estimator for independent Bernoulli inclusion, then explain why correlated or adaptive sampling changes assumptions.

Figure: clipping changes bias, a self-normalized ratio is not exactly unbiased, and correlated sampling breaks the design assumptions.

![What breaks the estimator: clipping, ratios, correlation](../../docs/diagrams/mermaid/44-trace-sampling-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Variable sampling"] --> B["Realized estimate may fall outside 0-1"]
    B --> C["Clipping changes bias"]
    D["Self-normalized ratio"] --> E["Estimated denominator, not exactly unbiased"]
    F["Correlated or adaptive sampling"] --> G["HT assumptions break"]
    C --> H["Validate design, keep counters"]
    E --> H
    G --> H
```
</details>

## 5. Mastery check

Submit the passing tests, at least one original counterexample, an experiment or failure trace, and a short design review explaining assumptions, trade-offs and limitations. Distinguish what the code proves from production guarantees it does not provide.

## 6. Primary reading

- https://opentelemetry.io/docs/concepts/sampling/

Read the primary source and compare its production contract with the teaching implementation; record the version or access date.

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Sampling reduces telemetry volume but can bias estimates. Each event has inclusion probability π_i; inverse-probability weighting estimates a total Σ observed y_i/π_i when inclusion is known and positive. Adaptive error sampling changes observed proportions. Weighting corrects expectation under design assumptions, not missing instrumentation.

### Predict before revealing the answer

**Question:** 1000 requests:100 failures sampled always, 900 successes sampled at .1. Expected sample has 100 failures and90 successes. Is failure rate 52.6%?

<details><summary>Worked answer</summary>

No. In expectation inverse weights give failed total100, success total900, true fraction10%. The ratio of estimated totals is not exactly unbiased in finite samples; report uncertainty. Known positive probabilities and population definition are essential.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def estimate_error_rate(sample, population):
    import math
    if type(population) is not int or population <= 0:
        raise ValueError("positive population required")
    total, count = 0.0, 0
    for error, p in sample:
        if type(error) is not bool or not math.isfinite(p) or not 0 < p <= 1:
            raise ValueError("invalid observation")
        count += 1
        total += int(error) / p
    if count > population:
        raise ValueError("sample exceeds population")
    return total / population
```

</details>

```bash
python scripts/check.py 44-trace-sampling
python scripts/check.py 44-trace-sampling --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Simulate uniform and failure-biased inclusion with fixed seed. Compare naive fraction, weighted totals/ratio and ground truth over repeated trials; report bias and variance, extreme small π and zero-inclusion limitations. Keep privacy filtering separate from sampling.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
