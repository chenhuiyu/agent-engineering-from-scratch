# Document extraction and schema validation

[中文](README.zh-CN.md) · [Project index](../README.md) · [Code](../extraction.py) · [Tests](../test_extraction.py)

## Scenario and boundaries

Extract structured fields from a synthetic invoice record, validate exact types and total consistency, then return evidence-backed fields. Real OCR and free-form extraction are not implemented.

## Architecture

```
read fixture → parse record → validate totals → answer
```

The shared [bounded runtime](../runtime.py) validates exact tool fields and types, enforces a step budget, records errors and emits an auditable trace. Policies and tools are trusted deterministic teaching code. Live models, real data and production deployment are not implemented.

## Run and validate

```bash
python -m projects.demo extraction
python -m unittest projects.test_extraction -v
```

Malformed or inconsistent totals must not be accepted.

## Extension

Replace the policy with a live-model adapter while keeping tool allowlists and trusted authorization; add held-out tasks, fault injection and regression evaluation. Test real side effects in isolated environments with bound approvals. Report traces, failure categories, measured latency and versions; never present simulation results as real model metrics.
