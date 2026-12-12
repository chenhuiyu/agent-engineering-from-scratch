# Reservations, settlement and uncertain usage

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Budget enforcement needs atomic reserve-before-call, settle actual cost and release unused reservation. Invariant: spent+reserved≤limit, unless the provider can exceed the estimated upper bound; in that case reconcile explicitly and stop further calls. Use integer smallest currency units or exact Decimal, not binary float for accounting. Timeouts may still bill usage.

## 2. Worked counterexample

Budget 100, two requests each reserve 70: only one may start. It settles 40, releasing 30; remaining 60 cannot admit another 70. Timeout cannot blindly refund all reserved credit.

## 3. Layered experiment and research

Implement transaction-backed reservations with operation IDs and virtual usage receipts; inject duplicate settlement, overrun and unknown usage. Compare pessimistic reserve vs optimistic accounting; report utilization, denied calls and invariant violations.

Complete the original [exercise](exercise.py) with `python scripts/check.py 32-budget --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Remaining money 10, two workers each reserve6 simultaneously. What should happen?

<details><summary>Reference answer</summary>

At most one succeeds if reservation is atomic; remaining4 cannot fund second. Later settle actual usage, release unused reservation, record failures/overages rather than hiding them. Rejected work must not start.

</details>

**Reference research design**

Compare check-then-run versus transactional reserve/settle in a fake ledger with interleaved workers. Assert conservation (spent+reserved+available=cap under no overage), nonnegative remaining and idempotent settlement. Include cancellation, crash and estimate error; enforce hard external limits where possible.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
