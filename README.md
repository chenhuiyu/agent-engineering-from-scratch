# Agent Engineering from Scratch

[English](README.md) · [简体中文](README.zh-CN.md)

**Learn AI agents by building them, not just by importing them.**

v0.3 · 46 bilingual hands-on labs · Python 3.11+ · offline-first

For learners with no agent experience; expert-level outcomes require substantial independent production practice. Labs are teaching components, not production services.

```mermaid
graph LR
    A[L0 Systems] --> B[L1 LLM apps] --> C[L2 Runtime] --> D[L3 Context and memory] --> E[L4 Production] --> F[L5 Architecture]
    C --> G[Support capstone]
    D --> H[Knowledge capstone]
    E --> I[Durable workflow capstone]
    F --> J[Research and release capstone]
```

## Quickstart

Download or clone, then run from the project root. The exercise mode intentionally fails until the learner implements the stubs.

```bash
python scripts/check.py
python scripts/check.py 02-http-pagination --exercise
python capstone/demo.py
```

## Curriculum (study in this order; numeric IDs are stable)

[Study plan](docs/STUDY_GUIDE.md) · [Resources](docs/RESOURCES.md) · [Foundations](docs/foundations/) · [Expert studies](docs/EXPERT.md) · [Capstones](capstone/)

### L0 · Programming and systems foundations

- [01. Python for agent engineers](lessons/01-python-data/README.md)

- [02. HTTP, APIs and cursor pagination](lessons/02-http-pagination/README.md)

- [03. Async I/O and bounded concurrency](lessons/03-async-resilience/README.md)

- [39. SQL transactions and atomic state changes](lessons/39-sql-transactions/README.md)

### L1 · LLM application engineering

- [18. Numerical stability and sampling](lessons/18-sampling/README.md)

- [04. LLMs, tokens and structured outputs](lessons/04-llm-foundations/README.md)

- [19. Streaming responses and event assembly](lessons/19-streaming/README.md)

- [20. Deadlines, retries and jitter](lessons/20-retry/README.md)

### L2 · Agent runtime and orchestration

- [05. Tool calling and typed contracts](lessons/05-tool-calling/README.md)

- [06. The agent loop: observe, act, stop](lessons/06-agent-loop/README.md)

- [07. Workflows, routing and planning](lessons/07-workflows-planning/README.md)

- [11. MCP and interoperability](lessons/11-mcp/README.md)

- [12. Multi-agent routing and handoffs](lessons/12-multi-agent/README.md)

### L3 · Context, retrieval and memory

- [08. Context engineering and budgeting](lessons/08-context-engineering/README.md)

- [09. Embeddings, retrieval and RAG](lessons/09-rag-retrieval/README.md)

- [21. Chunking, indexing and provenance](lessons/21-chunking/README.md)

- [22. Lexical retrieval with BM25](lessons/22-bm25/README.md)

- [23. Hybrid search and reciprocal rank fusion](lessons/23-hybrid/README.md)

- [24. Recall, MRR and nDCG](lessons/24-retrieval-metrics/README.md)

- [10. Session and long-term memory](lessons/10-memory/README.md)

- [25. Versioned memory and conflict resolution](lessons/25-memory-versioning/README.md)

- [26. Context compaction and evidence preservation](lessons/26-compaction/README.md)

- [37. Evidence grounding and citation validation](lessons/37-grounding/README.md)

- [43. Memory lineage, deletion and derived artifacts](lessons/43-memory-lineage/README.md)

### L4 · Reliable and secure production systems

- [13. Harnesses, checkpoints and idempotency](lessons/13-harness/README.md)

- [27. Durable workflow checkpoints](lessons/27-checkpoint/README.md)

- [28. Transactional outbox and deduplication](lessons/28-outbox/README.md)

- [16. Security, permissions and human approval](lessons/16-security/README.md)

- [29. Approval binding and replay protection](lessons/29-approval/README.md)

- [30. Tenant isolation and retrieval ACLs](lessons/30-tenant-isolation/README.md)

- [17. Production serving and reliability](lessons/17-production/README.md)

- [31. Token bucket and admission control](lessons/31-rate-limit/README.md)

- [32. Cost budgets and reservations](lessons/32-budget/README.md)

- [15. Tracing, metrics and debugging](lessons/15-observability/README.md)

- [38. Bounded queues and backpressure](lessons/38-backpressure/README.md)

- [40. Deterministic replay and event-sourced execution](lessons/40-deterministic-replay/README.md)

- [41. Worker leases and fencing tokens](lessons/41-fencing-tokens/README.md)

- [42. Prompt injection and authority boundaries](lessons/42-authority-boundaries/README.md)

- [44. Trace sampling and unbiased metrics](lessons/44-trace-sampling/README.md)

### L5 · Evaluation, optimization and architecture

- [14. Evaluation and regression testing](lessons/14-evaluation/README.md)

- [33. Paired evaluation and bootstrap intervals](lessons/33-paired-evals/README.md)

- [34. Trajectory evaluation and state-based checks](lessons/34-trace-evals/README.md)

- [35. Canary rollout and release guardrails](lessons/35-release-gates/README.md)

- [36. Model cascades and quality-cost frontiers](lessons/36-model-routing/README.md)

- [45. Calibrated confidence and selective prediction](lessons/45-calibration-abstention/README.md)

- [46. Evaluation leakage and grouped holdouts](lessons/46-grouped-eval-splits/README.md)

## Projects and contributing

[Interview drills](docs/INTERVIEW.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

All data is synthetic. Core labs require no API key. Optional live model example requires a network and key and is not live-tested. Licensed under the [MIT License](LICENSE).
