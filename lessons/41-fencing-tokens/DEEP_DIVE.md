# Leases versus downstream fencing

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

A lease is time-bounded permission from a coordinator; a paused worker may continue after expiration. Fencing issues monotonically increasing tokens, and the protected resource atomically rejects any token older than its highest accepted token. This stops stale writes after the newer token arrives, not all writes immediately at lease expiry. Idempotency still handles retries of the same token.

## 2. Worked counterexample

A token1 expires, B obtains token2 and writes. A resumes and writes token1: reject. If A writes before B's first downstream write, fencing alone cannot detect expiration.

## 3. Layered experiment and research

Use virtual time and interleavings around expiry, pauses and retries. Compare lease-only, atomic fenced sink and fenced+idempotent sink; count stale and duplicate effects. Explain coordinator monotonic counter persistence and external API limitations.

Complete the original [exercise](exercise.py) with `python scripts/check.py 41-fencing-tokens --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Worker A token7 pauses, B acquires8 and writes. A resumes and writes with7. What is required?

<details><summary>Reference answer</summary>

Resource remembers max accepted generation8 and rejects7. A lease expiry check in A alone is insufficient because its clock or scheduling may be stale. The check and effect must be atomic at resource boundary.

</details>

**Reference research design**

Fake lock service issues increasing generations; interleave expiry, renewal, delayed writes and crash. Compare lease-only vs resource fencing, assert no stale write after newer generation. Include duplicate same-token operations with independent idempotency keys; document unsupported downstream resources.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
