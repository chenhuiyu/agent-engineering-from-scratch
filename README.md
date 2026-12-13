# Agent Engineering from Scratch

[English](README.md) · [简体中文](README.zh-CN.md)

**Learn AI agents by building them, not just by importing them.**

v0.9 · 100 bilingual lessons · 50 papers · 12 offline projects · 20 notebooks · Python 3.11+

For readers with zero programming or agent experience, with deeper mathematics and production-system tracks for experienced engineers. Expert outcomes require independent practice. Labs are teaching components, not production services.

## How to read this course

- **Lesson page** — click the lesson title in the catalog below. It is a short landing page: what you will learn, how to run the lab, and links. The teaching content is not here.
- **Full textbook chapter** — click **[Textbook]** in the same catalog row. That is the complete book-style chapter: motivation, concepts built step by step, worked examples, math with every symbol explained, and exercises with full solutions. English: `TEXTBOOK.md`. Chinese: `TEXTBOOK.zh-CN.md`.
- All 100 lessons now have complete bilingual textbook files. The full chapter index:

- [1. Python for agent engineers](lessons/01-python-data/TEXTBOOK.md) · [中文](lessons/01-python-data/TEXTBOOK.zh-CN.md)
- [2. HTTP, APIs and cursor pagination](lessons/02-http-pagination/TEXTBOOK.md) · [中文](lessons/02-http-pagination/TEXTBOOK.zh-CN.md)
- [3. Async I/O and bounded concurrency](lessons/03-async-resilience/TEXTBOOK.md) · [中文](lessons/03-async-resilience/TEXTBOOK.zh-CN.md)
- [4. LLMs, tokens and structured outputs](lessons/04-llm-foundations/TEXTBOOK.md) · [中文](lessons/04-llm-foundations/TEXTBOOK.zh-CN.md)
- [5. Tool calling and typed contracts](lessons/05-tool-calling/TEXTBOOK.md) · [中文](lessons/05-tool-calling/TEXTBOOK.zh-CN.md)
- [6. The agent loop: observe, act, stop](lessons/06-agent-loop/TEXTBOOK.md) · [中文](lessons/06-agent-loop/TEXTBOOK.zh-CN.md)
- [7. Workflows, routing and planning](lessons/07-workflows-planning/TEXTBOOK.md) · [中文](lessons/07-workflows-planning/TEXTBOOK.zh-CN.md)
- [8. Context engineering and budgeting](lessons/08-context-engineering/TEXTBOOK.md) · [中文](lessons/08-context-engineering/TEXTBOOK.zh-CN.md)
- [9. Embeddings, retrieval and RAG](lessons/09-rag-retrieval/TEXTBOOK.md) · [中文](lessons/09-rag-retrieval/TEXTBOOK.zh-CN.md)
- [10. Session and long-term memory](lessons/10-memory/TEXTBOOK.md) · [中文](lessons/10-memory/TEXTBOOK.zh-CN.md)
- [11. MCP and interoperability](lessons/11-mcp/TEXTBOOK.md) · [中文](lessons/11-mcp/TEXTBOOK.zh-CN.md)
- [12. Multi-agent routing and handoffs](lessons/12-multi-agent/TEXTBOOK.md) · [中文](lessons/12-multi-agent/TEXTBOOK.zh-CN.md)
- [13. Harnesses, checkpoints and idempotency](lessons/13-harness/TEXTBOOK.md) · [中文](lessons/13-harness/TEXTBOOK.zh-CN.md)
- [14. Evaluation and regression testing](lessons/14-evaluation/TEXTBOOK.md) · [中文](lessons/14-evaluation/TEXTBOOK.zh-CN.md)
- [15. Tracing, metrics and debugging](lessons/15-observability/TEXTBOOK.md) · [中文](lessons/15-observability/TEXTBOOK.zh-CN.md)
- [16. Security, permissions and human approval](lessons/16-security/TEXTBOOK.md) · [中文](lessons/16-security/TEXTBOOK.zh-CN.md)
- [17. Production serving and reliability](lessons/17-production/TEXTBOOK.md) · [中文](lessons/17-production/TEXTBOOK.zh-CN.md)
- [18. Numerical stability and sampling](lessons/18-sampling/TEXTBOOK.md) · [中文](lessons/18-sampling/TEXTBOOK.zh-CN.md)
- [19. Streaming responses and event assembly](lessons/19-streaming/TEXTBOOK.md) · [中文](lessons/19-streaming/TEXTBOOK.zh-CN.md)
- [20. Deadlines, retries and jitter](lessons/20-retry/TEXTBOOK.md) · [中文](lessons/20-retry/TEXTBOOK.zh-CN.md)
- [21. Chunking, indexing and provenance](lessons/21-chunking/TEXTBOOK.md) · [中文](lessons/21-chunking/TEXTBOOK.zh-CN.md)
- [22. Lexical retrieval with BM25](lessons/22-bm25/TEXTBOOK.md) · [中文](lessons/22-bm25/TEXTBOOK.zh-CN.md)
- [23. Hybrid search and reciprocal rank fusion](lessons/23-hybrid/TEXTBOOK.md) · [中文](lessons/23-hybrid/TEXTBOOK.zh-CN.md)
- [24. Recall, MRR and nDCG](lessons/24-retrieval-metrics/TEXTBOOK.md) · [中文](lessons/24-retrieval-metrics/TEXTBOOK.zh-CN.md)
- [25. Versioned memory and conflict resolution](lessons/25-memory-versioning/TEXTBOOK.md) · [中文](lessons/25-memory-versioning/TEXTBOOK.zh-CN.md)
- [26. Context compaction and evidence preservation](lessons/26-compaction/TEXTBOOK.md) · [中文](lessons/26-compaction/TEXTBOOK.zh-CN.md)
- [27. Durable workflow checkpoints](lessons/27-checkpoint/TEXTBOOK.md) · [中文](lessons/27-checkpoint/TEXTBOOK.zh-CN.md)
- [28. Transactional outbox and deduplication](lessons/28-outbox/TEXTBOOK.md) · [中文](lessons/28-outbox/TEXTBOOK.zh-CN.md)
- [29. Approval binding and replay protection](lessons/29-approval/TEXTBOOK.md) · [中文](lessons/29-approval/TEXTBOOK.zh-CN.md)
- [30. Tenant isolation and retrieval ACLs](lessons/30-tenant-isolation/TEXTBOOK.md) · [中文](lessons/30-tenant-isolation/TEXTBOOK.zh-CN.md)
- [31. Token bucket and admission control](lessons/31-rate-limit/TEXTBOOK.md) · [中文](lessons/31-rate-limit/TEXTBOOK.zh-CN.md)
- [32. Cost budgets and reservations](lessons/32-budget/TEXTBOOK.md) · [中文](lessons/32-budget/TEXTBOOK.zh-CN.md)
- [33. Paired evaluation and bootstrap intervals](lessons/33-paired-evals/TEXTBOOK.md) · [中文](lessons/33-paired-evals/TEXTBOOK.zh-CN.md)
- [34. Trajectory evaluation and state-based checks](lessons/34-trace-evals/TEXTBOOK.md) · [中文](lessons/34-trace-evals/TEXTBOOK.zh-CN.md)
- [35. Canary rollout and release guardrails](lessons/35-release-gates/TEXTBOOK.md) · [中文](lessons/35-release-gates/TEXTBOOK.zh-CN.md)
- [36. Model cascades and quality-cost frontiers](lessons/36-model-routing/TEXTBOOK.md) · [中文](lessons/36-model-routing/TEXTBOOK.zh-CN.md)
- [37. Evidence grounding and citation validation](lessons/37-grounding/TEXTBOOK.md) · [中文](lessons/37-grounding/TEXTBOOK.zh-CN.md)
- [38. Bounded queues and backpressure](lessons/38-backpressure/TEXTBOOK.md) · [中文](lessons/38-backpressure/TEXTBOOK.zh-CN.md)
- [39. SQL transactions and atomic state changes](lessons/39-sql-transactions/TEXTBOOK.md) · [中文](lessons/39-sql-transactions/TEXTBOOK.zh-CN.md)
- [40. Deterministic replay and event-sourced execution](lessons/40-deterministic-replay/TEXTBOOK.md) · [中文](lessons/40-deterministic-replay/TEXTBOOK.zh-CN.md)
- [41. Worker leases and fencing tokens](lessons/41-fencing-tokens/TEXTBOOK.md) · [中文](lessons/41-fencing-tokens/TEXTBOOK.zh-CN.md)
- [42. Prompt injection and authority boundaries](lessons/42-authority-boundaries/TEXTBOOK.md) · [中文](lessons/42-authority-boundaries/TEXTBOOK.zh-CN.md)
- [43. Memory lineage, deletion and derived artifacts](lessons/43-memory-lineage/TEXTBOOK.md) · [中文](lessons/43-memory-lineage/TEXTBOOK.zh-CN.md)
- [44. Trace sampling and unbiased metrics](lessons/44-trace-sampling/TEXTBOOK.md) · [中文](lessons/44-trace-sampling/TEXTBOOK.zh-CN.md)
- [45. Calibrated confidence and selective prediction](lessons/45-calibration-abstention/TEXTBOOK.md) · [中文](lessons/45-calibration-abstention/TEXTBOOK.zh-CN.md)
- [46. Evaluation leakage and grouped holdouts](lessons/46-grouped-eval-splits/TEXTBOOK.md) · [中文](lessons/46-grouped-eval-splits/TEXTBOOK.zh-CN.md)
- [47. Discounted returns and terminal masks](lessons/47-discounted-returns/TEXTBOOK.md) · [中文](lessons/47-discounted-returns/TEXTBOOK.zh-CN.md)
- [48. Generalized advantage estimation](lessons/48-gae/TEXTBOOK.md) · [中文](lessons/48-gae/TEXTBOOK.zh-CN.md)
- [49. PPO clipped surrogate](lessons/49-ppo-objective/TEXTBOOK.md) · [中文](lessons/49-ppo-objective/TEXTBOOK.zh-CN.md)
- [50. Direct preference optimization loss](lessons/50-dpo-loss/TEXTBOOK.md) · [中文](lessons/50-dpo-loss/TEXTBOOK.zh-CN.md)
- [51. GRPO group-relative advantages](lessons/51-grpo-advantages/TEXTBOOK.md) · [中文](lessons/51-grpo-advantages/TEXTBOOK.zh-CN.md)
- [52. REINFORCE on a verifiable bandit](lessons/52-reinforce-bandit/TEXTBOOK.md) · [中文](lessons/52-reinforce-bandit/TEXTBOOK.zh-CN.md)
- [53. Bounded beam search and planning](lessons/53-beam-search/TEXTBOOK.md) · [中文](lessons/53-beam-search/TEXTBOOK.zh-CN.md)
- [54. Online softmax and tiled attention](lessons/54-online-attention/TEXTBOOK.md) · [中文](lessons/54-online-attention/TEXTBOOK.zh-CN.md)
- [55. KV cache memory and page fragmentation](lessons/55-kv-memory/TEXTBOOK.md) · [中文](lessons/55-kv-memory/TEXTBOOK.zh-CN.md)
- [56. Prefix reuse and cache isolation](lessons/56-prefix-cache/TEXTBOOK.md) · [中文](lessons/56-prefix-cache/TEXTBOOK.zh-CN.md)
- [57. Speculative sampling distribution correction](lessons/57-speculative-sampling/TEXTBOOK.md) · [中文](lessons/57-speculative-sampling/TEXTBOOK.zh-CN.md)
- [58. Continuous batching scheduling](lessons/58-continuous-batching/TEXTBOOK.md) · [中文](lessons/58-continuous-batching/TEXTBOOK.zh-CN.md)
- [59. Python AST symbol indexing](lessons/59-ast-index/TEXTBOOK.md) · [中文](lessons/59-ast-index/TEXTBOOK.zh-CN.md)
- [60. Bounded repository context windows](lessons/60-file-windows/TEXTBOOK.md) · [中文](lessons/60-file-windows/TEXTBOOK.zh-CN.md)
- [61. Guarded edits and optimistic concurrency](lessons/61-guarded-edits/TEXTBOOK.md) · [中文](lessons/61-guarded-edits/TEXTBOOK.zh-CN.md)
- [62. Unbiased finite-sample pass@k](lessons/62-pass-at-k/TEXTBOOK.md) · [中文](lessons/62-pass-at-k/TEXTBOOK.zh-CN.md)
- [63. Late-interaction token retrieval](lessons/63-maxsim/TEXTBOOK.md) · [中文](lessons/63-maxsim/TEXTBOOK.zh-CN.md)
- [64. Finite-language constrained decoding](lessons/64-constrained-decoding/TEXTBOOK.md) · [中文](lessons/64-constrained-decoding/TEXTBOOK.zh-CN.md)
- [65. Byte-pair encoding: one merge step](lessons/65-bpe/TEXTBOOK.md) · [中文](lessons/65-bpe/TEXTBOOK.zh-CN.md)
- [66. Masked sequence negative log-likelihood](lessons/66-masked-nll/TEXTBOOK.md) · [中文](lessons/66-masked-nll/TEXTBOOK.zh-CN.md)
- [67. Entropy, cross-entropy and KL divergence](lessons/67-information-theory/TEXTBOOK.md) · [中文](lessons/67-information-theory/TEXTBOOK.zh-CN.md)
- [68. Cosine geometry and normalization](lessons/68-cosine-geometry/TEXTBOOK.md) · [中文](lessons/68-cosine-geometry/TEXTBOOK.zh-CN.md)
- [69. Streaming stop-sequence detection](lessons/69-stop-sequences/TEXTBOOK.md) · [中文](lessons/69-stop-sequences/TEXTBOOK.zh-CN.md)
- [70. MDP value iteration and Bellman optimality](lessons/70-value-iteration/TEXTBOOK.md) · [中文](lessons/70-value-iteration/TEXTBOOK.zh-CN.md)
- [71. Tabular Q-learning update](lessons/71-q-learning/TEXTBOOK.md) · [中文](lessons/71-q-learning/TEXTBOOK.zh-CN.md)
- [72. Leave-one-out reward baselines](lessons/72-rloo/TEXTBOOK.md) · [中文](lessons/72-rloo/TEXTBOOK.zh-CN.md)
- [73. Reward hacking and proxy auditing](lessons/73-reward-audit/TEXTBOOK.md) · [中文](lessons/73-reward-audit/TEXTBOOK.zh-CN.md)
- [74. Upper confidence bound for exploration](lessons/74-ucb/TEXTBOOK.md) · [中文](lessons/74-ucb/TEXTBOOK.zh-CN.md)
- [75. Self-consistency and answer aggregation](lessons/75-self-consistency/TEXTBOOK.md) · [中文](lessons/75-self-consistency/TEXTBOOK.zh-CN.md)
- [76. Best-of-N with an independent verifier](lessons/76-best-of-n/TEXTBOOK.md) · [中文](lessons/76-best-of-n/TEXTBOOK.zh-CN.md)
- [77. A* graph search and admissible heuristics](lessons/77-a-star/TEXTBOOK.md) · [中文](lessons/77-a-star/TEXTBOOK.zh-CN.md)
- [78. Monte Carlo tree search with UCT](lessons/78-mcts/TEXTBOOK.md) · [中文](lessons/78-mcts/TEXTBOOK.zh-CN.md)
- [79. Critical-path planning under dependencies](lessons/79-critical-path/TEXTBOOK.md) · [中文](lessons/79-critical-path/TEXTBOOK.zh-CN.md)
- [80. Byte-budgeted LRU cache](lessons/80-weighted-lru/TEXTBOOK.md) · [中文](lessons/80-weighted-lru/TEXTBOOK.zh-CN.md)
- [81. TTL and time-aware memory retrieval](lessons/81-memory-ttl/TEXTBOOK.md) · [中文](lessons/81-memory-ttl/TEXTBOOK.zh-CN.md)
- [82. Recency, relevance and importance scoring](lessons/82-memory-ranking/TEXTBOOK.md) · [中文](lessons/82-memory-ranking/TEXTBOOK.zh-CN.md)
- [83. Maximal marginal relevance for context diversity](lessons/83-mmr/TEXTBOOK.md) · [中文](lessons/83-mmr/TEXTBOOK.zh-CN.md)
- [84. Budgeted evidence coverage](lessons/84-evidence-cover/TEXTBOOK.md) · [中文](lessons/84-evidence-cover/TEXTBOOK.zh-CN.md)
- [85. Expected calibration error and reliability bins](lessons/85-ece/TEXTBOOK.md) · [中文](lessons/85-ece/TEXTBOOK.zh-CN.md)
- [86. Paired binary testing: exact McNemar](lessons/86-mcnemar/TEXTBOOK.md) · [中文](lessons/86-mcnemar/TEXTBOOK.zh-CN.md)
- [87. SLO error budgets and burn rates](lessons/87-error-budget/TEXTBOOK.md) · [中文](lessons/87-error-budget/TEXTBOOK.zh-CN.md)
- [88. Deficit round-robin for variable-cost tools](lessons/88-fair-queue/TEXTBOOK.md) · [中文](lessons/88-fair-queue/TEXTBOOK.zh-CN.md)
- [89. Static import dependency extraction](lessons/89-import-graph/TEXTBOOK.md) · [中文](lessons/89-import-graph/TEXTBOOK.zh-CN.md)
- [90. Reverse dependency change-impact analysis](lessons/90-change-impact/TEXTBOOK.md) · [中文](lessons/90-change-impact/TEXTBOOK.zh-CN.md)
- [91. Exact line-hunk patch application](lessons/91-line-hunks/TEXTBOOK.md) · [中文](lessons/91-line-hunks/TEXTBOOK.zh-CN.md)
- [92. Repository path containment and symlinks](lessons/92-path-boundary/TEXTBOOK.md) · [中文](lessons/92-path-boundary/TEXTBOOK.zh-CN.md)
- [93. Regression test selection from coverage](lessons/93-test-selection/TEXTBOOK.md) · [中文](lessons/93-test-selection/TEXTBOOK.zh-CN.md)
- [94. Dependency-aware context packing](lessons/94-context-dependencies/TEXTBOOK.md) · [中文](lessons/94-context-dependencies/TEXTBOOK.zh-CN.md)
- [95. Strict network egress policy for tools](lessons/95-egress-policy/TEXTBOOK.md) · [中文](lessons/95-egress-policy/TEXTBOOK.zh-CN.md)
- [96. Saga compensation for partial workflows](lessons/96-saga/TEXTBOOK.md) · [中文](lessons/96-saga/TEXTBOOK.zh-CN.md)
- [97. End-to-end deadline propagation](lessons/97-deadline-propagation/TEXTBOOK.md) · [中文](lessons/97-deadline-propagation/TEXTBOOK.zh-CN.md)
- [98. TTFT, inter-token latency and throughput](lessons/98-stream-latency/TEXTBOOK.md) · [中文](lessons/98-stream-latency/TEXTBOOK.zh-CN.md)
- [99. Multimodal timestamp alignment](lessons/99-temporal-alignment/TEXTBOOK.md) · [中文](lessons/99-temporal-alignment/TEXTBOOK.zh-CN.md)
- [100. Voice agent turn segmentation with hysteresis](lessons/100-vad-turns/TEXTBOOK.md) · [中文](lessons/100-vad-turns/TEXTBOOK.zh-CN.md)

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

