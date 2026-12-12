# Evidence-first research agent

[中文](README.zh-CN.md) · [Project index](../README.md) · [Code](../research.py) · [Tests](../test_research.py)

## Scenario and boundaries

Find a source, read the original record, then answer with a source ID. A lexical match is not proof of truth: the answer quotes a trusted local fixture rather than inferring claims.

## Architecture

```
search → read → cited answer
```

The shared [bounded runtime](../runtime.py) validates exact tool fields and types, enforces a step budget, records errors and emits an auditable trace. Policies and tools are trusted deterministic teaching code. Live models, real data and production deployment are not implemented.

## Run and validate

```bash
python -m projects.demo research
python -m unittest projects.test_research -v
```

Search misses must abstain; the source ID must match the observed excerpt.

## Extension

Replace the policy with a live-model adapter while keeping tool allowlists and trusted authorization; add held-out tasks, fault injection and regression evaluation. Test real side effects in isolated environments with bound approvals. Report traces, failure categories, measured latency and versions; never present simulation results as real model metrics.
