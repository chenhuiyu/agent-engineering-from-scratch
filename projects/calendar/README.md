# Scheduling assistant with explicit approval

[中文](README.zh-CN.md) · [Project index](../README.md) · [Code](../calendar.py) · [Tests](../test_calendar.py)

## Scenario and boundaries

Find a common synthetic slot, then create only a local calendar event after an exact trusted approval check. No real calendar connector is called.

## Architecture

```
availability → select → exact approval → local event
```

The shared [bounded runtime](../runtime.py) validates exact tool fields and types, enforces a step budget, records errors and emits an auditable trace. Policies and tools are trusted deterministic teaching code. Live models, real data and production deployment are not implemented.

## Run and validate

```bash
python -m projects.demo calendar
python -m unittest projects.test_calendar -v
```

Missing or mismatched approval must leave the local event store unchanged.

## Extension

Replace the policy with a live-model adapter while keeping tool allowlists and trusted authorization; add held-out tasks, fault injection and regression evaluation. Test real side effects in isolated environments with bound approvals. Report traces, failure categories, measured latency and versions; never present simulation results as real model metrics.
