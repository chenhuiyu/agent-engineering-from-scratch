# Annotated learning resources
[English](RESOURCES.md) · [中文](RESOURCES.zh-CN.md)
Prefer official textbooks, papers and engineering blogs. Selected agent/harness/eval guides and Google ML resources were checked on 2026-12-12; remaining stable reference entry points were not individually verified. Pin current official API/protocol versions. Do not depend on retired hosted evaluation products.
| Resource | Reading task |
|---|---|
| [Python tutorial](https://docs.python.org/3/tutorial/) | Types, functions, exceptions and classes |
| [MDN HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP) | Methods, statuses, headers and caching |
| [asyncio](https://docs.python.org/3/library/asyncio-task.html) | Tasks, cancellation and TaskGroup |
| [Google ML Crash Course](https://developers.google.com/machine-learning/crash-course/) | Probability, classification, embeddings; exercises |
| [Stanford CS336 2025](https://stanford-cs336.github.io/spring2025/) | Tokenization, architecture and inference; lectures and assignments |
| [Building effective agents](https://www.anthropic.com/research/building-effective-agents) | Workflow patterns and agent tradeoffs |
| [ReAct](https://arxiv.org/abs/2210.03629) | Action-observation loop; compare with runtime |
| [Context engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) | Compaction, selective retrieval, task state |
| [Harnesses](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents) | Persistent progress and failure recovery |
| [Harness architecture](https://www.anthropic.com/research/harness-design-long-running-apps) | Compare harness design and model ability |
| [IR book](https://nlp.stanford.edu/IR-book/) | Inverted indexes, ranking, evaluation |
| [RAG paper](https://arxiv.org/abs/2005.11401) | Retrieval plus generation |
| [Memory literature](https://github.com/chenhuiyu/awesome-llm-memory) | Memory methods and benchmarks |
| [MCP spec](https://modelcontextprotocol.io/specification) | Pin revision; lifecycle and security |
| [OpenAI agent evaluation](https://developers.openai.com/api/docs/guides/agent-evals) | Trace checks and task-level evaluation |
| [OpenAI cookbook agents](https://developers.openai.com/cookbook/topic/agents) | Live integration examples; verify current API |
| [Google SRE](https://sre.google/sre-book/table-of-contents/) | SLOs, overload, incident response |
| [OWASP agent security](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html) | Threat modeling and least privilege |
| [AWS retries](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) | Timeout budgets, retry jitter |
| [SWE-bench](https://www.swebench.com/) | Coding agent evaluation; study task selection and harness |
| [WebArena](https://webarena.dev/) | Browser tasks and end-state checking |
| [AgentBench](https://arxiv.org/abs/2308.03688) | Cross-environment agent evaluation |
| [tau-bench](https://arxiv.org/abs/2406.12045) | Tool-agent-user interactions and reliability |

## Visual map

![Course map: L0 systems to L5 architecture.](diagrams/mermaid/readme-overview.svg)

![Python basics: the building blocks everything else uses.](diagrams/mermaid/basics-python-basics-1.svg)

![Retrieval: how RAG turns documents into answers.](diagrams/mermaid/09-rag-retrieval.svg)
