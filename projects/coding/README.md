# Repository navigation and guarded code edit agent

[中文](README.zh-CN.md) · [Project index](../README.md) · [Code](../coding.py) · [Tests](../test_coding.py)

## Scenario and boundaries

Inspect an in-memory fixture, identify a function, propose an exact revision-bound replacement and validate syntax by parsing. The demo never runs generated code; syntax validity is not correctness.

## Architecture

```
index → read revision → guarded edit → syntax check
```

The shared [bounded runtime](../runtime.py) validates exact tool fields and types, enforces a step budget, records errors and emits an auditable trace. Policies and tools are trusted deterministic teaching code. Live models, real data and production deployment are not implemented.

## Run and validate

```bash
python -m projects.demo coding
python -m unittest projects.test_coding -v
```

Reject stale hashes and ambiguous matches; return syntax-checked code only.

## Extension

Replace the policy with a live-model adapter while keeping tool allowlists and trusted authorization; add held-out tasks, fault injection and regression evaluation. Test real side effects in isolated environments with bound approvals. Report traces, failure categories, measured latency and versions; never present simulation results as real model metrics.
