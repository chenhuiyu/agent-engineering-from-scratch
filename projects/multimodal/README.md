# Multimodal evidence routing simulator

[中文](README.zh-CN.md) · [Project index](../README.md) · [Code](../multimodal.py) · [Tests](../test_multimodal.py)

## Scenario and boundaries

Route text, image and audio metadata to explicit modality-specific tools, then merge evidence IDs. The supplied captions/transcripts are fixtures: no visual or audio model is being evaluated.

## Architecture

```
inspect modality → modality tool → evidence merge
```

The shared [bounded runtime](../runtime.py) validates exact tool fields and types, enforces a step budget, records errors and emits an auditable trace. Policies and tools are trusted deterministic teaching code. Live models, real data and production deployment are not implemented.

## Run and validate

```bash
python -m projects.demo multimodal
python -m unittest projects.test_multimodal -v
```

Unknown modality rejects; evidence cites the correct source.

## Extension

Replace the policy with a live-model adapter while keeping tool allowlists and trusted authorization; add held-out tasks, fault injection and regression evaluation. Test real side effects in isolated environments with bound approvals. Report traces, failure categories, measured latency and versions; never present simulation results as real model metrics.
