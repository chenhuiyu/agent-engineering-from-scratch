# Deficit round robin and work-unit fairness

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

DRR adds quantum Q per active tenant per round, serves FIFO jobs while estimated cost fits deficit, carries unused credit if still backlogged, and resets empty queues. This approximates fair service in work units, not request count. Long-term fairness depends on bounded job costs and accurate estimates; large jobs accumulate credit instead of starving. Weighted quantum implements differentiated shares.

## 2. Worked counterexample

A jobs cost10, B cost1, Q=2. Request RR gives A 10× work per turn; DRR B runs up to2 per round while A accumulates five rounds to run one. Short-term delay may still differ.

## 3. Layered experiment and research

Simulate two persistent tenants with mixed costs and inaccurate estimates; compare FIFO, request RR, DRR and weighted DRR. Measure work share, Jain fairness index, tail wait by tenant and starvation. Add arrivals and deadlines while ensuring idle tenants do not accumulate unlimited credit.

Complete the original [exercise](exercise.py) with `python scripts/check.py 88-fair-queue --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** A jobs cost10,B cost1,Q=2 each round. How long before A first serves? What does request-RR do?

<details><summary>Reference answer</summary>

A accumulates5 rounds; B can serve up to2 per round if backlogged. Request RR alternates one each, so A receives ten times the work per turn. Long-term DRR approximates equal work under assumptions, not equal wait.

</details>

**Reference research design**

Simulate persistent tenants, mixed sizes and arrivals; compare FIFO/request RR/DRR/weighted DRR under actual work. Report shares, Jain index, tail wait and starvation; add cost-estimation error and deadlines. Idle tenants cannot accumulate unlimited credit.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
