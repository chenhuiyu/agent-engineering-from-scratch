# Inclusion probabilities and estimator variance

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Tail sampling oversamples errors/slow traces and biases raw rates. With known population N and inclusion probabilities π_i>0, Horvitz–Thompson rate estimate is (1/N)Σ sampled y_i/π_i; under independent Bernoulli inclusion variance is (1/N²)Σ (1−π_i)y_i²/π_i. A ratio of estimated totals is not generally exactly unbiased. Keep critical counters unsampled.

## 2. Worked counterexample

1000 requests, 20 errors all retained, successes sampled .1. About 98 successes retained, raw error 20/118≈17%, HT error rate 20/1000=2%. Unknown N changes estimator assumptions.

## 3. Layered experiment and research

Monte Carlo fixed population compare uniform, outcome-dependent and zero-probability sampling. Measure raw vs weighted bias/variance, confidence coverage and rare-event stability; explain why zero inclusion cannot be corrected.

Complete the original [exercise](exercise.py) with `python scripts/check.py 44-trace-sampling --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** 1000 requests:100 failures sampled always, 900 successes sampled at .1. Expected sample has 100 failures and90 successes. Is failure rate 52.6%?

<details><summary>Reference answer</summary>

No. In expectation inverse weights give failed total100, success total900, true fraction10%. The ratio of estimated totals is not exactly unbiased in finite samples; report uncertainty. Known positive probabilities and population definition are essential.

</details>

**Reference research design**

Simulate uniform and failure-biased inclusion with fixed seed. Compare naive fraction, weighted totals/ratio and ground truth over repeated trials; report bias and variance, extreme small π and zero-inclusion limitations. Keep privacy filtering separate from sampling.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
