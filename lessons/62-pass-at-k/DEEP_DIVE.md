# Combinatorics, estimators and dependence

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Given n sampled candidates with c correct, the fraction of k-subsets containing no correct is C(n−c,k)/C(n,k); pass@k estimator is 1 minus this ratio, with zero ratio if n−c<k. Product over j=0..k−1 of (n−c−j)/(n−j) avoids huge binomial integers. Under iid sampling it estimates probability of ≥1 correct in k draws; task-level averaging differs from pooling candidates.

## 2. Worked counterexample

n=5,c=2,k=2: no correct=3/5×2/4=.3, pass=.7. Plug-in 1−(1−c/n)^k=.64 is a different estimator. With c=0 all valid k return0.

## 3. Layered experiment and research

Enumerate all k-subsets for small n and compare product formula, test c=0/n and k=n. Simulate independent vs shared-latent correlated completions; compare estimator to held-out repeated k trials. Report task-level macro average, sample count and test coverage, not pass@k as solved-by-one accuracy.

Complete the original [exercise](exercise.py) with `python scripts/check.py 62-pass-at-k --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** n=5,c=2,k=2. Compute estimate. Compare selecting one uniformly.

<details><summary>Reference answer</summary>

1−C(3,2)/C(5,2)=1−3/10=.7; random one success2/5=.4. Oracle best-of-two does not guarantee a learned verifier achieves .7. Avoid naive 1−(1−c/n)^k when computing finite-sample estimator.

</details>

**Reference research design**

Enumerate all k-subsets for small n and compare formula, test c=0,c=n,k=n and invalid k>n. Evaluate fixed candidate pools with actual verifier, report oracle availability, selected correctness and generation budget. Group uncertainty by task, not treating all completions as independent tasks.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
