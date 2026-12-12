# Agent Engineering from Scratch

[English](README.md) · [简体中文](README.zh-CN.md)

**Learn AI agents by building them, not just by importing them.**

v0.8 · 100 bilingual hands-on labs · Python 3.11+ · offline-first

For readers with zero programming or agent experience, with deeper mathematics and production-system tracks for experienced engineers. Expert outcomes require independent practice. Labs are teaching components, not production services.

![Course map: six phases from systems foundations to architecture, feeding four capstones](docs/diagrams/mermaid/readme-overview.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A[L0 Systems] --> B[L1 LLM apps] --> C[L2 Runtime] --> D[L3 Context and memory] --> E[L4 Production] --> F[L5 Architecture]
    C --> G[Support capstone]
    D --> H[Knowledge capstone]
    E --> I[Durable workflow capstone]
    F --> J[Research and release capstone]
```

</details>

## New to agents? Start here

**[Zero-experience onboarding: Python, terminal and first program](textbook/START.md)** · [Textbook edition (first 12 chapters)](textbook/README.md)

First pass: intuition, worked examples and code. Second pass: derivations, counterexamples and research. No API key or GPU needed. All 100 existing lessons have deep dives; expanded textbook chapters and additional research notebooks currently cover 12 lessons.

## Deep dives for all 100 lessons

[Full advanced reading catalog](docs/DEEP_DIVES.md) · Every lesson now has a bilingual companion with first principles, worked counterexamples, extension experiments and design review. Existing diagrams, labs and notebooks are preserved.

## Quickstart

Download or clone, then run from the project root. The exercise mode intentionally fails until the learner implements the stubs.

```bash
python scripts/check.py
python scripts/check.py 02-http-pagination --exercise
python capstone/demo.py
```

Each lesson has `exercise.py` (stubs to implement), `solution.py` (reference implementation) and `test_lab.py` (checks run by `scripts/check.py`). Eight core lessons ship a runnable Jupyter notebook; 12 textbook chapters additionally have research notebooks. The core notebooks are — marked 📓 in the catalog below, each opens in Colab from the lesson page.

## Paper reading and reproduction

[50 bilingual paper reading cards and reproduction protocols](papers/README.md) (full replications not run).

## Advanced algorithms and systems (18 labs)

[Agent RL, inference optimization, coding agents, search and constrained decoding](docs/ADVANCED.md).

## 12 end-to-end projects

[Runnable offline project catalog](projects/README.md) (teaching baselines, not live-model or production services).

## Benchmarks and ablations

[Public SciFact and component experiments](benchmarks/README.md) (results produced by a reproducible workflow).

## Expert systems and mechanisms (36 labs)

[LLM math, RL, search, memory, retrieval, evaluation, coding agents, multimodal and production reliability](docs/MASTERY.md). 100 labs total; follow the catalogs and prerequisite links.

[First measured benchmark results](benchmarks/RESULTS.md) · [CI run](https://github.com/chenhuiyu/agent-engineering-from-scratch/actions/runs/48977741397)

## Catalog

Study in the order below; numeric IDs are stable. [Study plan](docs/STUDY_GUIDE.md) · [Resources](docs/RESOURCES.md) · [Foundations](docs/foundations/README.md) · [Expert studies](docs/EXPERT.md) · [Capstones](capstone/README.md)

### L0 · Programming and systems foundations

![Python data structures: the building blocks of an agent runtime](docs/diagrams/mermaid/01-python-data.svg)

| Lesson | What you build / learn |
|---|---|
| [01. Python for agent engineers](lessons/01-python-data/README.md) · [Deep dive](lessons/01-python-data/DEEP_DIVE.md) | Structured messages, typed records, JSON and error handling: the Python an agent runtime is built from. |
| [02. HTTP, APIs and cursor pagination](lessons/02-http-pagination/README.md) · [Deep dive](lessons/02-http-pagination/DEEP_DIVE.md) · [📓 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/02-http-pagination/notebook.ipynb) | Methods, status codes and cursor pagination for reliable API clients. |
| [03. Async I/O and bounded concurrency](lessons/03-async-resilience/README.md) · [Deep dive](lessons/03-async-resilience/DEEP_DIVE.md) · [📓 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/03-async-resilience/notebook.ipynb) | asyncio, semaphores and timeouts without stalling the event loop. |
| [39. SQL transactions and atomic state changes](lessons/39-sql-transactions/README.md) · [Deep dive](lessons/39-sql-transactions/DEEP_DIVE.md) | One commit or rollback for decision plus budget debit; conditional UPDATEs and operation IDs. |

### L1 · LLM application engineering

![LLM foundations: tokens, probabilities and structured outputs](docs/diagrams/mermaid/04-llm-foundations.svg)

| Lesson | What you build / learn |
|---|---|
| [18. Numerical stability and sampling](lessons/18-sampling/README.md) · [Deep dive](lessons/18-sampling/DEEP_DIVE.md) | Stable softmax, temperature and nucleus sampling. |
| [04. LLMs, tokens and structured outputs](lessons/04-llm-foundations/README.md) · [Deep dive](lessons/04-llm-foundations/DEEP_DIVE.md) · [📓 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/04-llm-foundations/notebook.ipynb) | Autoregressive prediction, tokenization and schema-constrained outputs. |
| [19. Streaming responses and event assembly](lessons/19-streaming/README.md) · [Deep dive](lessons/19-streaming/DEEP_DIVE.md) | Buffering partial chunks into complete events with an explicit done signal. |
| [20. Deadlines, retries and jitter](lessons/20-retry/README.md) · [Deep dive](lessons/20-retry/DEEP_DIVE.md) | Classified retries, exponential backoff with jitter under one monotonic deadline. |

### L2 · Agent runtime and orchestration

![The agent loop: observe, act, stop](docs/diagrams/agent-loop.svg)

| Lesson | What you build / learn |
|---|---|
| [05. Tool calling and typed contracts](lessons/05-tool-calling/README.md) · [Deep dive](lessons/05-tool-calling/DEEP_DIVE.md) | A registry of named, validated tools; the model proposes, code decides. |
| [06. The agent loop: observe, act, stop](lessons/06-agent-loop/README.md) · [Deep dive](lessons/06-agent-loop/DEEP_DIVE.md) · [📓 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/06-agent-loop/notebook.ipynb) | The observe–act loop with explicit termination and a step budget. |
| [07. Workflows, routing and planning](lessons/07-workflows-planning/README.md) · [Deep dive](lessons/07-workflows-planning/DEEP_DIVE.md) | Chaining, routing, fan-out and DAG planning with validated dependencies. |
| [11. MCP and interoperability](lessons/11-mcp/README.md) · [Deep dive](lessons/11-mcp/DEEP_DIVE.md) | JSON-RPC envelopes, lifecycle and capability negotiation behind MCP. |
| [12. Multi-agent routing and handoffs](lessons/12-multi-agent/README.md) · [Deep dive](lessons/12-multi-agent/DEEP_DIVE.md) | Specialized roles, routers and handoffs with a single owner for side effects. |

### L3 · Context, retrieval and memory

![The RAG pipeline: ingest once, retrieve every query](docs/diagrams/rag-pipeline.svg)

| Lesson | What you build / learn |
|---|---|
| [08. Context engineering and budgeting](lessons/08-context-engineering/README.md) · [Deep dive](lessons/08-context-engineering/DEEP_DIVE.md) | What enters each model call, and how to budget for it. |
| [09. Embeddings, retrieval and RAG](lessons/09-rag-retrieval/README.md) · [Deep dive](lessons/09-rag-retrieval/DEEP_DIVE.md) · [📓 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/09-rag-retrieval/notebook.ipynb) | Sparse, dense and hybrid retrieval feeding grounded generation. |
| [21. Chunking, indexing and provenance](lessons/21-chunking/README.md) · [Deep dive](lessons/21-chunking/DEEP_DIVE.md) | Overlapping chunks that keep source, offsets and version. |
| [22. Lexical retrieval with BM25](lessons/22-bm25/README.md) · [Deep dive](lessons/22-bm25/DEEP_DIVE.md) | IDF, term saturation and length normalization for exact-term search. |
| [23. Hybrid search and reciprocal rank fusion](lessons/23-hybrid/README.md) · [Deep dive](lessons/23-hybrid/DEEP_DIVE.md) | RRF merges sparse and dense rankings without comparing raw scores. |
| [24. Recall, MRR and nDCG](lessons/24-retrieval-metrics/README.md) · [Deep dive](lessons/24-retrieval-metrics/DEEP_DIVE.md) | Retrieval metrics with a declared policy for empty ground truth. |
| [10. Session and long-term memory](lessons/10-memory/README.md) · [Deep dive](lessons/10-memory/DEEP_DIVE.md) | Working, episodic, semantic and procedural memory with provenance and deletion. |
| [25. Versioned memory and conflict resolution](lessons/25-memory-versioning/README.md) · [Deep dive](lessons/25-memory-versioning/DEEP_DIVE.md) | Optimistic concurrency: versioned writes, explicit conflicts, merge or reject. |
| [26. Context compaction and evidence preservation](lessons/26-compaction/README.md) · [Deep dive](lessons/26-compaction/DEEP_DIVE.md) | Compaction that keeps goals, decisions and references to original evidence. |
| [37. Evidence grounding and citation validation](lessons/37-grounding/README.md) · [Deep dive](lessons/37-grounding/DEEP_DIVE.md) | Citations that point to accessible sources and actually support the claim. |
| [43. Memory lineage, deletion and derived artifacts](lessons/43-memory-lineage/README.md) · [Deep dive](lessons/43-memory-lineage/DEEP_DIVE.md) | Deletion impact as a transitive closure over the derivation graph. |

### L4 · Reliable and secure production systems

![Production topology: one owner per irreversible side effect](docs/diagrams/production-topology.svg)

| Lesson | What you build / learn |
|---|---|
| [13. Harnesses, checkpoints and idempotency](lessons/13-harness/README.md) · [Deep dive](lessons/13-harness/DEEP_DIVE.md) · [📓 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/13-harness/notebook.ipynb) | The runtime around the model: durable state, idempotency keys, recovery. |
| [27. Durable workflow checkpoints](lessons/27-checkpoint/README.md) · [Deep dive](lessons/27-checkpoint/DEEP_DIVE.md) | Persist after success so a crash resumes instead of restarting. |
| [28. Transactional outbox and deduplication](lessons/28-outbox/README.md) · [Deep dive](lessons/28-outbox/DEEP_DIVE.md) | Business change and outbox event in one transaction; at-least-once delivery. |
| [16. Security, permissions and human approval](lessons/16-security/README.md) · [Deep dive](lessons/16-security/DEEP_DIVE.md) | Prompt-injection defense: permissions enforced outside the model. |
| [29. Approval binding and replay protection](lessons/29-approval/README.md) · [Deep dive](lessons/29-approval/DEEP_DIVE.md) | Approvals bound to actor, action, canonical arguments, expiry and nonce. |
| [30. Tenant isolation and retrieval ACLs](lessons/30-tenant-isolation/README.md) · [Deep dive](lessons/30-tenant-isolation/DEEP_DIVE.md) | Authorization enforced before ranking, not after generation. |
| [17. Production serving and reliability](lessons/17-production/README.md) · [Deep dive](lessons/17-production/DEEP_DIVE.md) | Liveness vs readiness, deadlines, circuit breakers and load limits. |
| [31. Token bucket and admission control](lessons/31-rate-limit/README.md) · [Deep dive](lessons/31-rate-limit/DEEP_DIVE.md) | Refill-rate admission that allows bursts and denies the rest. |
| [32. Cost budgets and reservations](lessons/32-budget/README.md) · [Deep dive](lessons/32-budget/DEEP_DIVE.md) | Reserve worst-case cost before a call, settle with actual usage after. |
| [15. Tracing, metrics and debugging](lessons/15-observability/README.md) · [Deep dive](lessons/15-observability/DEEP_DIVE.md) · [📓 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/15-observability/notebook.ipynb) | Logs, metrics and traces that connect spans within a request. |
| [38. Bounded queues and backpressure](lessons/38-backpressure/README.md) · [Deep dive](lessons/38-backpressure/DEEP_DIVE.md) | Little's Law, bounded admission and explicit rejection under overload. |
| [40. Deterministic replay and event-sourced execution](lessons/40-deterministic-replay/README.md) · [Deep dive](lessons/40-deterministic-replay/DEEP_DIVE.md) | Rebuild state by folding an ordered event history; record nondeterminism, never re-execute it. |
| [41. Worker leases and fencing tokens](lessons/41-fencing-tokens/README.md) · [Deep dive](lessons/41-fencing-tokens/DEEP_DIVE.md) | Monotonic fencing tokens reject writes from stale workers after a lease expires. |
| [42. Prompt injection and authority boundaries](lessons/42-authority-boundaries/README.md) · [Deep dive](lessons/42-authority-boundaries/DEEP_DIVE.md) | Tool output is data, not authorization; the runtime is the reference monitor. |
| [44. Trace sampling and unbiased metrics](lessons/44-trace-sampling/README.md) · [Deep dive](lessons/44-trace-sampling/DEEP_DIVE.md) | Head vs tail sampling; Horvitz–Thompson weighting restores unbiased rates. |

### L5 · Evaluation, optimization and architecture

![Evaluation: measure the task, not the eloquence](docs/diagrams/mermaid/14-evaluation.svg)

| Lesson | What you build / learn |
|---|---|
| [14. Evaluation and regression testing](lessons/14-evaluation/README.md) · [Deep dive](lessons/14-evaluation/DEEP_DIVE.md) · [📓 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/14-evaluation/notebook.ipynb) | Golden datasets, held-out cases, task success measured separately from eloquence. |
| [33. Paired evaluation and bootstrap intervals](lessons/33-paired-evals/README.md) · [Deep dive](lessons/33-paired-evals/DEEP_DIVE.md) | Same-task comparisons with bootstrap intervals over paired differences. |
| [34. Trajectory evaluation and state-based checks](lessons/34-trace-evals/README.md) · [Deep dive](lessons/34-trace-evals/DEEP_DIVE.md) | Judge the trace and end state, not just the fluent final answer. |
| [35. Canary rollout and release guardrails](lessons/35-release-gates/README.md) · [Deep dive](lessons/35-release-gates/DEEP_DIVE.md) | Small-cohort canaries with monitoring, rollback and predefined gates. |
| [36. Model cascades and quality-cost frontiers](lessons/36-model-routing/README.md) · [Deep dive](lessons/36-model-routing/DEEP_DIVE.md) | Cheap model first, escalate on uncertainty; Pareto frontiers in quality, latency and cost. |
| [45. Calibrated confidence and selective prediction](lessons/45-calibration-abstention/README.md) · [Deep dive](lessons/45-calibration-abstention/DEEP_DIVE.md) | Brier score, coverage and selective risk; fit thresholds on validation only. |
| [46. Evaluation leakage and grouped holdouts](lessons/46-grouped-eval-splits/README.md) · [Deep dive](lessons/46-grouped-eval-splits/DEEP_DIVE.md) | Split by group ID, not by row, so near-duplicates never cross the train/test boundary. |

## Foundations

Longer readings to use before the corresponding labs. Each explains concepts, worked examples, boundary cases and additional exercises, split into parts of under 150 lines — start with part 1, which lists all parts.

![LLM foundations: prediction is the whole trick; the rest is scaffolding](docs/diagrams/mermaid/foundations-03-llm.svg)

| Reading | What it covers |
|---|---|
| [Python foundations, part 1](docs/foundations/01-python.md) | From a request to a reliable function: data structures, types, validation and authorization points for lessons 1–3. |
| [Python foundations, part 2](docs/foundations/01-python-part-2.md) | Aliasing traps: mutable default arguments and shared history lists that silently grow. |
| [Python foundations, part 3](docs/foundations/01-python-part-3.md) | Deterministic tests as contracts: inject dependencies instead of live API calls. |
| [HTTP, APIs, databases and async I/O, part 1](docs/foundations/02-http.md) | Methods, status codes and pagination for lessons 2–3, with idempotency and tenant isolation returning later. |
| [HTTP, APIs, databases and async I/O, part 2](docs/foundations/02-http-part-2.md) | Retry only transient failures; a timeout does not prove a write failed; backoff with jitter. |
| [HTTP, APIs, databases and async I/O, part 3](docs/foundations/02-http-part-3.md) | Rows, primary keys, indexes and transactions; parameterized queries, never string interpolation. |
| [LLM foundations, part 1](docs/foundations/03-llm.md) | An LLM predicts the next piece of text; everything else is scaffolding around that prediction. |
| [LLM foundations, part 2](docs/foundations/03-llm-part-2.md) | Scaled dot-product attention, KV cache and context windows — and why a window is not a database. |
| [LLM foundations, part 3](docs/foundations/03-llm-part-3.md) | Prompting plus context engineering: change one variable at a time against fixed eval cases. |
| [Retrieval, embeddings, RAG and memory foundations, part 1](docs/foundations/04-retrieval.md) | Retrieve, then generate from evidence: RAG, and memory as retrieval over time. |
| [Retrieval, embeddings, RAG and memory foundations, part 2](docs/foundations/04-retrieval-part-2.md) | Ingestion to grounded answer: BM25, dense, hybrid, RRF, rerankers and ANN trade-offs. |
| [Retrieval, embeddings, RAG and memory foundations, part 3](docs/foundations/04-retrieval-part-3.md) | Recall, MRR and nDCG, groundedness, abstention without evidence, retrieval ACLs before ranking. |
| [Production foundations, part 1](docs/foundations/05-production.md) | "Production" means it keeps running for real users when things go wrong — and you can prove it. |
| [Production foundations, part 2](docs/foundations/05-production-part-2.md) | SLIs, SLOs and latency percentiles; baseline first, synthetic demos prove nothing. |

## Basics

Plain-language on-ramps for the prerequisites each foundations reading assumes. One idea at a time, each with a tiny example. If a concept already feels obvious, skip it — the foundations page is where the course really starts.

![The building blocks of a program: variables, functions, lists and dicts, JSON, errors and tests](docs/diagrams/mermaid/basics-python-basics-1.svg)

| Page | What it covers |
|---|---|
| [Python basics](docs/basics/python-basics.md) | The on-ramp to Python foundations: one idea at a time, each with a tiny runnable example. |
| [HTTP basics](docs/basics/http-basics.md) | The on-ramp to HTTP foundations: requests, responses and status codes. |
| [LLM basics](docs/basics/llm-basics.md) | Tokens, probability distributions and sampling, with no assumed background. |
| [Retrieval basics](docs/basics/retrieval-basics.md) | Vectors, embeddings and similarity, with no assumed background. |
| [Production basics](docs/basics/production-basics.md) | Latency, throughput, percentiles and SLOs, in plain language. |

## Interview bank

60 questions with answer outlines, plus mock-interview plans. Start at the [landing page](docs/INTERVIEW.md).

![Coding drills map: correctness under failure (6 questions)](docs/diagrams/mermaid/interview-coding-map-correctness.svg)

![Coding drills map: retrieval and ranking (3 questions)](docs/diagrams/mermaid/interview-coding-map-retrieval.svg)

![Coding drills map: agent runtime — loop and context (4 questions)](docs/diagrams/mermaid/interview-coding-map-runtime-loop.svg)

![Coding drills map: agent runtime — tools and streaming (3 questions)](docs/diagrams/mermaid/interview-coding-map-runtime-tools.svg)

![Coding drills map: evaluation and observability (4 questions)](docs/diagrams/mermaid/interview-coding-map-eval.svg)

| Part | What it covers |
|---|---|
| [Interview bank — how to use it](docs/INTERVIEW.md) | Drill formats and a 90-minute mock plan: coding, design, troubleshooting and FDE discussion. |
| [A. Coding — 20 questions](docs/interview-coding.md) | Short questions on Python, HTTP, retrieval, loops and tooling, each with an answer outline. |
| [B. System design — 20 questions](docs/interview-system-design.md) | Design a customer-service agent, a research agent, a platform, a memory system, evals and more. |
| [C. Troubleshooting — 10 questions](docs/interview-troubleshooting.md) | Diagnose a doubled p95, a looping agent, a tenant leak, a cost spike and other production symptoms. |
| [D. FDE-style scenarios — 10 questions](docs/interview-fde.md) | Scope a pilot, push back on impossible requirements and handle a client incident. |

## Capstone and study help

![Capstone: a customer support agent](docs/diagrams/mermaid/capstone.svg)

| Item | What it is |
|---|---|
| [Capstone: a customer support agent](capstone/README.md) | Build a local support agent from components, not a framework: deterministic simulator, synthetic order store, explicit tenant authorization. |
| [24-week mastery path](docs/STUDY_GUIDE.md) | Study plan: 8–12 hours a week, approximately 192–288 hours, following curriculum order rather than numeric IDs. |
| [Expert studies and architecture design](docs/EXPERT.md) | Research and design assignments: RFCs, experiments and architecture studies, not production systems. |
| [Annotated learning resources](docs/RESOURCES.md) | Official textbooks, papers and engineering blogs; pin current official API and protocol versions. |

## Projects and contributing

[Interview drills](docs/INTERVIEW.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

All data is synthetic. Core labs require no API key. Optional live model example requires a network and key and is not live-tested. Licensed under the [MIT License](LICENSE).
