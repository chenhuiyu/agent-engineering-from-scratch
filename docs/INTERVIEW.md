# Interview and design drills

[English](INTERVIEW.md) · [中文](INTERVIEW.zh-CN.md)

## 1. Why cursor instead of offset?

Stable server traversal, concurrent writes, opaque cursor, cycle/limit and snapshot semantics.

## 2. What does an HTTP timeout mean for a write?

Unknown outcome; reconcile before retry; stable idempotency key.

## 3. How is structured output different from authorization?

Shape vs business semantics; trusted identity and external policy.

## 4. When should you avoid agents?

Deterministic workflow for fixed predictable paths, compare accuracy/cost/latency.

## 5. How do you stop an agent loop?

Step/time/cost limits; explicit done and failure; repeated call with progress semantics.

## 6. Why RRF rather than sum raw scores?

Incompatible score scales, rank-based fusion, loss of score magnitude.

## 7. How do you evaluate retrieval?

Labeled queries, recall, MRR/nDCG, slices, independent answer checks.

## 8. How do you handle stale memory?

Provenance, version, timestamp, expiry, conflict resolution, deletion.

## 9. What belongs in a checkpoint?

Task ID, completed steps, inputs, artifacts, version, retry state; external effects reconciliation.

## 10. Can you guarantee exactly-once?

Define transaction boundary, at-least-once delivery and idempotent consumer; external provider limitations.

## 11. How to prevent prompt injection?

Trust boundaries, constrained tools, independent auth, data provenance, approvals; no prompt-only guarantee.

## 12. How to debug increased p95?

Request traces, critical path, queue vs service, model/token mix, cohort and deployment differences.

## 13. How to evaluate a stochastic agent?

Repeated trials, fixed tasks/config, state/trace checks, paired intervals and holdout.

## 14. How to reduce cost without degrading quality?

Measure baseline, routing/cache/context, calibrate thresholds, Pareto frontier, safety constraints.

## 15. Design a multi-tenant support agent.

Discovery, identity, ACL, read/write tools, approvals, state, trace, eval, SLO and rollback.

Coding: choose three labs for 60 minutes without solutions. Design: 45 minutes covering requirements, contracts, architecture, failure, security, evaluation and trade-offs.
