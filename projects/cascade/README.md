# Cost-aware model cascade

[中文](README.zh-CN.md) · [Project index](../README.md) · [Code](../cascade.py) · [Tests](../test_cascade.py)

## Scenario and boundaries

Use deterministic model simulators, confidence gating and a strict call count. Real confidence requires held-out calibration; this fixture demonstrates routing, not real model superiority.

## Architecture

```
cheap prediction → uncertainty gate → expensive prediction
```

The shared [bounded runtime](../runtime.py) validates exact tool fields and types, enforces a step budget, records errors and emits an auditable trace. Policies and tools are trusted deterministic teaching code. Live models, real data and production deployment are not implemented.

## Run and validate

```bash
python -m projects.demo cascade
python -m unittest projects.test_cascade -v
```

Confident examples avoid escalation; uncertain cases use the second model.

## Extension

Replace the policy with a live-model adapter while keeping tool allowlists and trusted authorization; add held-out tasks, fault injection and regression evaluation. Test real side effects in isolated environments with bound approvals. Report traces, failure categories, measured latency and versions; never present simulation results as real model metrics.
