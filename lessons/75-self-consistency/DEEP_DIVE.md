# Voting, correlation and answer normalization

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

For iid binary correctness p and odd n, majority success is Σ_{j>n/2} C(n,j)p^j(1−p)^(n−j). It increases with n when p>.5 under these assumptions; correlated errors can erase gain and p<.5 amplifies wrong majority. Real multi-answer voting has ties, equivalent formats and abstentions; normalize deterministically without leaking labels.

## 2. Worked counterexample

p=.7,n=3: .7³+3×.7²×.3=.784. If all samples share one latent outcome, majority stays .7. Outputs '2','2.0','two' require a declared domain-specific parser, not arbitrary equivalence.

## 3. Layered experiment and research

Simulate iid vs shared-error completions at n=1/3/5/9; compare analytic and empirical success, token cost and abstention. Add numeric normalization and deterministic tie policy; test maliciously ambiguous answers and compare majority with independent verifier at equal budget.

Complete the original [exercise](exercise.py) with `python scripts/check.py 75-self-consistency --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Five independent binary answers each correct with p=.6. Probability majority correct?

<details><summary>Reference answer</summary>

Σ_{j=3..5} C(5,j).6^j.4^(5−j)=.68256. If all answers share a perfectly correlated error, majority correct remains .6. With multiclass answers, plurality differs from binary majority.

</details>

**Reference research design**

Freeze candidate pools and answer normalizer; compare first, plurality, verifier and oracle at matched samples. Sweep sample count and correlation using latent error model, report accuracy, ties, tokens and uncertainty. Do not expose private reasoning as a requirement; evaluate final answers and evidence.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
