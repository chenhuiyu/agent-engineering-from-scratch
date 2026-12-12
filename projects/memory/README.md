# Version-aware memory agent

[中文](README.zh-CN.md) · [Project index](../README.md) · [Code](../memory.py) · [Tests](../test_memory.py)

## Scenario and boundaries

Read latest scoped fact, update via compare-and-set only when an explicit expected revision matches, then verify stored state. This models a correction, not arbitrary personal-data retention.

## Architecture

```
read version → compare-and-set → verify
```

The shared [bounded runtime](../runtime.py) validates exact tool fields and types, enforces a step budget, records errors and emits an auditable trace. Policies and tools are trusted deterministic teaching code. Live models, real data and production deployment are not implemented.

## Run and validate

```bash
python -m projects.demo memory
python -m unittest projects.test_memory -v
```

Stale revisions must fail; tenant identity is fixed outside the policy.

## Extension

Replace the policy with a live-model adapter while keeping tool allowlists and trusted authorization; add held-out tasks, fault injection and regression evaluation. Test real side effects in isolated environments with bound approvals. Report traces, failure categories, measured latency and versions; never present simulation results as real model metrics.
