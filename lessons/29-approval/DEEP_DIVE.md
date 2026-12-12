# Canonicalization, replay and approval scope

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

An approval authorizes a particular actor, resource, operation and canonical parameter set for a bounded time, not any similar model proposal. A one-use nonce must be consumed atomically with the authorized local effect or reserved through a durable protocol. Hashes provide binding, not authentication; signatures or trusted storage establish authenticity. Canonicalize only documented equivalent representations.

## 2. Worked counterexample

Approval for 100 cents to A cannot approve 100 dollars, B, or a second invocation. Sorting JSON keys may preserve object semantics but converting 1.00 to 1 can change a contract with typed money representations.

## 3. Layered experiment and research

Test actor/tenant/amount substitution, expiration boundary and parallel redemption of one nonce in a local DB. Compare check-then-use and atomic consume; require at most one authorized effect and explicit reconciliation for ambiguous external failure.

Complete the original [exercise](exercise.py) with `python scripts/check.py 29-approval --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** A user approves transfer amount 10 to recipient X; model changes amount to20. Can original token be reused?

<details><summary>Reference answer</summary>

No. Canonical parameter digest changes; request a new approval. A reused token after consumption must be rejected or mapped to the same idempotent operation receipt, never a new effect. Expiry is checked using trusted time.

</details>

**Reference research design**

Generate fake approvals and alter one binding at a time (actor, resource, args, expiry, operation). Compare unbound approval versus exact binding, assert only authorized effect. Use a transaction for concurrent consumption; model cancellation and uncertain external result separately. Log approval reference, not sensitive credentials.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