<a name="contents"></a>

## Contents and learning routes

[Editorial and acceptance status](docs/EDITORIAL_STATUS.md): the first bilingual editorial pass for 100 main lessons, 100 deep dives and 50 paper guides is published. Full long-form depth, research replication and visual review are tracked separately.

[50 bilingual paper study guides](docs/PAPER_LONGFORM_STATUS.md) · All 50 papers have expanded study guides; original-paper replication remains separate.

[Long-form tutorial style](docs/TUTORIAL_STYLE.md) · All 100 textbook chapters are published with tiered navigation and refined concept and exercise presentation.

[Visual standard](docs/VISUAL_STYLE.md) · All 12 existing textbook chapters now include numbered bilingual figures (38 concepts/examples/charts, 76 localized SVGs). 30 high-visibility legacy diagrams have also been individually redesigned in both languages; 231 legacy topics and full manual visual review remain.

Every learning resource is directly linked here. Read the lesson, then open the exercise, solution, tests, deeper reading, textbook and notebooks as available. Full texts remain in their dedicated files so the homepage stays navigable.

| Part | Topic | Scope |
|---|---|---|
| [0](#part-0) | Zero experience and prerequisites | Onboarding + 5 primers + 14 readings |
| [1](#part-1) | Programming and systems foundations | 4 lessons |
| [2](#part-2) | LLM foundations and application engineering | 9 lessons |
| [3](#part-3) | Agent runtime, tools and reasoning | 12 lessons |
| [4](#part-4) | Context engineering, RAG and memory | 19 lessons |
| [5](#part-5) | Harness, distributed systems and security | 20 lessons |
| [6](#part-6) | Evaluation science and release engineering | 10 lessons |
| [7](#part-7) | Agent RL and post-training | 10 lessons |
| [8](#part-8) | LLM inference optimization | 6 lessons |
| [9](#part-9) | Coding agents and repository engineering | 8 lessons |
| [10](#part-10) | Multimodal and voice agents | 2 lessons |
| [11](#part-11) | Projects and capstones | 12 offline projects |
| [12](#part-12) | Paper studies | 50 papers |
| [13](#part-13) | Benchmarks and research experiments | Measured results and reproduction |
| [14](#part-14) | Interview and further learning | 60 questions + resources |

### Choose your starting point

| Background / goal | Recommended path |
|---|---|
| Never programmed | 0 → 1 → 2 → 3 → 4 → 5 → 6, then a project and selected 7–10. |
| Python/backend/SRE | Test out of 0–1, start at 2–3; study 4–6, especially agent-specific safety and recovery. |
| MLE/NLP/RecSys | Test out of familiar 0–2 and IR topics; start at 3, prioritize 4–6; choose 7–8 for model depth. |
| Agent Engineer/FDE | Prioritize 1–6, projects (11) and interviews (14); 7–10 are specialization tracks. |
| RL / inference researcher | Review 2–3 and 6, then 7–8 with papers (12) and benchmarks (13). |
| Coding / voice specialist | Cover shared 1–6 as needed; then 9 or 10 and a matching project. |

Skip based on demonstrated skills, not job title: implement the exercise, explain the counterexample and pass the relevant exit check. Numbers are stable lesson IDs, not teaching order. First pass: intuition and code. Second pass: derivation and research.

### Quickstart

```bash
git clone https://github.com/chenhuiyu/agent-engineering-from-scratch.git
cd agent-engineering-from-scratch
python -m textbook.zero
python scripts/check.py
python scripts/check.py 02-http-pagination --exercise
python -m textbook.run_research
```

Exercise mode intentionally fails before the student implements the starter. If Python or the terminal is unfamiliar, start with Part 0. No API key or GPU is required for core labs.

<a name="part-0"></a>

## Part 0 · Zero experience and prerequisites

**Learn:** Install Python, run your first program, read a failing test and learn only the math and systems concepts you need.

**Prerequisites:** None; no programming, calculus, ML or agent experience assumed.

**Skip if:** You can run Python, use functions, lists, dictionaries, loops and exceptions, and explain HTTP requests. Skip individual primers you already understand.

**Exit check:** Write a function counting message roles and interpret a failing assertion.

**Start here:** [Zero-experience onboarding](textbook/START.md) · [First Python program](textbook/zero.py) · [Unit tests](textbook/test_zero.py)

### Fourteen foundational readings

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

### Five plain-language primers

Plain-language on-ramps for the prerequisites each foundations reading assumes. One idea at a time, each with a tiny example. If a concept already feels obvious, skip it — the foundations page is where the course really starts.

![The building blocks of a program: variables, functions, lists and dicts, JSON, errors and tests](docs/diagrams/mermaid/basics-python-basics-1.svg)

| Page | What it covers |
|---|---|
| [Python basics](docs/basics/python-basics.md) | The on-ramp to Python foundations: one idea at a time, each with a tiny runnable example. |
| [HTTP basics](docs/basics/http-basics.md) | The on-ramp to HTTP foundations: requests, responses and status codes. |
| [LLM basics](docs/basics/llm-basics.md) | Tokens, probability distributions and sampling, with no assumed background. |
| [Retrieval basics](docs/basics/retrieval-basics.md) | Vectors, embeddings and similarity, with no assumed background. |
| [Production basics](docs/basics/production-basics.md) | Latency, throughput, percentiles and SLOs, in plain language. |

[↑ Contents](#contents)

<a name="part-1"></a>

## Part 1 · Programming and systems foundations

**Learn:** Write reliable Python API clients, use async I/O and update state atomically.

**Prerequisites:** Part 0 or equivalent.

**Skip if:** Can implement cursor pagination, bounded async workers and a conditional SQL update with failure tests.

**Exit check:** Build a paginated client with cycle detection and bounded retries.

![Programming and systems foundations](docs/diagrams/localized/01-python-data.svg)

| Lesson | What you learn | Practice and deeper study |
|---|---|---|
| [01. Python for agent engineers](lessons/01-python-data/README.md) | Structured messages, typed records, JSON and error handling: the Python an agent runtime is built from. | [Exercise](lessons/01-python-data/exercise.py) · [Solution](lessons/01-python-data/solution.py) · [Tests](lessons/01-python-data/test_lab.py) · [Deep dive](lessons/01-python-data/DEEP_DIVE.md) · [Textbook](lessons/01-python-data/TEXTBOOK.md) |
| [02. HTTP, APIs and cursor pagination](lessons/02-http-pagination/README.md) | Methods, status codes and cursor pagination for reliable API clients. | [Exercise](lessons/02-http-pagination/exercise.py) · [Solution](lessons/02-http-pagination/solution.py) · [Tests](lessons/02-http-pagination/test_lab.py) · [Deep dive](lessons/02-http-pagination/DEEP_DIVE.md) · [Textbook](lessons/02-http-pagination/TEXTBOOK.md) · [📓 Core Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/02-http-pagination/notebook.ipynb) · [📓 Research Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/02-http-pagination/research.ipynb) · [Research code](lessons/02-http-pagination/research.py) |
| [03. Async I/O and bounded concurrency](lessons/03-async-resilience/README.md) | asyncio, semaphores and timeouts without stalling the event loop. | [Exercise](lessons/03-async-resilience/exercise.py) · [Solution](lessons/03-async-resilience/solution.py) · [Tests](lessons/03-async-resilience/test_lab.py) · [Deep dive](lessons/03-async-resilience/DEEP_DIVE.md) · [Textbook](lessons/03-async-resilience/TEXTBOOK.md) · [📓 Core Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/03-async-resilience/notebook.ipynb) |
| [39. SQL transactions and atomic state changes](lessons/39-sql-transactions/README.md) | One commit or rollback for decision plus budget debit; conditional UPDATEs and operation IDs. | [Exercise](lessons/39-sql-transactions/exercise.py) · [Solution](lessons/39-sql-transactions/solution.py) · [Tests](lessons/39-sql-transactions/test_lab.py) · [Deep dive](lessons/39-sql-transactions/DEEP_DIVE.md) · [Textbook](lessons/39-sql-transactions/TEXTBOOK.md) |

[↑ Contents](#contents)

<a name="part-2"></a>

## Part 2 · LLM foundations and application engineering

**Learn:** Understand tokens, probabilities, autoregression, stable sampling, structured outputs and streaming.

**Prerequisites:** Part 1; math concepts are introduced as needed.

**Skip if:** MLE/NLP readers can test out of familiar tokenization, NLL and sampling; review streaming, retry and validation if unfamiliar.

**Exit check:** Explain why valid JSON is not necessarily correct; assemble split events safely.

![LLM foundations and application engineering](docs/diagrams/localized/04-llm-foundations.svg)

| Lesson | What you learn | Practice and deeper study |
|---|---|---|
| [04. LLMs, tokens and structured outputs](lessons/04-llm-foundations/README.md) | Autoregressive prediction, tokenization and schema-constrained outputs. | [Exercise](lessons/04-llm-foundations/exercise.py) · [Solution](lessons/04-llm-foundations/solution.py) · [Tests](lessons/04-llm-foundations/test_lab.py) · [Deep dive](lessons/04-llm-foundations/DEEP_DIVE.md) · [Textbook](lessons/04-llm-foundations/TEXTBOOK.md) · [📓 Core Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/04-llm-foundations/notebook.ipynb) |
| [65. Byte-pair encoding: one merge step](lessons/65-bpe/README.md) | L1  \|  ('a','b') with count 3 and ('a','c') with count 1 choose ('a','b'); replace non-overlapping occurrences left to right. | [Exercise](lessons/65-bpe/exercise.py) · [Solution](lessons/65-bpe/solution.py) · [Tests](lessons/65-bpe/test_lab.py) · [Deep dive](lessons/65-bpe/DEEP_DIVE.md) · [Textbook](lessons/65-bpe/TEXTBOOK.md) |
| [66. Masked sequence negative log-likelihood](lessons/66-masked-nll/README.md) | L1  \|  [1000,1000] for either target gives log(2); a masked position contributes no loss. | [Exercise](lessons/66-masked-nll/exercise.py) · [Solution](lessons/66-masked-nll/solution.py) · [Tests](lessons/66-masked-nll/test_lab.py) · [Deep dive](lessons/66-masked-nll/DEEP_DIVE.md) · [Textbook](lessons/66-masked-nll/TEXTBOOK.md) |
| [67. Entropy, cross-entropy and KL divergence](lessons/67-information-theory/README.md) | L1  \|  For p=[.5,.5], H=log2; KL(p \|  \| p)=0; KL([1,0] \|  \| [0,1])=∞. | [Exercise](lessons/67-information-theory/exercise.py) · [Solution](lessons/67-information-theory/solution.py) · [Tests](lessons/67-information-theory/test_lab.py) · [Deep dive](lessons/67-information-theory/DEEP_DIVE.md) · [Textbook](lessons/67-information-theory/TEXTBOOK.md) |
| [18. Numerical stability and sampling](lessons/18-sampling/README.md) | Stable softmax, temperature and nucleus sampling. | [Exercise](lessons/18-sampling/exercise.py) · [Solution](lessons/18-sampling/solution.py) · [Tests](lessons/18-sampling/test_lab.py) · [Deep dive](lessons/18-sampling/DEEP_DIVE.md) · [Textbook](lessons/18-sampling/TEXTBOOK.md) |
| [64. Finite-language constrained decoding](lessons/64-constrained-decoding/README.md) | L2  \|  Allowed sequences [1,2] and [1,3]; prefix [1] allows {2,3}, complete [1,2] allows EOS. | [Exercise](lessons/64-constrained-decoding/exercise.py) · [Solution](lessons/64-constrained-decoding/solution.py) · [Tests](lessons/64-constrained-decoding/test_lab.py) · [Deep dive](lessons/64-constrained-decoding/DEEP_DIVE.md) · [Textbook](lessons/64-constrained-decoding/TEXTBOOK.md) |
| [19. Streaming responses and event assembly](lessons/19-streaming/README.md) | Buffering partial chunks into complete events with an explicit done signal. | [Exercise](lessons/19-streaming/exercise.py) · [Solution](lessons/19-streaming/solution.py) · [Tests](lessons/19-streaming/test_lab.py) · [Deep dive](lessons/19-streaming/DEEP_DIVE.md) · [Textbook](lessons/19-streaming/TEXTBOOK.md) |
| [69. Streaming stop-sequence detection](lessons/69-stop-sequences/README.md) | L1  \|  Stop [2,3]; chunks [1,2] then [3,4] emit only [1]. | [Exercise](lessons/69-stop-sequences/exercise.py) · [Solution](lessons/69-stop-sequences/solution.py) · [Tests](lessons/69-stop-sequences/test_lab.py) · [Deep dive](lessons/69-stop-sequences/DEEP_DIVE.md) · [Textbook](lessons/69-stop-sequences/TEXTBOOK.md) |
| [20. Deadlines, retries and jitter](lessons/20-retry/README.md) | Classified retries, exponential backoff with jitter under one monotonic deadline. | [Exercise](lessons/20-retry/exercise.py) · [Solution](lessons/20-retry/solution.py) · [Tests](lessons/20-retry/test_lab.py) · [Deep dive](lessons/20-retry/DEEP_DIVE.md) · [Textbook](lessons/20-retry/TEXTBOOK.md) |

[↑ Contents](#contents)

<a name="part-3"></a>

## Part 3 · Agent runtime, tools and reasoning

**Learn:** Build the agent loop, connect tools, plan, route and search under bounded budgets.

**Prerequisites:** Parts 1–2.

**Skip if:** Already able to explain and implement state, authorization, termination and handoff invariants; advanced search is optional for deterministic workflows.

**Exit check:** Build a bounded typed read-only agent and compare planning/search strategies.

![Agent runtime, tools and reasoning](docs/diagrams/agent-loop.svg)

| Lesson | What you learn | Practice and deeper study |
|---|---|---|
| [05. Tool calling and typed contracts](lessons/05-tool-calling/README.md) | A registry of named, validated tools; the model proposes, code decides. | [Exercise](lessons/05-tool-calling/exercise.py) · [Solution](lessons/05-tool-calling/solution.py) · [Tests](lessons/05-tool-calling/test_lab.py) · [Deep dive](lessons/05-tool-calling/DEEP_DIVE.md) · [Textbook](lessons/05-tool-calling/TEXTBOOK.md) · [📓 Research Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/05-tool-calling/research.ipynb) · [Research code](lessons/05-tool-calling/research.py) |
| [06. The agent loop: observe, act, stop](lessons/06-agent-loop/README.md) | The observe–act loop with explicit termination and a step budget. | [Exercise](lessons/06-agent-loop/exercise.py) · [Solution](lessons/06-agent-loop/solution.py) · [Tests](lessons/06-agent-loop/test_lab.py) · [Deep dive](lessons/06-agent-loop/DEEP_DIVE.md) · [Textbook](lessons/06-agent-loop/TEXTBOOK.md) · [📓 Core Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/06-agent-loop/notebook.ipynb) · [📓 Research Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/06-agent-loop/research.ipynb) · [Research code](lessons/06-agent-loop/research.py) |
| [07. Workflows, routing and planning](lessons/07-workflows-planning/README.md) | Chaining, routing, fan-out and DAG planning with validated dependencies. | [Exercise](lessons/07-workflows-planning/exercise.py) · [Solution](lessons/07-workflows-planning/solution.py) · [Tests](lessons/07-workflows-planning/test_lab.py) · [Deep dive](lessons/07-workflows-planning/DEEP_DIVE.md) · [Textbook](lessons/07-workflows-planning/TEXTBOOK.md) |
| [11. MCP and interoperability](lessons/11-mcp/README.md) | JSON-RPC envelopes, lifecycle and capability negotiation behind MCP. | [Exercise](lessons/11-mcp/exercise.py) · [Solution](lessons/11-mcp/solution.py) · [Tests](lessons/11-mcp/test_lab.py) · [Deep dive](lessons/11-mcp/DEEP_DIVE.md) · [Textbook](lessons/11-mcp/TEXTBOOK.md) |
| [12. Multi-agent routing and handoffs](lessons/12-multi-agent/README.md) | Specialized roles, routers and handoffs with a single owner for side effects. | [Exercise](lessons/12-multi-agent/exercise.py) · [Solution](lessons/12-multi-agent/solution.py) · [Tests](lessons/12-multi-agent/test_lab.py) · [Deep dive](lessons/12-multi-agent/DEEP_DIVE.md) · [Textbook](lessons/12-multi-agent/TEXTBOOK.md) |
| [53. Bounded beam search and planning](lessons/53-beam-search/README.md) | L5  \|  Greedy picks A (+4) then 0; width 2 retains B (+3) then +10, finding total 13. | [Exercise](lessons/53-beam-search/exercise.py) · [Solution](lessons/53-beam-search/solution.py) · [Tests](lessons/53-beam-search/test_lab.py) · [Deep dive](lessons/53-beam-search/DEEP_DIVE.md) · [Textbook](lessons/53-beam-search/TEXTBOOK.md) |
| [74. Upper confidence bound for exploration](lessons/74-ucb/README.md) | L5  \|  With observations [[1],[]], choose action 1; after all visited, compare means plus bonuses. | [Exercise](lessons/74-ucb/exercise.py) · [Solution](lessons/74-ucb/solution.py) · [Tests](lessons/74-ucb/test_lab.py) · [Deep dive](lessons/74-ucb/DEEP_DIVE.md) · [Textbook](lessons/74-ucb/TEXTBOOK.md) |
| [75. Self-consistency and answer aggregation](lessons/75-self-consistency/README.md) | L5  \|  Answers ['2',' 2 ','3',None] give winner '2', support 2/4, one abstention. | [Exercise](lessons/75-self-consistency/exercise.py) · [Solution](lessons/75-self-consistency/solution.py) · [Tests](lessons/75-self-consistency/test_lab.py) · [Deep dive](lessons/75-self-consistency/DEEP_DIVE.md) · [Textbook](lessons/75-self-consistency/TEXTBOOK.md) |
| [76. Best-of-N with an independent verifier](lessons/76-best-of-n/README.md) | L5  \|  Candidates [(A,.9),(B,.8)], budget 1 selects A; ties use first position. | [Exercise](lessons/76-best-of-n/exercise.py) · [Solution](lessons/76-best-of-n/solution.py) · [Tests](lessons/76-best-of-n/test_lab.py) · [Deep dive](lessons/76-best-of-n/DEEP_DIVE.md) · [Textbook](lessons/76-best-of-n/TEXTBOOK.md) |
| [77. A* graph search and admissible heuristics](lessons/77-a-star/README.md) | L5  \|  S→A costs 4, S→B costs 1, B→A costs 1, A→G costs 1: optimal path S,B,A,G costs 3. | [Exercise](lessons/77-a-star/exercise.py) · [Solution](lessons/77-a-star/solution.py) · [Tests](lessons/77-a-star/test_lab.py) · [Deep dive](lessons/77-a-star/DEEP_DIVE.md) · [Textbook](lessons/77-a-star/TEXTBOOK.md) |
| [78. Monte Carlo tree search with UCT](lessons/78-mcts/README.md) | L5  \|  A root has terminal children A=.2 and B=.9. After repeated UCT simulations B should receive more visits. | [Exercise](lessons/78-mcts/exercise.py) · [Solution](lessons/78-mcts/solution.py) · [Tests](lessons/78-mcts/test_lab.py) · [Deep dive](lessons/78-mcts/DEEP_DIVE.md) · [Textbook](lessons/78-mcts/TEXTBOOK.md) |
| [79. Critical-path planning under dependencies](lessons/79-critical-path/README.md) | L4  \|  A=2,B=4 depend on none; C=3 after A,B. Earliest completion C=7. | [Exercise](lessons/79-critical-path/exercise.py) · [Solution](lessons/79-critical-path/solution.py) · [Tests](lessons/79-critical-path/test_lab.py) · [Deep dive](lessons/79-critical-path/DEEP_DIVE.md) · [Textbook](lessons/79-critical-path/TEXTBOOK.md) |

[↑ Contents](#contents)

<a name="part-4"></a>

## Part 4 · Context engineering, RAG and memory

**Learn:** Select evidence under token budgets, retrieve and ground answers, manage memory lifecycle and provenance.

**Prerequisites:** Parts 1–3; vector geometry is introduced in lesson 68.

**Skip if:** IR/RecSys engineers can test out of familiar retrieval topics; still review context compaction, memory scope, corrections and deletion.

**Exit check:** Build a grounded assistant, separate retrieval and answer evaluation, test memory correction.

![Context engineering, RAG and memory](docs/diagrams/rag-pipeline.svg)

| Lesson | What you learn | Practice and deeper study |
|---|---|---|
| [08. Context engineering and budgeting](lessons/08-context-engineering/README.md) | What enters each model call, and how to budget for it. | [Exercise](lessons/08-context-engineering/exercise.py) · [Solution](lessons/08-context-engineering/solution.py) · [Tests](lessons/08-context-engineering/test_lab.py) · [Deep dive](lessons/08-context-engineering/DEEP_DIVE.md) · [Textbook](lessons/08-context-engineering/TEXTBOOK.md) · [📓 Research Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/08-context-engineering/research.ipynb) · [Research code](lessons/08-context-engineering/research.py) |
| [68. Cosine geometry and normalization](lessons/68-cosine-geometry/README.md) | L1  \|  [3,4] and [6,8] have cosine 1; [1,0] and [0,1] have 0. | [Exercise](lessons/68-cosine-geometry/exercise.py) · [Solution](lessons/68-cosine-geometry/solution.py) · [Tests](lessons/68-cosine-geometry/test_lab.py) · [Deep dive](lessons/68-cosine-geometry/DEEP_DIVE.md) · [Textbook](lessons/68-cosine-geometry/TEXTBOOK.md) |
| [09. Embeddings, retrieval and RAG](lessons/09-rag-retrieval/README.md) | Sparse, dense and hybrid retrieval feeding grounded generation. | [Exercise](lessons/09-rag-retrieval/exercise.py) · [Solution](lessons/09-rag-retrieval/solution.py) · [Tests](lessons/09-rag-retrieval/test_lab.py) · [Deep dive](lessons/09-rag-retrieval/DEEP_DIVE.md) · [Textbook](lessons/09-rag-retrieval/TEXTBOOK.md) · [📓 Core Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/09-rag-retrieval/notebook.ipynb) · [📓 Research Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/09-rag-retrieval/research.ipynb) · [Research code](lessons/09-rag-retrieval/research.py) |
| [21. Chunking, indexing and provenance](lessons/21-chunking/README.md) | Overlapping chunks that keep source, offsets and version. | [Exercise](lessons/21-chunking/exercise.py) · [Solution](lessons/21-chunking/solution.py) · [Tests](lessons/21-chunking/test_lab.py) · [Deep dive](lessons/21-chunking/DEEP_DIVE.md) · [Textbook](lessons/21-chunking/TEXTBOOK.md) |
| [22. Lexical retrieval with BM25](lessons/22-bm25/README.md) | IDF, term saturation and length normalization for exact-term search. | [Exercise](lessons/22-bm25/exercise.py) · [Solution](lessons/22-bm25/solution.py) · [Tests](lessons/22-bm25/test_lab.py) · [Deep dive](lessons/22-bm25/DEEP_DIVE.md) · [Textbook](lessons/22-bm25/TEXTBOOK.md) |
| [23. Hybrid search and reciprocal rank fusion](lessons/23-hybrid/README.md) | RRF merges sparse and dense rankings without comparing raw scores. | [Exercise](lessons/23-hybrid/exercise.py) · [Solution](lessons/23-hybrid/solution.py) · [Tests](lessons/23-hybrid/test_lab.py) · [Deep dive](lessons/23-hybrid/DEEP_DIVE.md) · [Textbook](lessons/23-hybrid/TEXTBOOK.md) |
| [24. Recall, MRR and nDCG](lessons/24-retrieval-metrics/README.md) | Retrieval metrics with a declared policy for empty ground truth. | [Exercise](lessons/24-retrieval-metrics/exercise.py) · [Solution](lessons/24-retrieval-metrics/solution.py) · [Tests](lessons/24-retrieval-metrics/test_lab.py) · [Deep dive](lessons/24-retrieval-metrics/DEEP_DIVE.md) · [Textbook](lessons/24-retrieval-metrics/TEXTBOOK.md) |
| [63. Late-interaction token retrieval](lessons/63-maxsim/README.md) | L3  \|  q=[[1,0],[0,1]], d=[[1,0],[0,1],[-1,0]] gives MaxSim=2. | [Exercise](lessons/63-maxsim/exercise.py) · [Solution](lessons/63-maxsim/solution.py) · [Tests](lessons/63-maxsim/test_lab.py) · [Deep dive](lessons/63-maxsim/DEEP_DIVE.md) · [Textbook](lessons/63-maxsim/TEXTBOOK.md) |
| [10. Session and long-term memory](lessons/10-memory/README.md) | Working, episodic, semantic and procedural memory with provenance and deletion. | [Exercise](lessons/10-memory/exercise.py) · [Solution](lessons/10-memory/solution.py) · [Tests](lessons/10-memory/test_lab.py) · [Deep dive](lessons/10-memory/DEEP_DIVE.md) · [Textbook](lessons/10-memory/TEXTBOOK.md) · [📓 Research Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/10-memory/research.ipynb) · [Research code](lessons/10-memory/research.py) |
| [25. Versioned memory and conflict resolution](lessons/25-memory-versioning/README.md) | Optimistic concurrency: versioned writes, explicit conflicts, merge or reject. | [Exercise](lessons/25-memory-versioning/exercise.py) · [Solution](lessons/25-memory-versioning/solution.py) · [Tests](lessons/25-memory-versioning/test_lab.py) · [Deep dive](lessons/25-memory-versioning/DEEP_DIVE.md) · [Textbook](lessons/25-memory-versioning/TEXTBOOK.md) |
| [26. Context compaction and evidence preservation](lessons/26-compaction/README.md) | Compaction that keeps goals, decisions and references to original evidence. | [Exercise](lessons/26-compaction/exercise.py) · [Solution](lessons/26-compaction/solution.py) · [Tests](lessons/26-compaction/test_lab.py) · [Deep dive](lessons/26-compaction/DEEP_DIVE.md) · [Textbook](lessons/26-compaction/TEXTBOOK.md) |
| [37. Evidence grounding and citation validation](lessons/37-grounding/README.md) | Citations that point to accessible sources and actually support the claim. | [Exercise](lessons/37-grounding/exercise.py) · [Solution](lessons/37-grounding/solution.py) · [Tests](lessons/37-grounding/test_lab.py) · [Deep dive](lessons/37-grounding/DEEP_DIVE.md) · [Textbook](lessons/37-grounding/TEXTBOOK.md) |
| [43. Memory lineage, deletion and derived artifacts](lessons/43-memory-lineage/README.md) | Deletion impact as a transitive closure over the derivation graph. | [Exercise](lessons/43-memory-lineage/exercise.py) · [Solution](lessons/43-memory-lineage/solution.py) · [Tests](lessons/43-memory-lineage/test_lab.py) · [Deep dive](lessons/43-memory-lineage/DEEP_DIVE.md) · [Textbook](lessons/43-memory-lineage/TEXTBOOK.md) |
| [80. Byte-budgeted LRU cache](lessons/80-weighted-lru/README.md) | L4  \|  Budget 5, a=2,b=3; access a, insert c=3 → evict b. | [Exercise](lessons/80-weighted-lru/exercise.py) · [Solution](lessons/80-weighted-lru/solution.py) · [Tests](lessons/80-weighted-lru/test_lab.py) · [Deep dive](lessons/80-weighted-lru/DEEP_DIVE.md) · [Textbook](lessons/80-weighted-lru/TEXTBOOK.md) |
| [81. TTL and time-aware memory retrieval](lessons/81-memory-ttl/README.md) | L3  \|  A fact stored at t=10 with TTL=5 is valid at 14.9 and invalid at 15. | [Exercise](lessons/81-memory-ttl/exercise.py) · [Solution](lessons/81-memory-ttl/solution.py) · [Tests](lessons/81-memory-ttl/test_lab.py) · [Deep dive](lessons/81-memory-ttl/DEEP_DIVE.md) · [Textbook](lessons/81-memory-ttl/TEXTBOOK.md) |
| [82. Recency, relevance and importance scoring](lessons/82-memory-ranking/README.md) | L3  \|  Two equally relevant memories with equal importance: age 0 outranks age=half_life when recency weight is positive. | [Exercise](lessons/82-memory-ranking/exercise.py) · [Solution](lessons/82-memory-ranking/solution.py) · [Tests](lessons/82-memory-ranking/test_lab.py) · [Deep dive](lessons/82-memory-ranking/DEEP_DIVE.md) · [Textbook](lessons/82-memory-ranking/TEXTBOOK.md) |
| [83. Maximal marginal relevance for context diversity](lessons/83-mmr/README.md) | L3  \|  A relevance 1,B .9,C .7; sim(A,B)=1,sim(A,C)=0, λ=.5: after A choose C. | [Exercise](lessons/83-mmr/exercise.py) · [Solution](lessons/83-mmr/solution.py) · [Tests](lessons/83-mmr/test_lab.py) · [Deep dive](lessons/83-mmr/DEEP_DIVE.md) · [Textbook](lessons/83-mmr/TEXTBOOK.md) |
| [84. Budgeted evidence coverage](lessons/84-evidence-cover/README.md) | L3  \|  Budget 3; A covers {x,y} costs 2, B covers {z} costs 1, C covers {x} costs 2. A and B cover all. | [Exercise](lessons/84-evidence-cover/exercise.py) · [Solution](lessons/84-evidence-cover/solution.py) · [Tests](lessons/84-evidence-cover/test_lab.py) · [Deep dive](lessons/84-evidence-cover/DEEP_DIVE.md) · [Textbook](lessons/84-evidence-cover/TEXTBOOK.md) |
| [94. Dependency-aware context packing](lessons/94-context-dependencies/README.md) | L3  \|  A costs 4 depends on B cost 3; budget 6 cannot include A; B may still fit independently. | [Exercise](lessons/94-context-dependencies/exercise.py) · [Solution](lessons/94-context-dependencies/solution.py) · [Tests](lessons/94-context-dependencies/test_lab.py) · [Deep dive](lessons/94-context-dependencies/DEEP_DIVE.md) · [Textbook](lessons/94-context-dependencies/TEXTBOOK.md) |

[↑ Contents](#contents)

<a name="part-5"></a>

## Part 5 · Harness, distributed systems and security

**Learn:** Handle crashes, authorization, overload, costs, deadlines and observability.

**Prerequisites:** Parts 1 and 3; SQL transactions before outbox; Part 4 for retrieval ACLs.

**Skip if:** Backend/SRE engineers can test out of familiar queues, SQL and SLOs; do not skip unfamiliar agent approvals, trust boundaries or ambiguous side effects.

**Exit check:** Demonstrate recovery with no duplicate fake effects, tenant isolation, bounded overload and a failure trace.

![Harness, distributed systems and security](docs/diagrams/production-topology.svg)

| Lesson | What you learn | Practice and deeper study |
|---|---|---|
| [13. Harnesses, checkpoints and idempotency](lessons/13-harness/README.md) | The runtime around the model: durable state, idempotency keys, recovery. | [Exercise](lessons/13-harness/exercise.py) · [Solution](lessons/13-harness/solution.py) · [Tests](lessons/13-harness/test_lab.py) · [Deep dive](lessons/13-harness/DEEP_DIVE.md) · [Textbook](lessons/13-harness/TEXTBOOK.md) · [📓 Core Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/13-harness/notebook.ipynb) · [📓 Research Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/13-harness/research.ipynb) · [Research code](lessons/13-harness/research.py) |
| [27. Durable workflow checkpoints](lessons/27-checkpoint/README.md) | Persist after success so a crash resumes instead of restarting. | [Exercise](lessons/27-checkpoint/exercise.py) · [Solution](lessons/27-checkpoint/solution.py) · [Tests](lessons/27-checkpoint/test_lab.py) · [Deep dive](lessons/27-checkpoint/DEEP_DIVE.md) · [Textbook](lessons/27-checkpoint/TEXTBOOK.md) |
| [28. Transactional outbox and deduplication](lessons/28-outbox/README.md) | Business change and outbox event in one transaction; at-least-once delivery. | [Exercise](lessons/28-outbox/exercise.py) · [Solution](lessons/28-outbox/solution.py) · [Tests](lessons/28-outbox/test_lab.py) · [Deep dive](lessons/28-outbox/DEEP_DIVE.md) · [Textbook](lessons/28-outbox/TEXTBOOK.md) |
| [40. Deterministic replay and event-sourced execution](lessons/40-deterministic-replay/README.md) | Rebuild state by folding an ordered event history; record nondeterminism, never re-execute it. | [Exercise](lessons/40-deterministic-replay/exercise.py) · [Solution](lessons/40-deterministic-replay/solution.py) · [Tests](lessons/40-deterministic-replay/test_lab.py) · [Deep dive](lessons/40-deterministic-replay/DEEP_DIVE.md) · [Textbook](lessons/40-deterministic-replay/TEXTBOOK.md) |
| [41. Worker leases and fencing tokens](lessons/41-fencing-tokens/README.md) | Monotonic fencing tokens reject writes from stale workers after a lease expires. | [Exercise](lessons/41-fencing-tokens/exercise.py) · [Solution](lessons/41-fencing-tokens/solution.py) · [Tests](lessons/41-fencing-tokens/test_lab.py) · [Deep dive](lessons/41-fencing-tokens/DEEP_DIVE.md) · [Textbook](lessons/41-fencing-tokens/TEXTBOOK.md) |
| [96. Saga compensation for partial workflows](lessons/96-saga/README.md) | L4  \|  Reserve stock, reserve payment, fail shipment: compensate payment then stock. | [Exercise](lessons/96-saga/exercise.py) · [Solution](lessons/96-saga/solution.py) · [Tests](lessons/96-saga/test_lab.py) · [Deep dive](lessons/96-saga/DEEP_DIVE.md) · [Textbook](lessons/96-saga/TEXTBOOK.md) |
| [16. Security, permissions and human approval](lessons/16-security/README.md) | Prompt-injection defense: permissions enforced outside the model. | [Exercise](lessons/16-security/exercise.py) · [Solution](lessons/16-security/solution.py) · [Tests](lessons/16-security/test_lab.py) · [Deep dive](lessons/16-security/DEEP_DIVE.md) · [Textbook](lessons/16-security/TEXTBOOK.md) |
| [29. Approval binding and replay protection](lessons/29-approval/README.md) | Approvals bound to actor, action, canonical arguments, expiry and nonce. | [Exercise](lessons/29-approval/exercise.py) · [Solution](lessons/29-approval/solution.py) · [Tests](lessons/29-approval/test_lab.py) · [Deep dive](lessons/29-approval/DEEP_DIVE.md) · [Textbook](lessons/29-approval/TEXTBOOK.md) |
| [30. Tenant isolation and retrieval ACLs](lessons/30-tenant-isolation/README.md) | Authorization enforced before ranking, not after generation. | [Exercise](lessons/30-tenant-isolation/exercise.py) · [Solution](lessons/30-tenant-isolation/solution.py) · [Tests](lessons/30-tenant-isolation/test_lab.py) · [Deep dive](lessons/30-tenant-isolation/DEEP_DIVE.md) · [Textbook](lessons/30-tenant-isolation/TEXTBOOK.md) |
| [42. Prompt injection and authority boundaries](lessons/42-authority-boundaries/README.md) | Tool output is data, not authorization; the runtime is the reference monitor. | [Exercise](lessons/42-authority-boundaries/exercise.py) · [Solution](lessons/42-authority-boundaries/solution.py) · [Tests](lessons/42-authority-boundaries/test_lab.py) · [Deep dive](lessons/42-authority-boundaries/DEEP_DIVE.md) · [Textbook](lessons/42-authority-boundaries/TEXTBOOK.md) |
| [95. Strict network egress policy for tools](lessons/95-egress-policy/README.md) | L4  \|  https://api.example.com/v1 passes exact allowed host; https://api.example.com.evil.test and user@host reject. | [Exercise](lessons/95-egress-policy/exercise.py) · [Solution](lessons/95-egress-policy/solution.py) · [Tests](lessons/95-egress-policy/test_lab.py) · [Deep dive](lessons/95-egress-policy/DEEP_DIVE.md) · [Textbook](lessons/95-egress-policy/TEXTBOOK.md) |
| [17. Production serving and reliability](lessons/17-production/README.md) | Liveness vs readiness, deadlines, circuit breakers and load limits. | [Exercise](lessons/17-production/exercise.py) · [Solution](lessons/17-production/solution.py) · [Tests](lessons/17-production/test_lab.py) · [Deep dive](lessons/17-production/DEEP_DIVE.md) · [Textbook](lessons/17-production/TEXTBOOK.md) |
| [31. Token bucket and admission control](lessons/31-rate-limit/README.md) | Refill-rate admission that allows bursts and denies the rest. | [Exercise](lessons/31-rate-limit/exercise.py) · [Solution](lessons/31-rate-limit/solution.py) · [Tests](lessons/31-rate-limit/test_lab.py) · [Deep dive](lessons/31-rate-limit/DEEP_DIVE.md) · [Textbook](lessons/31-rate-limit/TEXTBOOK.md) |
| [32. Cost budgets and reservations](lessons/32-budget/README.md) | Reserve worst-case cost before a call, settle with actual usage after. | [Exercise](lessons/32-budget/exercise.py) · [Solution](lessons/32-budget/solution.py) · [Tests](lessons/32-budget/test_lab.py) · [Deep dive](lessons/32-budget/DEEP_DIVE.md) · [Textbook](lessons/32-budget/TEXTBOOK.md) |
| [38. Bounded queues and backpressure](lessons/38-backpressure/README.md) | Little's Law, bounded admission and explicit rejection under overload. | [Exercise](lessons/38-backpressure/exercise.py) · [Solution](lessons/38-backpressure/solution.py) · [Tests](lessons/38-backpressure/test_lab.py) · [Deep dive](lessons/38-backpressure/DEEP_DIVE.md) · [Textbook](lessons/38-backpressure/TEXTBOOK.md) |
| [88. Deficit round-robin for variable-cost tools](lessons/88-fair-queue/README.md) | L4  \|  Tenant A job cost 3 and B three jobs cost 1, quantum 1: B completes small jobs while A accumulates credit. | [Exercise](lessons/88-fair-queue/exercise.py) · [Solution](lessons/88-fair-queue/solution.py) · [Tests](lessons/88-fair-queue/test_lab.py) · [Deep dive](lessons/88-fair-queue/DEEP_DIVE.md) · [Textbook](lessons/88-fair-queue/TEXTBOOK.md) |
| [97. End-to-end deadline propagation](lessons/97-deadline-propagation/README.md) | L4  \|  deadline=10, now=8, local limit=5 → 2 seconds; now=10 → 0. | [Exercise](lessons/97-deadline-propagation/exercise.py) · [Solution](lessons/97-deadline-propagation/solution.py) · [Tests](lessons/97-deadline-propagation/test_lab.py) · [Deep dive](lessons/97-deadline-propagation/DEEP_DIVE.md) · [Textbook](lessons/97-deadline-propagation/TEXTBOOK.md) |
| [15. Tracing, metrics and debugging](lessons/15-observability/README.md) | Logs, metrics and traces that connect spans within a request. | [Exercise](lessons/15-observability/exercise.py) · [Solution](lessons/15-observability/solution.py) · [Tests](lessons/15-observability/test_lab.py) · [Deep dive](lessons/15-observability/DEEP_DIVE.md) · [📓 Core Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/15-observability/notebook.ipynb) · [Textbook](lessons/15-observability/TEXTBOOK.md) |
| [44. Trace sampling and unbiased metrics](lessons/44-trace-sampling/README.md) | Head vs tail sampling; Horvitz–Thompson weighting restores unbiased rates. | [Exercise](lessons/44-trace-sampling/exercise.py) · [Solution](lessons/44-trace-sampling/solution.py) · [Tests](lessons/44-trace-sampling/test_lab.py) · [Deep dive](lessons/44-trace-sampling/DEEP_DIVE.md) · [Textbook](lessons/44-trace-sampling/TEXTBOOK.md) |
| [87. SLO error budgets and burn rates](lessons/87-error-budget/README.md) | L4  \|  SLO .99, 1000 requests, 20 failures: budget 10, remaining −10, burn 2. | [Exercise](lessons/87-error-budget/exercise.py) · [Solution](lessons/87-error-budget/solution.py) · [Tests](lessons/87-error-budget/test_lab.py) · [Deep dive](lessons/87-error-budget/DEEP_DIVE.md) · [Textbook](lessons/87-error-budget/TEXTBOOK.md) |

[↑ Contents](#contents)

<a name="part-6"></a>

## Part 6 · Evaluation science and release engineering

**Learn:** Measure outcome quality, traces, statistical uncertainty, quality-cost tradeoffs and release gates.

**Prerequisites:** A runnable agent; probability from Part 2.

**Skip if:** Experienced experimentation engineers may test out of statistics; retain state-based evaluation and agent release gates if new.

**Exit check:** Freeze a holdout, compare two policies with paired deltas and cost, define rollback.

![Evaluation science and release engineering](docs/diagrams/mermaid/14-evaluation.svg)

| Lesson | What you learn | Practice and deeper study |
|---|---|---|
| [14. Evaluation and regression testing](lessons/14-evaluation/README.md) | Golden datasets, held-out cases, task success measured separately from eloquence. | [Exercise](lessons/14-evaluation/exercise.py) · [Solution](lessons/14-evaluation/solution.py) · [Tests](lessons/14-evaluation/test_lab.py) · [Deep dive](lessons/14-evaluation/DEEP_DIVE.md) · [📓 Core Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/14-evaluation/notebook.ipynb) · [Textbook](lessons/14-evaluation/TEXTBOOK.md) |
| [34. Trajectory evaluation and state-based checks](lessons/34-trace-evals/README.md) | Judge the trace and end state, not just the fluent final answer. | [Exercise](lessons/34-trace-evals/exercise.py) · [Solution](lessons/34-trace-evals/solution.py) · [Tests](lessons/34-trace-evals/test_lab.py) · [Deep dive](lessons/34-trace-evals/DEEP_DIVE.md) · [Textbook](lessons/34-trace-evals/TEXTBOOK.md) |
| [33. Paired evaluation and bootstrap intervals](lessons/33-paired-evals/README.md) | Same-task comparisons with bootstrap intervals over paired differences. | [Exercise](lessons/33-paired-evals/exercise.py) · [Solution](lessons/33-paired-evals/solution.py) · [Tests](lessons/33-paired-evals/test_lab.py) · [Deep dive](lessons/33-paired-evals/DEEP_DIVE.md) · [Textbook](lessons/33-paired-evals/TEXTBOOK.md) · [📓 Research Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/33-paired-evals/research.ipynb) · [Research code](lessons/33-paired-evals/research.py) |
| [46. Evaluation leakage and grouped holdouts](lessons/46-grouped-eval-splits/README.md) | Split by group ID, not by row, so near-duplicates never cross the train/test boundary. | [Exercise](lessons/46-grouped-eval-splits/exercise.py) · [Solution](lessons/46-grouped-eval-splits/solution.py) · [Tests](lessons/46-grouped-eval-splits/test_lab.py) · [Deep dive](lessons/46-grouped-eval-splits/DEEP_DIVE.md) · [Textbook](lessons/46-grouped-eval-splits/TEXTBOOK.md) |
| [45. Calibrated confidence and selective prediction](lessons/45-calibration-abstention/README.md) | Brier score, coverage and selective risk; fit thresholds on validation only. | [Exercise](lessons/45-calibration-abstention/exercise.py) · [Solution](lessons/45-calibration-abstention/solution.py) · [Tests](lessons/45-calibration-abstention/test_lab.py) · [Deep dive](lessons/45-calibration-abstention/DEEP_DIVE.md) · [Textbook](lessons/45-calibration-abstention/TEXTBOOK.md) |
| [85. Expected calibration error and reliability bins](lessons/85-ece/README.md) | L5  \|  Rows (.9,true),(.1,false), 2 bins: both absolute gaps .1, ECE .1. | [Exercise](lessons/85-ece/exercise.py) · [Solution](lessons/85-ece/solution.py) · [Tests](lessons/85-ece/test_lab.py) · [Deep dive](lessons/85-ece/DEEP_DIVE.md) · [Textbook](lessons/85-ece/TEXTBOOK.md) |
| [86. Paired binary testing: exact McNemar](lessons/86-mcnemar/README.md) | L5  \|  b=0,c=4 gives two-sided p=.125; no discordance p=1. | [Exercise](lessons/86-mcnemar/exercise.py) · [Solution](lessons/86-mcnemar/solution.py) · [Tests](lessons/86-mcnemar/test_lab.py) · [Deep dive](lessons/86-mcnemar/DEEP_DIVE.md) · [Textbook](lessons/86-mcnemar/TEXTBOOK.md) |
| [36. Model cascades and quality-cost frontiers](lessons/36-model-routing/README.md) | Cheap model first, escalate on uncertainty; Pareto frontiers in quality, latency and cost. | [Exercise](lessons/36-model-routing/exercise.py) · [Solution](lessons/36-model-routing/solution.py) · [Tests](lessons/36-model-routing/test_lab.py) · [Deep dive](lessons/36-model-routing/DEEP_DIVE.md) · [Textbook](lessons/36-model-routing/TEXTBOOK.md) |
| [35. Canary rollout and release guardrails](lessons/35-release-gates/README.md) | Small-cohort canaries with monitoring, rollback and predefined gates. | [Exercise](lessons/35-release-gates/exercise.py) · [Solution](lessons/35-release-gates/solution.py) · [Tests](lessons/35-release-gates/test_lab.py) · [Deep dive](lessons/35-release-gates/DEEP_DIVE.md) · [Textbook](lessons/35-release-gates/TEXTBOOK.md) |
| [62. Unbiased finite-sample pass@k](lessons/62-pass-at-k/README.md) | L5  \|  n=5,c=2,k=2: 1−3/5×2/4=.7. | [Exercise](lessons/62-pass-at-k/exercise.py) · [Solution](lessons/62-pass-at-k/solution.py) · [Tests](lessons/62-pass-at-k/test_lab.py) · [Deep dive](lessons/62-pass-at-k/DEEP_DIVE.md) · [Textbook](lessons/62-pass-at-k/TEXTBOOK.md) |

[↑ Contents](#contents)

<a name="part-7"></a>

## Part 7 · Agent RL and post-training

**Learn:** Derive value updates, policy gradients, PPO, DPO, GRPO, RLOO and reward audits.

**Prerequisites:** Parts 2 and 6; basic derivatives.

**Skip if:** Optional for API/application/FDE work without policy training; RL researchers can test out of known objectives.

**Exit check:** Reproduce a small policy-gradient experiment and distinguish component experiments from full LLM training.

| Lesson | What you learn | Practice and deeper study |
|---|---|---|
| [70. MDP value iteration and Bellman optimality](lessons/70-value-iteration/README.md) | L5  \|  A state with self-loop reward 1 and γ=.5 has V=2; a terminal with no actions has 0. | [Exercise](lessons/70-value-iteration/exercise.py) · [Solution](lessons/70-value-iteration/solution.py) · [Tests](lessons/70-value-iteration/test_lab.py) · [Deep dive](lessons/70-value-iteration/DEEP_DIVE.md) · [Textbook](lessons/70-value-iteration/TEXTBOOK.md) |
| [47. Discounted returns and terminal masks](lessons/47-discounted-returns/README.md) | L5  \|  For rewards [1,2,3], done=[False,True,False], γ=.5 and bootstrap=4, returns are [2,2,5]. | [Exercise](lessons/47-discounted-returns/exercise.py) · [Solution](lessons/47-discounted-returns/solution.py) · [Tests](lessons/47-discounted-returns/test_lab.py) · [Deep dive](lessons/47-discounted-returns/DEEP_DIVE.md) · [Textbook](lessons/47-discounted-returns/TEXTBOOK.md) |
| [71. Tabular Q-learning update](lessons/71-q-learning/README.md) | L5  \|  old=2, r=1, next max=4, γ=.5, α=.1 → 2.1; terminal → 1.9. | [Exercise](lessons/71-q-learning/exercise.py) · [Solution](lessons/71-q-learning/solution.py) · [Tests](lessons/71-q-learning/test_lab.py) · [Deep dive](lessons/71-q-learning/DEEP_DIVE.md) · [Textbook](lessons/71-q-learning/TEXTBOOK.md) |
| [52. REINFORCE on a verifiable bandit](lessons/52-reinforce-bandit/README.md) | L5  \|  Reward is 1 for action 1, else 0. Exact gradient is p(1−p); repeated updates should increase p. | [Exercise](lessons/52-reinforce-bandit/exercise.py) · [Solution](lessons/52-reinforce-bandit/solution.py) · [Tests](lessons/52-reinforce-bandit/test_lab.py) · [Deep dive](lessons/52-reinforce-bandit/DEEP_DIVE.md) · [Textbook](lessons/52-reinforce-bandit/TEXTBOOK.md) |
| [48. Generalized advantage estimation](lessons/48-gae/README.md) | L5  \|  Rewards [1,2], values [.5,1,9], done [False,True], γ=.9 give δ=[1.4,1]. λ=.5 gives [1.85,1]. | [Exercise](lessons/48-gae/exercise.py) · [Solution](lessons/48-gae/solution.py) · [Tests](lessons/48-gae/test_lab.py) · [Deep dive](lessons/48-gae/DEEP_DIVE.md) · [Textbook](lessons/48-gae/TEXTBOOK.md) |
| [49. PPO clipped surrogate](lessons/49-ppo-objective/README.md) | L5  \|  At ratio 1.5, A=2 and ε=.2, surrogate=2.4; at ratio .5, A=-2, surrogate=-1.6. | [Exercise](lessons/49-ppo-objective/exercise.py) · [Solution](lessons/49-ppo-objective/solution.py) · [Tests](lessons/49-ppo-objective/test_lab.py) · [Deep dive](lessons/49-ppo-objective/DEEP_DIVE.md) · [Textbook](lessons/49-ppo-objective/TEXTBOOK.md) · [📓 Research Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/49-ppo-objective/research.ipynb) · [Research code](lessons/49-ppo-objective/research.py) |
| [50. Direct preference optimization loss](lessons/50-dpo-loss/README.md) | L5  \|  Identical policy/reference margins give loss log(2). A large positive preference margin approaches zero loss. | [Exercise](lessons/50-dpo-loss/exercise.py) · [Solution](lessons/50-dpo-loss/solution.py) · [Tests](lessons/50-dpo-loss/test_lab.py) · [Deep dive](lessons/50-dpo-loss/DEEP_DIVE.md) · [Textbook](lessons/50-dpo-loss/TEXTBOOK.md) |
| [51. GRPO group-relative advantages](lessons/51-grpo-advantages/README.md) | L5  \|  For [0,2] the normalized values approach [-1,1]. For [3,3] both are zero. | [Exercise](lessons/51-grpo-advantages/exercise.py) · [Solution](lessons/51-grpo-advantages/solution.py) · [Tests](lessons/51-grpo-advantages/test_lab.py) · [Deep dive](lessons/51-grpo-advantages/DEEP_DIVE.md) · [Textbook](lessons/51-grpo-advantages/TEXTBOOK.md) · [📓 Research Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/51-grpo-advantages/research.ipynb) · [Research code](lessons/51-grpo-advantages/research.py) |
| [72. Leave-one-out reward baselines](lessons/72-rloo/README.md) | L5  \|  Rewards [0,1,2] give [-1.5,0,1.5]. K=1 is undefined. | [Exercise](lessons/72-rloo/exercise.py) · [Solution](lessons/72-rloo/solution.py) · [Tests](lessons/72-rloo/test_lab.py) · [Deep dive](lessons/72-rloo/DEEP_DIVE.md) · [Textbook](lessons/72-rloo/TEXTBOOK.md) |
| [73. Reward hacking and proxy auditing](lessons/73-reward-audit/README.md) | L5  \|  Two format-perfect answers with one incorrect yield mean reward 1, correctness .5 and high-reward failure fraction .5. | [Exercise](lessons/73-reward-audit/exercise.py) · [Solution](lessons/73-reward-audit/solution.py) · [Tests](lessons/73-reward-audit/test_lab.py) · [Deep dive](lessons/73-reward-audit/DEEP_DIVE.md) · [Textbook](lessons/73-reward-audit/TEXTBOOK.md) |

[↑ Contents](#contents)

<a name="part-8"></a>

## Part 8 · LLM inference optimization

**Learn:** Derive online attention, KV memory, prefix caching, speculative sampling, batching and latency metrics.

**Prerequisites:** Parts 2 and 5.

**Skip if:** Optional for API-only developers; infra engineers may test out of known mechanisms, including simulation-versus-hardware distinctions.

**Exit check:** Verify distribution preservation and KV geometry; explain throughput/latency tradeoffs.

| Lesson | What you learn | Practice and deeper study |
|---|---|---|
| [54. Online softmax and tiled attention](lessons/54-online-attention/README.md) | L5  \|  Scores [1000,1000] with values [2,4] yield 3 without overflow; adding score 1001 must rescale prior terms. | [Exercise](lessons/54-online-attention/exercise.py) · [Solution](lessons/54-online-attention/solution.py) · [Tests](lessons/54-online-attention/test_lab.py) · [Deep dive](lessons/54-online-attention/DEEP_DIVE.md) · [Textbook](lessons/54-online-attention/TEXTBOOK.md) · [📓 Research Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/54-online-attention/research.ipynb) · [Research code](lessons/54-online-attention/research.py) |
| [55. KV cache memory and page fragmentation](lessons/55-kv-memory/README.md) | L5  \|  32 layers, 8 KV heads, head dim 128, bf16: 131072 bytes/token. Lengths [17,32] with block 16 allocate 64 slots, waste 15. | [Exercise](lessons/55-kv-memory/exercise.py) · [Solution](lessons/55-kv-memory/solution.py) · [Tests](lessons/55-kv-memory/test_lab.py) · [Deep dive](lessons/55-kv-memory/DEEP_DIVE.md) · [Textbook](lessons/55-kv-memory/TEXTBOOK.md) |
| [56. Prefix reuse and cache isolation](lessons/56-prefix-cache/README.md) | L5  \|  Cache (tenant-A, model-v1, [1,2,3]); [1,2,4] reuses two tokens only if the cache includes that prefix, same tenant and model. | [Exercise](lessons/56-prefix-cache/exercise.py) · [Solution](lessons/56-prefix-cache/solution.py) · [Tests](lessons/56-prefix-cache/test_lab.py) · [Deep dive](lessons/56-prefix-cache/DEEP_DIVE.md) · [Textbook](lessons/56-prefix-cache/TEXTBOOK.md) |
| [57. Speculative sampling distribution correction](lessons/57-speculative-sampling/README.md) | L5  \|  p=[.8,.2], q=[.5,.5]: accepted mass [.5,.2], rejection .3, residual [.3,0]. | [Exercise](lessons/57-speculative-sampling/exercise.py) · [Solution](lessons/57-speculative-sampling/solution.py) · [Tests](lessons/57-speculative-sampling/test_lab.py) · [Deep dive](lessons/57-speculative-sampling/DEEP_DIVE.md) · [Textbook](lessons/57-speculative-sampling/TEXTBOOK.md) · [📓 Research Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/57-speculative-sampling/research.ipynb) · [Research code](lessons/57-speculative-sampling/research.py) |
| [58. Continuous batching scheduling](lessons/58-continuous-batching/README.md) | L5  \|  For lengths [1,5,1,1], capacity 2, static finish [1,5,6,6]; continuous [1,5,2,3]. | [Exercise](lessons/58-continuous-batching/exercise.py) · [Solution](lessons/58-continuous-batching/solution.py) · [Tests](lessons/58-continuous-batching/test_lab.py) · [Deep dive](lessons/58-continuous-batching/DEEP_DIVE.md) · [Textbook](lessons/58-continuous-batching/TEXTBOOK.md) |
| [98. TTFT, inter-token latency and throughput](lessons/98-stream-latency/README.md) | L5  \|  start=0, token times [.5,.7,1.] → TTFT .5, gaps [.2,.3], mean .25, throughput 3/s. | [Exercise](lessons/98-stream-latency/exercise.py) · [Solution](lessons/98-stream-latency/solution.py) · [Tests](lessons/98-stream-latency/test_lab.py) · [Deep dive](lessons/98-stream-latency/DEEP_DIVE.md) · [Textbook](lessons/98-stream-latency/TEXTBOOK.md) |

[↑ Contents](#contents)

<a name="part-9"></a>

## Part 9 · Coding agents and repository engineering

**Learn:** Index symbols and dependencies, retrieve code context, guard patches and select tests.

**Prerequisites:** Parts 1,3,5; context budgeting from 4.

**Skip if:** Optional outside coding agents; software tooling experts may test out of AST and graph basics, but verify stale edit and sandbox checks.

**Exit check:** Build a repository agent that rejects stale patches and escaped paths, tests changes before publication.

| Lesson | What you learn | Practice and deeper study |
|---|---|---|
| [59. Python AST symbol indexing](lessons/59-ast-index/README.md) | L3  \|  class A with method run has symbols A and A.run; nested def helper under run becomes A.run.helper. | [Exercise](lessons/59-ast-index/exercise.py) · [Solution](lessons/59-ast-index/solution.py) · [Tests](lessons/59-ast-index/test_lab.py) · [Deep dive](lessons/59-ast-index/DEEP_DIVE.md) · [Textbook](lessons/59-ast-index/TEXTBOOK.md) |
| [60. Bounded repository context windows](lessons/60-file-windows/README.md) | L3  \|  Lines 4–10 with max_lines=3 returns lines 4–6 and marks truncated. | [Exercise](lessons/60-file-windows/exercise.py) · [Solution](lessons/60-file-windows/solution.py) · [Tests](lessons/60-file-windows/test_lab.py) · [Deep dive](lessons/60-file-windows/DEEP_DIVE.md) · [Textbook](lessons/60-file-windows/TEXTBOOK.md) |
| [61. Guarded edits and optimistic concurrency](lessons/61-guarded-edits/README.md) | L4  \|  If the hash is from 'x=1' but content is now 'x=2', the edit must fail even when another matching fragment exists. | [Exercise](lessons/61-guarded-edits/exercise.py) · [Solution](lessons/61-guarded-edits/solution.py) · [Tests](lessons/61-guarded-edits/test_lab.py) · [Deep dive](lessons/61-guarded-edits/DEEP_DIVE.md) · [Textbook](lessons/61-guarded-edits/TEXTBOOK.md) |
| [89. Static import dependency extraction](lessons/89-import-graph/README.md) | L3  \|  import a.b, c; from .utils import f; from .. import x → {'a.b','c','.utils','..'}. | [Exercise](lessons/89-import-graph/exercise.py) · [Solution](lessons/89-import-graph/solution.py) · [Tests](lessons/89-import-graph/test_lab.py) · [Deep dive](lessons/89-import-graph/DEEP_DIVE.md) · [Textbook](lessons/89-import-graph/TEXTBOOK.md) |
| [90. Reverse dependency change-impact analysis](lessons/90-change-impact/README.md) | L3  \|  A→B,B→C and D independent; change C affects {A,B,C}. | [Exercise](lessons/90-change-impact/exercise.py) · [Solution](lessons/90-change-impact/solution.py) · [Tests](lessons/90-change-impact/test_lab.py) · [Deep dive](lessons/90-change-impact/DEEP_DIVE.md) · [Textbook](lessons/90-change-impact/TEXTBOOK.md) |
| [91. Exact line-hunk patch application](lessons/91-line-hunks/README.md) | L4  \|  ['a','b','c'], replace line 2 ['b']→['B','B2'], line 3 ['c']→[] yields ['a','B','B2']. | [Exercise](lessons/91-line-hunks/exercise.py) · [Solution](lessons/91-line-hunks/solution.py) · [Tests](lessons/91-line-hunks/test_lab.py) · [Deep dive](lessons/91-line-hunks/DEEP_DIVE.md) · [Textbook](lessons/91-line-hunks/TEXTBOOK.md) |
| [92. Repository path containment and symlinks](lessons/92-path-boundary/README.md) | L4  \|  root /repo, relative src/a.py passes; ../secret and link outside root reject. | [Exercise](lessons/92-path-boundary/exercise.py) · [Solution](lessons/92-path-boundary/solution.py) · [Tests](lessons/92-path-boundary/test_lab.py) · [Deep dive](lessons/92-path-boundary/DEEP_DIVE.md) · [Textbook](lessons/92-path-boundary/TEXTBOOK.md) |
| [93. Regression test selection from coverage](lessons/93-test-selection/README.md) | L4  \|  t1 covers a,b costs 2; t2 covers c costs 1; budget 3 covers a,b,c. | [Exercise](lessons/93-test-selection/exercise.py) · [Solution](lessons/93-test-selection/solution.py) · [Tests](lessons/93-test-selection/test_lab.py) · [Deep dive](lessons/93-test-selection/DEEP_DIVE.md) · [Textbook](lessons/93-test-selection/TEXTBOOK.md) |

[↑ Contents](#contents)

<a name="part-10"></a>

## Part 10 · Multimodal and voice agents

**Learn:** Align timestamped evidence and detect conversational turns from streams.

**Prerequisites:** Parts 2–3 and 5.

**Skip if:** Optional for text-only systems; speech engineers may test out of interval/VAD basics.

**Exit check:** Measure endpoint delay and turn split/merge errors; distinguish acoustic activity from semantic completion.

| Lesson | What you learn | Practice and deeper study |
|---|---|---|
| [99. Multimodal timestamp alignment](lessons/99-temporal-alignment/README.md) | L5  \|  Window [2,5), evidence [1,3) overlaps 1, [5,7) overlaps 0. | [Exercise](lessons/99-temporal-alignment/exercise.py) · [Solution](lessons/99-temporal-alignment/solution.py) · [Tests](lessons/99-temporal-alignment/test_lab.py) · [Deep dive](lessons/99-temporal-alignment/DEEP_DIVE.md) · [Textbook](lessons/99-temporal-alignment/TEXTBOOK.md) |
| [100. Voice agent turn segmentation with hysteresis](lessons/100-vad-turns/README.md) | L5  \|  Frames [0,1,1,0,1,0,0], onset=2, offset=2 → interval [1,5). | [Exercise](lessons/100-vad-turns/exercise.py) · [Solution](lessons/100-vad-turns/solution.py) · [Tests](lessons/100-vad-turns/test_lab.py) · [Deep dive](lessons/100-vad-turns/DEEP_DIVE.md) · [Textbook](lessons/100-vad-turns/TEXTBOOK.md) |

[↑ Contents](#contents)

<a name="part-11"></a>

## Part 11 · End-to-end projects and capstones

**Learn:** Combine mechanisms into testable offline agents. These demos are runnable teaching baselines, not live LLM integrations or production services.

**Prerequisites:** Part 3; recommended additional parts below.

**Skip if:** Already have a comparable tested project with reproducible evaluation. Choose at least one relevant project rather than doing all twelve.

**Exit check:** Demonstrate task success, failure recovery, tests and a documented limitation.

| Project | Run from repository root | Recommended parts |
|---|---|---|
| [Customer support](capstone/README.md) | `python capstone/demo.py` | 3,5 |
| [Knowledge retrieval](capstone/README.md) | `python capstone/knowledge_demo.py` | 4 |
| [Evidence-first research agent](projects/research/README.md) | `python -m projects.demo research` | 3,4,6 |
| [Durable workflow with recovery](projects/durable/README.md) | `python -m projects.demo durable` | 5 |
| [Version-aware memory agent](projects/memory/README.md) | `python -m projects.demo memory` | 4,5 |
| [Cost-aware model cascade](projects/cascade/README.md) | `python -m projects.demo cascade` | 6 |
| [Repository navigation and guarded code edit agent](projects/coding/README.md) | `python -m projects.demo coding` | 9,5 |
| [Data analysis agent with typed queries](projects/analytics/README.md) | `python -m projects.demo analytics` | 3,5 |
| [Scheduling assistant with explicit approval](projects/calendar/README.md) | `python -m projects.demo calendar` | 3,5 |
| [Document extraction and schema validation](projects/extraction/README.md) | `python -m projects.demo extraction` | 2,3 |
| [SRE incident triage agent](projects/incident/README.md) | `python -m projects.demo incident` | 5,6 |
| [Multimodal evidence routing simulator](projects/multimodal/README.md) | `python -m projects.demo multimodal` | 10 |

[Capstone extensions (8 tracks)](capstone/README.md) · [Expert design assignments and review rubric](docs/EXPERT.md) · [Optional live-model example (not live-tested)](examples/live_model.py)

[↑ Contents](#contents)

<a name="part-12"></a>

## Part 12 · 50 classic papers: reading and reproduction

**Learn:** Study primary research using bilingual expanded study guides with assumptions, limitations and reproduction plans. Full replications of all 50 papers have not been run.

**Prerequisites:** Complete the corresponding topic part first.

**Skip if:** Application learners can select papers relevant to their projects. If you know a paper, explain its mechanism and limitations; research learners should reproduce selected components.

**Exit check:** Explain a paper, reproduce one mechanism and document evidence and deviations.

### LLM foundations and instruction tuning (recommended Part 2)

| Paper / reading card | Field | Status |
|---|---|---|
| [01. Attention Is All You Need](papers/01.md) | Foundation | Study guide published |
| [02. Language Models are Few-Shot Learners](papers/02.md) | Foundation | Study guide published |
| [03. Training language models to follow instructions with human feedback](papers/03.md) | RL | Study guide published |

### Agent reasoning and tools (recommended Part 3)

| Paper / reading card | Field | Status |
|---|---|---|
| [04. Chain-of-Thought Prompting Elicits Reasoning in Large Language Models](papers/04.md) | Reasoning | Study guide published |
| [05. Self-Consistency Improves Chain of Thought Reasoning in Language Models](papers/05.md) | Reasoning | Study guide published |
| [06. ReAct: Synergizing Reasoning and Acting in Language Models](papers/06.md) | Agent | Study guide published |
| [07. Toolformer: Language Models Can Teach Themselves to Use Tools](papers/07.md) | Agent | Study guide published |
| [08. Reflexion: Language Agents with Verbal Reinforcement Learning](papers/08.md) | Agent | Study guide published |
| [09. Self-Refine: Iterative Refinement with Self-Feedback](papers/09.md) | Agent | Study guide published |
| [10. Tree of Thoughts: Deliberate Problem Solving with Large Language Models](papers/10.md) | Reasoning | Study guide published |
| [11. Language Agent Tree Search Unifies Reasoning, Acting, and Planning in Language Models](papers/11.md) | Reasoning | Study guide published |
| [12. Large Language Models as Optimizers](papers/12.md) | Reasoning | Study guide published |

### Memory and retrieval (recommended Part 4)

| Paper / reading card | Field | Status |
|---|---|---|
| [13. Generative Agents: Interactive Simulacra of Human Behavior](papers/13.md) | Memory | Study guide published |
| [14. MemGPT: Towards LLMs as Operating Systems](papers/14.md) | Memory | Study guide published |
| [15. Lost in the Middle: How Language Models Use Long Contexts](papers/15.md) | Memory | Study guide published |
| [16. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](papers/16.md) | Retrieval | Study guide published |
| [17. Dense Passage Retrieval for Open-Domain Question Answering](papers/17.md) | Retrieval | Study guide published |
| [18. BEIR: A Heterogeneous Benchmark for Zero-shot Evaluation of Information Retrieval Models](papers/18.md) | Retrieval | Study guide published |
| [19. ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT](papers/19.md) | Retrieval | Study guide published |
| [20. HyDE: Precise Zero-Shot Dense Retrieval without Relevance Labels](papers/20.md) | Retrieval | Study guide published |
| [21. Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection](papers/21.md) | Retrieval | Study guide published |
| [22. RAPTOR: Recursive Abstractive Processing for Tree-Organized Retrieval](papers/22.md) | Retrieval | Study guide published |
| [23. Retrieval-Augmented Generation for Large Language Models: A Survey](papers/23.md) | Retrieval | Study guide published |

### Post-training and RL (recommended Part 7)

| Paper / reading card | Field | Status |
|---|---|---|
| [24. Proximal Policy Optimization Algorithms](papers/24.md) | RL | Study guide published |
| [25. Trust Region Policy Optimization](papers/25.md) | RL | Study guide published |
| [26. Policy Gradient Methods for Reinforcement Learning with Function Approximation](papers/26.md) | RL | Study guide published |
| [27. High-Dimensional Continuous Control Using Generalized Advantage Estimation](papers/27.md) | RL | Study guide published |
| [28. Direct Preference Optimization: Your Language Model is Secretly a Reward Model](papers/28.md) | RL | Study guide published |
| [29. DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models](papers/29.md) | RL | Study guide published |
| [30. Back to Basics: Revisiting REINFORCE Style Optimization for Learning from Human Feedback in LLMs](papers/30.md) | RL | Study guide published |
| [31. DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning](papers/31.md) | RL | Study guide published |

### Inference systems (recommended Part 8)

| Paper / reading card | Field | Status |
|---|---|---|
| [32. FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness](papers/32.md) | Inference | Study guide published |
| [33. FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning](papers/33.md) | Inference | Study guide published |
| [34. Efficient Memory Management for Large Language Model Serving with PagedAttention](papers/34.md) | Inference | Study guide published |
| [35. Fast Inference from Transformers via Speculative Decoding](papers/35.md) | Inference | Study guide published |
| [36. Accelerating Large Language Model Decoding with Speculative Sampling](papers/36.md) | Inference | Study guide published |
| [37. Orca: A Distributed Serving System for Transformer-Based Generative Models](papers/37.md) | Inference | Study guide published |
| [38. SGLang: Efficient Execution of Structured Language Model Programs](papers/38.md) | Inference | Study guide published |
| [39. DistServe: Disaggregating Prefill and Decoding for Goodput-optimized Large Language Model Serving](papers/39.md) | Inference | Study guide published |

### Coding agents (recommended Part 9)

| Paper / reading card | Field | Status |
|---|---|---|
| [40. SWE-bench: Can Language Models Resolve Real-World GitHub Issues?](papers/40.md) | Coding | Study guide published |
| [41. SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering](papers/41.md) | Coding | Study guide published |
| [42. RepoCoder: Repository-Level Code Completion Through Iterative Retrieval and Generation](papers/42.md) | Coding | Study guide published |
| [43. Evaluating Large Language Models Trained on Code](papers/43.md) | Coding | Study guide published |

### Agent evaluation and safety (recommended Part 5,6)

| Paper / reading card | Field | Status |
|---|---|---|
| [44. AgentBench: Evaluating LLMs as Agents](papers/44.md) | Benchmark | Study guide published |
| [45. WebShop: Towards Scalable Real-World Web Interaction with Grounded Language Agents](papers/45.md) | Benchmark | Study guide published |
| [46. WebArena: A Realistic Web Environment for Building Autonomous Agents](papers/46.md) | Benchmark | Study guide published |
| [47. OSWorld: Benchmarking Multimodal Agents for Open-Ended Tasks in Real Computer Environments](papers/47.md) | Benchmark | Study guide published |
| [48. τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains](papers/48.md) | Benchmark | Study guide published |
| [49. GAIA: a benchmark for General AI Assistants](papers/49.md) | Benchmark | Study guide published |
| [50. AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents](papers/50.md) | Security | Study guide published |

[↑ Contents](#contents)

<a name="part-13"></a>

## Part 13 · Benchmarks and reproducible research

**Learn:** Compare baselines and ablations and report actual measured outputs and limitations.

**Prerequisites:** Part 6 and the relevant topic (4,7,8).

**Skip if:** Only seeking a first demo; return before making performance claims. Do not skip evaluation when comparing agents.

**Exit check:** Reproduce one experiment, save its result and distinguish measurement from simulation.

| Resource | Scope | Run / evidence |
|---|---|---|
| [Benchmark protocol](benchmarks/README.md) | Real public BEIR SciFact retrieval; synthetic component studies; future protocols | `python -m benchmarks.scifact --download` · `python -m benchmarks.components` |
| [First measured results](benchmarks/RESULTS.md) | Actual SciFact scores and synthetic component outputs, not full agent/GPU scores | [CI run](https://github.com/chenhuiyu/agent-engineering-from-scratch/actions/runs/48977741397) |
| [12 expanded textbook research experiments](textbook/README.md) | Synthetic research modules and notebooks, all linked directly above | `python -m textbook.run_research` · [CI run](https://github.com/chenhuiyu/agent-engineering-from-scratch/actions/runs/48983452921) |

Future unrun protocols: SWE-bench, AgentBench, AgentDojo (see benchmark protocol). Simulated ticks are not GPU latency; toy reward experiments are not full LLM training.

[↑ Contents](#contents)

<a name="part-14"></a>

## Part 14 · Interview, architecture defense and further learning

**Learn:** Consolidate through coding, design, debugging, FDE scenarios and architecture defense; consult selected learning resources.

**Prerequisites:** Parts 1–6 for generalist interviews; choose advanced topics by role.

**Skip if:** No current interview goal; use resources and architecture rubric when useful.

**Exit check:** Complete a relevant mock and defend one design tradeoff with tests.

### Interview bank (60 questions)

60 questions with answer outlines, plus mock-interview plans. Start at the [landing page](docs/INTERVIEW.md).

![Coding drills map: correctness under failure (6 questions)](docs/diagrams/localized/interview-coding-map-correctness.svg)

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

### Study and architecture guides

![Capstone: a customer support agent](docs/diagrams/mermaid/capstone.svg)

| Item | What it is |
|---|---|
| [Capstone: a customer support agent](capstone/README.md) | Build a local support agent from components, not a framework: deterministic simulator, synthetic order store, explicit tenant authorization. |
| [24-week mastery path](docs/STUDY_GUIDE.md) | Study plan: 8–12 hours a week, approximately 192–288 hours, following curriculum order rather than numeric IDs. |
| [Expert studies and architecture design](docs/EXPERT.md) | Research and design assignments: RFCs, experiments and architecture studies, not production systems. |
| [Annotated learning resources](docs/RESOURCES.md) | Official textbooks, papers and engineering blogs; pin current official API and protocol versions. |

### Contributing and license

[Interview drills](docs/INTERVIEW.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

SciFact uses a real public dataset; other offline examples use synthetic fixtures. Core labs require no API key. Optional live model example requires a network and key and is not live-tested. Licensed under the [MIT License](LICENSE).

[All 100 deep dives (alternative index)](docs/DEEP_DIVES.md) · [12 textbook chapters (alternative index)](textbook/README.md) · [Advanced algorithms index](docs/ADVANCED.md) · [Mastery index](docs/MASTERY.md) · [Foundation readings index](docs/foundations/README.md)

[↑ Contents](#contents)
