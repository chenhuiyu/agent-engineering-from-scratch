# Durable workflow with recovery

[中文](README.zh-CN.md) · [Project index](../README.md) · [Code](../durable.py) · [Tests](../test_durable.py)

## Scenario and boundaries

Write named step results into SQLite and resume without redoing a completed local step. The atomic operation covers local writes only, not external API exactly-once effects.

## Architecture

```
load checkpoint → persist missing step → summarize
```

The shared [bounded runtime](../runtime.py) validates exact tool fields and types, enforces a step budget, records errors and emits an auditable trace. Policies and tools are trusted deterministic teaching code. Live models, real data and production deployment are not implemented.

## Run and validate

```bash
python -m projects.demo durable
python -m unittest projects.test_durable -v
```

Use a caller-provided database for restart tests; no external mutations.

## Extension

Replace the policy with a live-model adapter while keeping tool allowlists and trusted authorization; add held-out tasks, fault injection and regression evaluation. Test real side effects in isolated environments with bound approvals. Report traces, failure categories, measured latency and versions; never present simulation results as real model metrics.
