# SRE incident triage agent

[中文](README.zh-CN.md) · [Project index](../README.md) · [Code](../incident.py) · [Tests](../test_incident.py)

## Scenario and boundaries

Observe synthetic service metrics, retrieve a matching runbook, and produce a proposed response without executing infrastructure changes. The user must approve actual remediation elsewhere.

## Architecture

```
metrics → classify → runbook → recommendation
```

The shared [bounded runtime](../runtime.py) validates exact tool fields and types, enforces a step budget, records errors and emits an auditable trace. Policies and tools are trusted deterministic teaching code. Live models, real data and production deployment are not implemented.

## Run and validate

```bash
python -m projects.demo incident
python -m unittest projects.test_incident -v
```

Unknown signals must not invent a remediation; this is read-only.

## Extension

Replace the policy with a live-model adapter while keeping tool allowlists and trusted authorization; add held-out tasks, fault injection and regression evaluation. Test real side effects in isolated environments with bound approvals. Report traces, failure categories, measured latency and versions; never present simulation results as real model metrics.
