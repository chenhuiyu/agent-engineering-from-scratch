# Load shedding, breaker and retry amplification

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Production combines admission, isolation, SLOs and rollout. A breaker moves closed/open/half-open based on defined failures and limited probes; it differs from retry/rate-limit. Three layers each trying three times can issue 27 downstream attempts. Readiness signals inability to serve; liveness should not restart all healthy processes during dependency outage.

## 2. Worked counterexample

During overload unconditional retries increase arrival rate and queue latency; rejecting early can preserve critical work at cost of individual success.

## 3. Layered experiment and research

Use fake server capacity and virtual clock to compare no protection, retry-only, breaker+admission. Report accepted success, rejected requests, queue growth and recovery. Define critical versus degradable workloads and rollback criteria.

Complete the original [exercise](exercise.py) with `python scripts/check.py 17-production --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Arrival rate 120/s, service capacity 100/s. What happens to an unbounded queue in 30 seconds under constant rates?

<details><summary>Reference answer</summary>

Backlog grows by 20/s, about 600 requests (ignoring initial transient). Waiting time grows, and retries can further overload. Bound queue, reject or shed load, propagate deadlines, and measure goodput rather than just accepted requests.

</details>

**Reference research design**

Replay normal traffic, bursts and sustained overload with a virtual clock. Compare unbounded and bounded queues with load shedding; report accepted, completed within SLO, rejected, p95, queue peak and recovery time. Roll back on a predefined error-budget burn threshold, not an ad hoc mean.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
