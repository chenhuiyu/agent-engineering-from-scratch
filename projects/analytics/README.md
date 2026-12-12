# Data analysis agent with typed queries

[中文](README.zh-CN.md) · [Project index](../README.md) · [Code](../analytics.py) · [Tests](../test_analytics.py)

## Scenario and boundaries

The agent selects a metric, retrieves aggregate rows with an allowlisted query and computes a denominator-aware rate. No arbitrary SQL or generated Python execution is permitted.

## Architecture

```
metric definition → aggregate query → denominator check → answer
```

The shared [bounded runtime](../runtime.py) validates exact tool fields and types, enforces a step budget, records errors and emits an auditable trace. Policies and tools are trusted deterministic teaching code. Live models, real data and production deployment are not implemented.

## Run and validate

```bash
python -m projects.demo analytics
python -m unittest projects.test_analytics -v
```

The weighted rate must differ from unweighted averaging; zero denominator abstains.

## Extension

Replace the policy with a live-model adapter while keeping tool allowlists and trusted authorization; add held-out tasks, fault injection and regression evaluation. Test real side effects in isolated environments with bound approvals. Report traces, failure categories, measured latency and versions; never present simulation results as real model metrics.
