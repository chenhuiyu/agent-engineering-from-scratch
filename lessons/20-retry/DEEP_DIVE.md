# Jitter, deadlines and idempotency

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Classify transient, permanent and ambiguous-side-effect failures. Full jitter samples uniformly from [0,min(cap,base·2^i)]; a common deadline bounds all attempts. Retry-after may exceed remaining budget. Idempotency keys identify logical operations, not attempts; external reconciliation may be necessary.

## 2. Worked counterexample

base=.2, cap=1 gives delay maxima .2,.4,.8 and expected waits .1,.2,.4. With .5s left, .8s sleep cannot be taken unchanged. Timeout after write may mean success.

## 3. Layered experiment and research

Build virtual-clock retry engine and seeded fake clients; compare fixed/exponential/jittered delay peaks, attempts, final failure class. Add ambiguous write recovery and never retry authorization failure.

Complete the original [exercise](exercise.py) with `python scripts/check.py 20-retry --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Base delay .1s, cap .5s, exponential doubling. What are first four caps? If remaining deadline=.15s before a .4s wait?

<details><summary>Reference answer</summary>

.1,.2,.4,.5 seconds. A .4s sleep cannot fit .15s remaining; cap by residual only if a meaningful next attempt can still fit, otherwise return timeout. Full jitter samples uniformly from zero to each cap.

</details>

**Reference research design**

Use seeded RNG and fake clock to compare fixed, exponential and jitter delays under synchronized failures. Track attempts, total wait, success and peak retry arrivals. Honor server retry hints within shared deadline; cap attempts, avoid retries on permanent errors and verify same idempotency key for writes.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
