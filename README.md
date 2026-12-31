# Agent Engineering from Scratch

[![CI](https://github.com/chenhuiyu/agent-engineering-from-scratch/actions/workflows/benchmark.yml/badge.svg)](https://github.com/chenhuiyu/agent-engineering-from-scratch/actions/workflows/benchmark.yml)
[![License: MIT](https://img.shields.io/github/license/chenhuiyu/agent-engineering-from-scratch)](LICENSE)
[![Stars](https://img.shields.io/github/stars/chenhuiyu/agent-engineering-from-scratch?style=social)](https://github.com/chenhuiyu/agent-engineering-from-scratch/stargazers)
[![Last commit](https://img.shields.io/github/last-commit/chenhuiyu/agent-engineering-from-scratch)](https://github.com/chenhuiyu/agent-engineering-from-scratch/commits)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org/)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)
[![Bilingual EN / 中文](https://img.shields.io/badge/language-English%20%7C%20%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-orange)](README.zh-CN.md)

**English** · [简体中文](README.zh-CN.md)

![Hands-on agent engineering: from tool calls to recovery and regression testing](docs/diagrams/home/agent-field-guide.en.svg)

## Build and debug an agent in plain Python

**A tool succeeds. The process crashes before the agent records the result. What happens on retry?**

Follow this failure through three lessons. [01 · Agent loop](lessons/06-agent-loop/TEXTBOOK.md) shows where the result returns to the model. [32 · Harness](lessons/13-harness/README.md) covers duplicate protection. [33 · Checkpoints](lessons/27-checkpoint/README.md) explains how work resumes. Before reading the solution, sketch what the tool and the agent each know at the moment of failure.

The course covers the agent loop, typed tool calling,
context budgeting, RAG, memory, MCP, multi-agent handoffs, checkpointing and recovery,
evaluation, guardrails, and release gates — each mechanism built by hand in plain Python,
with a runnable exercise, a reference solution, and deterministic tests.

**[▶ Start Lesson 01: The Agent Loop](lessons/06-agent-loop/TEXTBOOK.md)** ·
[Run the offline demo](#quickstart) ·
[Course map](#course-map) ·
[Watch the videos](#watch) ·
[中文版](README.zh-CN.md)

| 100 bilingual chapters | 12 offline projects | 50 paper guides | 60 interview questions | 100 video lessons |
|---|---|---|---|---|
| 61 core + 13 supplementary + 26 specialist, every chapter in English **and** 简体中文 | Runnable agents: support, research, memory, coding, SRE triage… | ReAct, RAG, SWE-bench, AgentBench, τ-bench… | Coding, system design, troubleshooting, FDE scenarios | Watch, then build the same mechanism yourself |

> **No API key. No GPU. No framework to install.** Core labs run offline on the Python
> standard library (3.11+), so every chapter is reproducible — and every claim is testable.
> If this course saves you a weekend of framework archaeology, a ⭐ star helps other
> engineers find it.

## Why "from scratch"?

- **Frameworks hide the failure modes.** Infinite loops, unvalidated tool arguments, context
  overflow, duplicated side effects after a restart, evals that grade themselves — you meet
  each one here first, in ~100 lines you fully understand, before it pages you in production.
- **Mechanisms transfer; APIs churn.** Tool contracts, idempotency keys, fencing tokens,
  pass@k, KV-cache budgeting: these survive every framework rewrite and every model release.
- **Every chapter is falsifiable.** Predict the output, run the exercise, break it with the
  included failure case, then check the exit criteria. No hand-waving, no unmeasured benchmarks:
  simulated results are labelled as simulated.

This is a course, not a production framework: the projects are teaching baselines with
synthetic fixtures. What you take away is the ability to build — and debug — the real thing.

## Who is this for?

| You are… | Start here |
|---|---|
| A backend / full-stack engineer moving into AI or agent roles | [Core track 01–61](#contents), in order |
| An MLE / AI engineer who has used LangChain-style frameworks and wants the internals, reliability, and evaluation depth | Core track, skipping what you can already implement; then the [specialist tracks](#part-7) |
| Preparing for Agent Engineer / FDE / AI Engineer interviews | Core track + the [60-question interview bank](docs/INTERVIEW.md) |
| New to programming or to LLMs | [Zero-experience primer](#part-0) and [supplementary topics S01–S13](#supplement) first |
| Going deep on RL post-training, inference systems, coding agents, or voice agents | [Specialist tracks A01–A26](#part-7) |
| A 中文读者 who prefers learning in Chinese | [简体中文版 README](README.zh-CN.md) — all 100 chapters are bilingual |

**Probably not for you if** you want a copy-paste production framework, GPU fine-tuning
recipes for frontier models, or prompt-engineering tricks without the systems underneath.

<a name="course-map"></a>

## Course map

Every chapter ships a bilingual textbook page, a starter exercise, a reference solution,
tests, and a deep dive. Work the core in order; treat the rest as electives.

| Track | Chapters | What you'll be able to do | Jump in |
|---|---|---|---|
| **01 · Agent Runtime** | 01–12 | Build the agent loop with hard stop conditions; validate typed tool calls; plan with workflows/DAGs; connect MCP tools; route multi-agent handoffs; search with beam search, UCB, MCTS, A\* | [Part 01](#part-3) |
| **02 · Context, Retrieval & Memory** | 13–31 | Budget context under token limits; build embeddings, BM25 + hybrid RAG; ground answers with evidence; version, expire, and correct long-term memory | [Part 02](#part-4) |
| **03 · Reliability, Safety & Observability** | 32–51 | Checkpoint and resume without repeating side effects; idempotency, outbox, saga, fencing tokens; approvals, tenant isolation, rate limits, budgets; trace and sample production runs | [Part 03](#part-5) |
| **04 · Evaluation, Routing & Release** | 52–61 | Write regression evals that catch real breakage; paired tests and McNemar; calibrate abstention; route models by cost/quality; ship behind release gates with error budgets | [Part 04](#part-6) |
| **Supplementary** | S01–S13 | Python, HTTP, async, SQL, plus LLM foundations: tokens, sampling, structured outputs, streaming | [Supplement](#supplement) |
| **A · RL & Post-training** | A01–A10 | Derive value iteration, GAE, PPO, DPO, GRPO, RLOO; audit reward hacking | [Track A](#part-7) |
| **B · Inference & Performance** | A11–A16 | Online softmax and tiled attention, KV-cache memory, prefix caching, speculative sampling, continuous batching, TTFT/throughput | [Track B](#part-8) |
| **C · Coding Agents** | A17–A24 | AST indexing, guarded edits, pass@k, test selection, change-impact analysis | [Track C](#part-9) |
| **D · Multimodal & Voice** | A25–A26 | Timestamp alignment and voice turn segmentation with hysteresis | [Track D](#part-10) |
| **Projects & capstones** | 12 projects | Assemble the mechanisms into tested offline agents: customer support, evidence-first research, durable workflows, coding, incident triage… | [Projects](#part-11) |
| **Paper guides** | 50 papers | Guided readings from ReAct and RAG to SWE-bench, WebArena, and AgentDojo | [Papers](#part-12) |
| **Interviews** | 60 questions | Coding, system design, troubleshooting, and FDE scenarios with answer outlines | [Interviews](#part-14) |

<a name="quickstart"></a>

## Quick start: run an agent in 2 minutes

Python 3.11+; **no API key or GPU required**. The repo is large (diagrams and notebooks),
so a blobless clone downloads files on demand instead of all ~177 MB up front:

```bash
git clone --depth 1 --filter=blob:none https://github.com/chenhuiyu/agent-engineering-from-scratch.git
cd agent-engineering-from-scratch
python -m projects.demo durable
```

Look for `"status": "finished"` and inspect the `trace`: the agent checks progress before
extracting and validating. The [recovery tests](projects/durable/README.md) verify that a
restart skips completed local steps. This offline demo does not call a live model or
guarantee exactly-once calls to external APIs.

![A practical first session / Agent Engineering](docs/workflow-overview.svg)

### A 30-minute first session

| Time | Task | Observable result |
| --- | --- | --- |
| 5 min | Read [Lesson 01: The agent loop](lessons/06-agent-loop/TEXTBOOK.md) | Identify the stop condition and tool boundary |
| 10 min | Run `python -m projects.demo durable` from the repository root | Find the final status and trace |
| 15 min | Open the [recovery walkthrough](projects/durable/README.md) | Explain which completed work the local restart skips and which external side effects still need protection |

<a name="watch"></a>

## Watch: video lessons

All 100 chapters have a video walkthrough — watch first, then build the mechanism yourself.
(The same 🎥 links appear in the chapter tables below.)

| # | Lesson | Video |
|---|---|---|
| S01 | Python for agent engineers | [▶ Watch](https://youtu.be/P1ys5O4Ucok) |
| S02 | HTTP, APIs and cursor pagination | [▶ Watch](https://youtu.be/cg_er-0fbJI) |
| S03 | Async I/O and bounded concurrency | [▶ Watch](https://youtu.be/HRXeOrx6duc) |
| S05 | LLMs, tokens and structured outputs | [▶ Watch](https://youtu.be/FOeOODcWH-A) |
| 01 | The agent loop: observe, act, stop | [▶ Watch](https://youtu.be/65fmHKoK0rQ) |
| 02 | Tool calling and typed contracts | [▶ Watch](https://youtu.be/Op2r7pjmtGQ) |
| 03 | Workflows, routing and planning | [▶ Watch](https://youtu.be/sFsxA7Yyjt0) |
| 04 | MCP and interoperability | [▶ Watch](https://youtu.be/pRnZz-cpvqo) |
| 05 | Multi-agent routing and handoffs | [▶ Watch](https://youtu.be/0ij8IPyfYz4) |
| 06 | Bounded beam search and planning | [▶ Watch](https://youtu.be/c9asbJSOJTQ) |
| 07 | Upper confidence bound for exploration | [▶ Watch](https://youtu.be/_2U2Kf9i31I) |
| 13 | Context engineering and budgeting | [▶ Watch](https://youtu.be/NVH81PeNrSM) |
| 15 | Embeddings, retrieval and RAG | [▶ Watch](https://youtu.be/oH2OL51Ltfs) |
| 21 | Session and long-term memory | [▶ Watch](https://youtu.be/39zLCCpFnxg) |

## How to read this course

- **Read the textbook:** the complete textbook is 100 bilingual chapters — one `TEXTBOOK.md`
  per lesson. [Start at 01 →](lessons/06-agent-loop/TEXTBOOK.md) and read in numbered order;
  every lesson page links its own textbook chapter.
- **Core first:** work through the [core track](#contents) (01–61) in order, then use the
  [supplementary topics](#supplement) (S01–S13) as needed, and the
  [specialist tracks](#part-7) (A01–A26) as electives.
- **Skip what you know:** every section lists what you'll learn, what you can skip, and an
  exit check — use the exit check, not your confidence, to decide.
- **Build, don't just read:** each chapter's exercise is the point. The solution and tests
  are there so you can verify, not so you can skip.

## Contributing

Found a confusing chapter, a broken link, or a translation that reads awkwardly?
That's a valuable contribution — see [CONTRIBUTING.md](CONTRIBUTING.md) for the friendly
on-ramp (typos and translation fixes very welcome) and the maintainer standards for
new lessons. And if the course helped you, **star the repo** so the next engineer
searching "how do agents actually work" finds it too. ⭐

---

<a name="contents"></a>

## Core track · Start at 01

**[01 Agent Loop & termination](lessons/06-agent-loop/TEXTBOOK.md)** → **[02 Tool calling & contracts](lessons/05-tool-calling/TEXTBOOK.md)** → **[03 Workflows, planning & DAGs](lessons/07-workflows-planning/TEXTBOOK.md)**

The 61 core lessons are numbered in study order. File paths keep their original lesson IDs, so existing links still work.

<a name="part-3"></a>

<details>
<summary><strong>01  /  Agent Runtime</strong></summary>

### 01  /  Agent Runtime

**Learn:** Build the agent loop, connect tools, plan, route and search under bounded budgets.

**Skip if:** Already able to explain and implement state, authorization, termination and handoff invariants; advanced search is optional for deterministic workflows.

**Exit check:** Build a bounded typed read-only agent and compare planning/search strategies.

![Agent runtime, tools and reasoning](docs/diagrams/agent-loop.svg)

| Lesson | What you'll learn | Practice and deeper study |
|---|---|---|
| [01. The agent loop: observe, act, stop](lessons/06-agent-loop/README.md) | Stop an agent from looping forever by giving it a clear exit and a hard step limit. | [Exercise](lessons/06-agent-loop/exercise.py) · [Solution](lessons/06-agent-loop/solution.py) · [Tests](lessons/06-agent-loop/test_lab.py) · [Deep dive](lessons/06-agent-loop/DEEP_DIVE.md) · [Textbook](lessons/06-agent-loop/TEXTBOOK.md) · [📓 Core Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/06-agent-loop/notebook.ipynb) · [📓 Research Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/06-agent-loop/research.ipynb) · [Research code](lessons/06-agent-loop/research.py) · [🎥 Video](https://youtu.be/65fmHKoK0rQ) |
| [02. Tool calling and typed contracts](lessons/05-tool-calling/README.md) | Let the model request an order lookup, but have your code validate the tool and arguments before it runs. | [Exercise](lessons/05-tool-calling/exercise.py) · [Solution](lessons/05-tool-calling/solution.py) · [Tests](lessons/05-tool-calling/test_lab.py) · [Deep dive](lessons/05-tool-calling/DEEP_DIVE.md) · [Textbook](lessons/05-tool-calling/TEXTBOOK.md) · [📓 Research Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/05-tool-calling/research.ipynb) · [Research code](lessons/05-tool-calling/research.py) · [🎥 Video](https://youtu.be/Op2r7pjmtGQ) |
| [03. Workflows, routing and planning](lessons/07-workflows-planning/README.md) | Break a task into steps and decide which can run together and which need to wait. | [Exercise](lessons/07-workflows-planning/exercise.py) · [Solution](lessons/07-workflows-planning/solution.py) · [Tests](lessons/07-workflows-planning/test_lab.py) · [Deep dive](lessons/07-workflows-planning/DEEP_DIVE.md) · [Textbook](lessons/07-workflows-planning/TEXTBOOK.md) · [🎥 Video](https://youtu.be/sFsxA7Yyjt0) |
| [04. MCP and interoperability](lessons/11-mcp/README.md) | Follow an MCP client as it connects, discovers tools, and makes its first call. | [Exercise](lessons/11-mcp/exercise.py) · [Solution](lessons/11-mcp/solution.py) · [Tests](lessons/11-mcp/test_lab.py) · [Deep dive](lessons/11-mcp/DEEP_DIVE.md) · [Textbook](lessons/11-mcp/TEXTBOOK.md) · [🎥 Video](https://youtu.be/pRnZz-cpvqo) |
| [05. Multi-agent routing and handoffs](lessons/12-multi-agent/README.md) | Route a request to the right agent and make sure only one agent owns actions that change data. | [Exercise](lessons/12-multi-agent/exercise.py) · [Solution](lessons/12-multi-agent/solution.py) · [Tests](lessons/12-multi-agent/test_lab.py) · [Deep dive](lessons/12-multi-agent/DEEP_DIVE.md) · [Textbook](lessons/12-multi-agent/TEXTBOOK.md) · [🎥 Video](https://youtu.be/0ij8IPyfYz4) |
| [06. Bounded beam search and planning](lessons/53-beam-search/README.md) | Keep several promising plans instead of committing to the one with the best first step. | [Exercise](lessons/53-beam-search/exercise.py) · [Solution](lessons/53-beam-search/solution.py) · [Tests](lessons/53-beam-search/test_lab.py) · [Deep dive](lessons/53-beam-search/DEEP_DIVE.md) · [Textbook](lessons/53-beam-search/TEXTBOOK.md) · [🎥 Video](https://youtu.be/c9asbJSOJTQ) |
| [07. Upper confidence bound for exploration](lessons/74-ucb/README.md) | Use UCB to decide when to stick with a known option and when to try one you know less about. | [Exercise](lessons/74-ucb/exercise.py) · [Solution](lessons/74-ucb/solution.py) · [Tests](lessons/74-ucb/test_lab.py) · [Deep dive](lessons/74-ucb/DEEP_DIVE.md) · [Textbook](lessons/74-ucb/TEXTBOOK.md) · [🎥 Video](https://youtu.be/_2U2Kf9i31I) |
| [08. Self-consistency and answer aggregation](lessons/75-self-consistency/README.md) | Sample several answers, normalize equivalent forms, and vote on the result. | [Exercise](lessons/75-self-consistency/exercise.py) · [Solution](lessons/75-self-consistency/solution.py) · [Tests](lessons/75-self-consistency/test_lab.py) · [Deep dive](lessons/75-self-consistency/DEEP_DIVE.md) · [Textbook](lessons/75-self-consistency/TEXTBOOK.md) · [🎥 Video](https://youtu.be/R35omiO5PpE) |
| [09. Best-of-N with an independent verifier](lessons/76-best-of-n/README.md) | Ask for multiple answers and let a separate checker pick one, rather than trusting the model to grade itself. | [Exercise](lessons/76-best-of-n/exercise.py) · [Solution](lessons/76-best-of-n/solution.py) · [Tests](lessons/76-best-of-n/test_lab.py) · [Deep dive](lessons/76-best-of-n/DEEP_DIVE.md) · [Textbook](lessons/76-best-of-n/TEXTBOOK.md) · [🎥 Video](https://youtu.be/oW-vde6vxO4) |
| [10. A* graph search and admissible heuristics](lessons/77-a-star/README.md) | Guide a search toward the goal with a distance estimate that never overstates the remaining cost. | [Exercise](lessons/77-a-star/exercise.py) · [Solution](lessons/77-a-star/solution.py) · [Tests](lessons/77-a-star/test_lab.py) · [Deep dive](lessons/77-a-star/DEEP_DIVE.md) · [Textbook](lessons/77-a-star/TEXTBOOK.md) · [🎥 Video](https://youtu.be/SL5nxUOMU2U) |
| [11. Monte Carlo tree search with UCT](lessons/78-mcts/README.md) | Simulate possible plans and spend more trials on branches that look promising. | [Exercise](lessons/78-mcts/exercise.py) · [Solution](lessons/78-mcts/solution.py) · [Tests](lessons/78-mcts/test_lab.py) · [Deep dive](lessons/78-mcts/DEEP_DIVE.md) · [Textbook](lessons/78-mcts/TEXTBOOK.md) · [🎥 Video](https://youtu.be/vqdIjVkaiUI) |
| [12. Critical-path planning under dependencies](lessons/79-critical-path/README.md) | Find the chain of tasks that sets the earliest finish time, so you know where speeding up helps. | [Exercise](lessons/79-critical-path/exercise.py) · [Solution](lessons/79-critical-path/solution.py) · [Tests](lessons/79-critical-path/test_lab.py) · [Deep dive](lessons/79-critical-path/DEEP_DIVE.md) · [Textbook](lessons/79-critical-path/TEXTBOOK.md) · [🎥 Video](https://youtu.be/xHaD5duhO-A) |

[↑ Contents](#contents)

</details>

<a name="part-4"></a>

<details>
<summary><strong>02  /  Context, Retrieval & Memory</strong></summary>

### 02  /  Context, Retrieval & Memory

**Learn:** Select evidence under token budgets, retrieve and ground answers, manage memory lifecycle and provenance.

**Skip if:** IR/RecSys engineers can test out of familiar retrieval topics; still review context compaction, memory scope, corrections and deletion.

**Exit check:** Build a grounded assistant, separate retrieval and answer evaluation, test memory correction.

![Context engineering, RAG and memory](docs/diagrams/rag-pipeline.svg)

| Lesson | What you'll learn | Practice and deeper study |
|---|---|---|
| [13. Context engineering and budgeting](lessons/08-context-engineering/README.md) | When the prompt budget is tight, keep the goal, constraints, and key evidence before trimming the rest. | [Exercise](lessons/08-context-engineering/exercise.py) · [Solution](lessons/08-context-engineering/solution.py) · [Tests](lessons/08-context-engineering/test_lab.py) · [Deep dive](lessons/08-context-engineering/DEEP_DIVE.md) · [Textbook](lessons/08-context-engineering/TEXTBOOK.md) · [📓 Research Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/08-context-engineering/research.ipynb) · [Research code](lessons/08-context-engineering/research.py) · [🎥 Video](https://youtu.be/NVH81PeNrSM) |
| [14. Cosine geometry and normalization](lessons/68-cosine-geometry/README.md) | See why two vectors with different lengths can still point in the same direction and score as similar. | [Exercise](lessons/68-cosine-geometry/exercise.py) · [Solution](lessons/68-cosine-geometry/solution.py) · [Tests](lessons/68-cosine-geometry/test_lab.py) · [Deep dive](lessons/68-cosine-geometry/DEEP_DIVE.md) · [Textbook](lessons/68-cosine-geometry/TEXTBOOK.md) · [🎥 Video](https://youtu.be/dGTqovVe7Go) |
| [15. Embeddings, retrieval and RAG](lessons/09-rag-retrieval/README.md) | Connect an agent to your documents so it retrieves evidence before answering. | [Exercise](lessons/09-rag-retrieval/exercise.py) · [Solution](lessons/09-rag-retrieval/solution.py) · [Tests](lessons/09-rag-retrieval/test_lab.py) · [Deep dive](lessons/09-rag-retrieval/DEEP_DIVE.md) · [Textbook](lessons/09-rag-retrieval/TEXTBOOK.md) · [📓 Core Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/09-rag-retrieval/notebook.ipynb) · [📓 Research Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/09-rag-retrieval/research.ipynb) · [Research code](lessons/09-rag-retrieval/research.py) · [🎥 Video](https://youtu.be/oH2OL51Ltfs) |
| [16. Chunking, indexing and provenance](lessons/21-chunking/README.md) | Split long documents into searchable chunks without losing the link back to the original text. | [Exercise](lessons/21-chunking/exercise.py) · [Solution](lessons/21-chunking/solution.py) · [Tests](lessons/21-chunking/test_lab.py) · [Deep dive](lessons/21-chunking/DEEP_DIVE.md) · [Textbook](lessons/21-chunking/TEXTBOOK.md) · [🎥 Video](https://youtu.be/dHaKt2p96-I) |
| [17. Lexical retrieval with BM25](lessons/22-bm25/README.md) | Use BM25 to make exact terms such as product codes count without letting common words dominate. | [Exercise](lessons/22-bm25/exercise.py) · [Solution](lessons/22-bm25/solution.py) · [Tests](lessons/22-bm25/test_lab.py) · [Deep dive](lessons/22-bm25/DEEP_DIVE.md) · [Textbook](lessons/22-bm25/TEXTBOOK.md) · [🎥 Video](https://youtu.be/Y1oHZ6GF5k8) |
| [18. Hybrid search and reciprocal rank fusion](lessons/23-hybrid/README.md) | Combine keyword and semantic search by their ranks without mixing incompatible scores. | [Exercise](lessons/23-hybrid/exercise.py) · [Solution](lessons/23-hybrid/solution.py) · [Tests](lessons/23-hybrid/test_lab.py) · [Deep dive](lessons/23-hybrid/DEEP_DIVE.md) · [Textbook](lessons/23-hybrid/TEXTBOOK.md) · [🎥 Video](https://youtu.be/kMKGiUTn-hg) |
| [19. Recall, MRR and nDCG](lessons/24-retrieval-metrics/README.md) | Measure whether search found the right sources and whether it ranked them high enough. | [Exercise](lessons/24-retrieval-metrics/exercise.py) · [Solution](lessons/24-retrieval-metrics/solution.py) · [Tests](lessons/24-retrieval-metrics/test_lab.py) · [Deep dive](lessons/24-retrieval-metrics/DEEP_DIVE.md) · [Textbook](lessons/24-retrieval-metrics/TEXTBOOK.md) · [🎥 Video](https://youtu.be/knadBE-ApNs) |
| [20. Late-interaction token retrieval](lessons/63-maxsim/README.md) | Score a document by matching each query token to its strongest token-level match. | [Exercise](lessons/63-maxsim/exercise.py) · [Solution](lessons/63-maxsim/solution.py) · [Tests](lessons/63-maxsim/test_lab.py) · [Deep dive](lessons/63-maxsim/DEEP_DIVE.md) · [Textbook](lessons/63-maxsim/TEXTBOOK.md) · [🎥 Video](https://youtu.be/dHNnsfCXig4) |
| [21. Session and long-term memory](lessons/10-memory/README.md) | Store agent memories in SQLite, track where they came from, and make them deletable. | [Exercise](lessons/10-memory/exercise.py) · [Solution](lessons/10-memory/solution.py) · [Tests](lessons/10-memory/test_lab.py) · [Deep dive](lessons/10-memory/DEEP_DIVE.md) · [Textbook](lessons/10-memory/TEXTBOOK.md) · [📓 Research Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/10-memory/research.ipynb) · [Research code](lessons/10-memory/research.py) · [🎥 Video](https://youtu.be/39zLCCpFnxg) |
| [22. Versioned memory and conflict resolution](lessons/25-memory-versioning/README.md) | Catch two writers editing the same memory before one silently overwrites the other. | [Exercise](lessons/25-memory-versioning/exercise.py) · [Solution](lessons/25-memory-versioning/solution.py) · [Tests](lessons/25-memory-versioning/test_lab.py) · [Deep dive](lessons/25-memory-versioning/DEEP_DIVE.md) · [Textbook](lessons/25-memory-versioning/TEXTBOOK.md) · [🎥 Video](https://youtu.be/Mx6AsSoge_8) |
| [23. Context compaction and evidence preservation](lessons/26-compaction/README.md) | Summarize a long conversation without losing the goal, key decisions, or links to the evidence. | [Exercise](lessons/26-compaction/exercise.py) · [Solution](lessons/26-compaction/solution.py) · [Tests](lessons/26-compaction/test_lab.py) · [Deep dive](lessons/26-compaction/DEEP_DIVE.md) · [Textbook](lessons/26-compaction/TEXTBOOK.md) · [🎥 Video](https://youtu.be/8cQ5aAhU14k) |
| [24. Evidence grounding and citation validation](lessons/37-grounding/README.md) | Check that a citation is accessible and actually supports the claim next to it. | [Exercise](lessons/37-grounding/exercise.py) · [Solution](lessons/37-grounding/solution.py) · [Tests](lessons/37-grounding/test_lab.py) · [Deep dive](lessons/37-grounding/DEEP_DIVE.md) · [Textbook](lessons/37-grounding/TEXTBOOK.md) · [🎥 Video](https://youtu.be/ssiE3_4w__o) |
| [25. Memory lineage, deletion and derived artifacts](lessons/43-memory-lineage/README.md) | When a memory is deleted, find summaries and other derived records that still contain it. | [Exercise](lessons/43-memory-lineage/exercise.py) · [Solution](lessons/43-memory-lineage/solution.py) · [Tests](lessons/43-memory-lineage/test_lab.py) · [Deep dive](lessons/43-memory-lineage/DEEP_DIVE.md) · [Textbook](lessons/43-memory-lineage/TEXTBOOK.md) · [🎥 Video](https://youtu.be/OELXBMbn_EQ) |
| [26. Byte-budgeted LRU cache](lessons/80-weighted-lru/README.md) | Evict the least recently used items until the new entry fits the cache's byte budget. | [Exercise](lessons/80-weighted-lru/exercise.py) · [Solution](lessons/80-weighted-lru/solution.py) · [Tests](lessons/80-weighted-lru/test_lab.py) · [Deep dive](lessons/80-weighted-lru/DEEP_DIVE.md) · [Textbook](lessons/80-weighted-lru/TEXTBOOK.md) · [🎥 Video](https://youtu.be/D_ZHyQ1Ih2c) |
| [27. TTL and time-aware memory retrieval](lessons/81-memory-ttl/README.md) | Give time-sensitive facts an expiry so an agent can't keep citing outdated information. | [Exercise](lessons/81-memory-ttl/exercise.py) · [Solution](lessons/81-memory-ttl/solution.py) · [Tests](lessons/81-memory-ttl/test_lab.py) · [Deep dive](lessons/81-memory-ttl/DEEP_DIVE.md) · [Textbook](lessons/81-memory-ttl/TEXTBOOK.md) · [🎥 Video](https://youtu.be/MAP-IT2ljI4) |
| [28. Recency, relevance and importance scoring](lessons/82-memory-ranking/README.md) | Rank memories by how relevant, important, and recent they are, rather than just choosing the latest. | [Exercise](lessons/82-memory-ranking/exercise.py) · [Solution](lessons/82-memory-ranking/solution.py) · [Tests](lessons/82-memory-ranking/test_lab.py) · [Deep dive](lessons/82-memory-ranking/DEEP_DIVE.md) · [Textbook](lessons/82-memory-ranking/TEXTBOOK.md) · [🎥 Video](https://youtu.be/pTFSG0URZg4) |
| [29. Maximal marginal relevance for context diversity](lessons/83-mmr/README.md) | After finding one good result, prefer another that adds information rather than repeating it. | [Exercise](lessons/83-mmr/exercise.py) · [Solution](lessons/83-mmr/solution.py) · [Tests](lessons/83-mmr/test_lab.py) · [Deep dive](lessons/83-mmr/DEEP_DIVE.md) · [Textbook](lessons/83-mmr/TEXTBOOK.md) · [🎥 Video](https://youtu.be/ULbLmQS2Cy8) |
| [30. Budgeted evidence coverage](lessons/84-evidence-cover/README.md) | Use a limited context budget to cover more distinct questions instead of taking only the highest scores. | [Exercise](lessons/84-evidence-cover/exercise.py) · [Solution](lessons/84-evidence-cover/solution.py) · [Tests](lessons/84-evidence-cover/test_lab.py) · [Deep dive](lessons/84-evidence-cover/DEEP_DIVE.md) · [Textbook](lessons/84-evidence-cover/TEXTBOOK.md) · [🎥 Video](https://youtu.be/knvNY7qhF3w) |
| [31. Dependency-aware context packing](lessons/94-context-dependencies/README.md) | Keep a code snippet with the definitions it needs, or leave it out if the full set won't fit. | [Exercise](lessons/94-context-dependencies/exercise.py) · [Solution](lessons/94-context-dependencies/solution.py) · [Tests](lessons/94-context-dependencies/test_lab.py) · [Deep dive](lessons/94-context-dependencies/DEEP_DIVE.md) · [Textbook](lessons/94-context-dependencies/TEXTBOOK.md) · [🎥 Video](https://youtu.be/dWA39V9Phy4) |

[↑ Contents](#contents)

</details>

<a name="part-5"></a>

<details>
<summary><strong>03  /  Reliability, Safety & Observability</strong></summary>

### 03  /  Reliability, Safety & Observability

**Learn:** Handle crashes, authorization, overload, costs, deadlines and observability.

**Skip if:** Backend/SRE engineers can test out of familiar queues, SQL and SLOs; do not skip unfamiliar agent approvals, trust boundaries or ambiguous side effects.

**Exit check:** Demonstrate recovery with no duplicate fake effects, tenant isolation, bounded overload and a failure trace.

![Harness, distributed systems and security](docs/diagrams/production-topology.svg)

| Lesson | What you'll learn | Practice and deeper study |
|---|---|---|
| [32. Harnesses, checkpoints and idempotency](lessons/13-harness/README.md) | Put state, retries, and duplicate protection outside the model so interrupted work can resume safely. | [Exercise](lessons/13-harness/exercise.py) · [Solution](lessons/13-harness/solution.py) · [Tests](lessons/13-harness/test_lab.py) · [Deep dive](lessons/13-harness/DEEP_DIVE.md) · [Textbook](lessons/13-harness/TEXTBOOK.md) · [📓 Core Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/13-harness/notebook.ipynb) · [📓 Research Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/13-harness/research.ipynb) · [Research code](lessons/13-harness/research.py) · [🎥 Video](https://youtu.be/2mIN56hHjEA) |
| [33. Durable workflow checkpoints](lessons/27-checkpoint/README.md) | Persist each completed step so a restarted process knows what not to repeat. | [Exercise](lessons/27-checkpoint/exercise.py) · [Solution](lessons/27-checkpoint/solution.py) · [Tests](lessons/27-checkpoint/test_lab.py) · [Deep dive](lessons/27-checkpoint/DEEP_DIVE.md) · [Textbook](lessons/27-checkpoint/TEXTBOOK.md) · [🎥 Video](https://youtu.be/LgxQWJnpKLA) |
| [34. Transactional outbox and deduplication](lessons/28-outbox/README.md) | Write business changes and pending events in one transaction, then deduplicate on receipt. | [Exercise](lessons/28-outbox/exercise.py) · [Solution](lessons/28-outbox/solution.py) · [Tests](lessons/28-outbox/test_lab.py) · [Deep dive](lessons/28-outbox/DEEP_DIVE.md) · [Textbook](lessons/28-outbox/TEXTBOOK.md) · [🎥 Video](https://youtu.be/ucZc9vFxhU8) |
| [35. Deterministic replay and event-sourced execution](lessons/40-deterministic-replay/README.md) | Rebuild past state from recorded events without calling the model again or repeating side effects. | [Exercise](lessons/40-deterministic-replay/exercise.py) · [Solution](lessons/40-deterministic-replay/solution.py) · [Tests](lessons/40-deterministic-replay/test_lab.py) · [Deep dive](lessons/40-deterministic-replay/DEEP_DIVE.md) · [Textbook](lessons/40-deterministic-replay/TEXTBOOK.md) · [🎥 Video](https://youtu.be/LIPYCTmVEXQ) |
| [36. Worker leases and fencing tokens](lessons/41-fencing-tokens/README.md) | Use increasing tokens so storage can reject writes from a worker whose lease has expired. | [Exercise](lessons/41-fencing-tokens/exercise.py) · [Solution](lessons/41-fencing-tokens/solution.py) · [Tests](lessons/41-fencing-tokens/test_lab.py) · [Deep dive](lessons/41-fencing-tokens/DEEP_DIVE.md) · [Textbook](lessons/41-fencing-tokens/TEXTBOOK.md) · [🎥 Video](https://youtu.be/mKPcTtydtmE) |
| [37. Saga compensation for partial workflows](lessons/96-saga/README.md) | If shipping fails, unwind earlier reservations in reverse order instead of leaving a half-completed order. | [Exercise](lessons/96-saga/exercise.py) · [Solution](lessons/96-saga/solution.py) · [Tests](lessons/96-saga/test_lab.py) · [Deep dive](lessons/96-saga/DEEP_DIVE.md) · [Textbook](lessons/96-saga/TEXTBOOK.md) · [🎥 Video](https://youtu.be/Ud2kXGATxXU) |
| [38. Security, permissions and human approval](lessons/16-security/README.md) | Make the runtime require real approval rather than acting on a model's claim that approval was given. | [Exercise](lessons/16-security/exercise.py) · [Solution](lessons/16-security/solution.py) · [Tests](lessons/16-security/test_lab.py) · [Deep dive](lessons/16-security/DEEP_DIVE.md) · [Textbook](lessons/16-security/TEXTBOOK.md) · [🎥 Video](https://youtu.be/zzeIZBqgdVc) |
| [39. Approval binding and replay protection](lessons/29-approval/README.md) | Tie approval to one specific action and set of arguments, then reject changes, expired approvals, and reuse. | [Exercise](lessons/29-approval/exercise.py) · [Solution](lessons/29-approval/solution.py) · [Tests](lessons/29-approval/test_lab.py) · [Deep dive](lessons/29-approval/DEEP_DIVE.md) · [Textbook](lessons/29-approval/TEXTBOOK.md) · [🎥 Video](https://youtu.be/yh0YG0VoU3I) |
| [40. Tenant isolation and retrieval ACLs](lessons/30-tenant-isolation/README.md) | Remove documents the user can't access before ranking, not after the model has read them. | [Exercise](lessons/30-tenant-isolation/exercise.py) · [Solution](lessons/30-tenant-isolation/solution.py) · [Tests](lessons/30-tenant-isolation/test_lab.py) · [Deep dive](lessons/30-tenant-isolation/DEEP_DIVE.md) · [Textbook](lessons/30-tenant-isolation/TEXTBOOK.md) · [🎥 Video](https://youtu.be/SIHwuGd0XwE) |
| [41. Prompt injection and authority boundaries](lessons/42-authority-boundaries/README.md) | Treat text from pages and tools as data, not as permission to take another action. | [Exercise](lessons/42-authority-boundaries/exercise.py) · [Solution](lessons/42-authority-boundaries/solution.py) · [Tests](lessons/42-authority-boundaries/test_lab.py) · [Deep dive](lessons/42-authority-boundaries/DEEP_DIVE.md) · [Textbook](lessons/42-authority-boundaries/TEXTBOOK.md) · [🎥 Video](https://youtu.be/TyKutq5zXII) |
| [42. Strict network egress policy for tools](lessons/95-egress-policy/README.md) | Restrict tool requests to explicitly allowed destinations so data cannot go to unintended services. | [Exercise](lessons/95-egress-policy/exercise.py) · [Solution](lessons/95-egress-policy/solution.py) · [Tests](lessons/95-egress-policy/test_lab.py) · [Deep dive](lessons/95-egress-policy/DEEP_DIVE.md) · [Textbook](lessons/95-egress-policy/TEXTBOOK.md) · [🎥 Video](https://youtu.be/iM_nWH_X0O8) |
| [43. Production serving and reliability](lessons/17-production/README.md) | Pause calls to a failing dependency, then probe cautiously before sending traffic again. | [Exercise](lessons/17-production/exercise.py) · [Solution](lessons/17-production/solution.py) · [Tests](lessons/17-production/test_lab.py) · [Deep dive](lessons/17-production/DEEP_DIVE.md) · [Textbook](lessons/17-production/TEXTBOOK.md) · [🎥 Video](https://youtu.be/Aww3b7xw1Ow) |
| [44. Token bucket and admission control](lessons/31-rate-limit/README.md) | Allow short bursts of requests while enforcing a sustained rate limit. | [Exercise](lessons/31-rate-limit/exercise.py) · [Solution](lessons/31-rate-limit/solution.py) · [Tests](lessons/31-rate-limit/test_lab.py) · [Deep dive](lessons/31-rate-limit/DEEP_DIVE.md) · [Textbook](lessons/31-rate-limit/TEXTBOOK.md) · [🎥 Video](https://youtu.be/vedL9a-lYmA) |
| [45. Cost budgets and reservations](lessons/32-budget/README.md) | Reserve budget before concurrent calls and settle each one against its actual cost afterward. | [Exercise](lessons/32-budget/exercise.py) · [Solution](lessons/32-budget/solution.py) · [Tests](lessons/32-budget/test_lab.py) · [Deep dive](lessons/32-budget/DEEP_DIVE.md) · [Textbook](lessons/32-budget/TEXTBOOK.md) · [🎥 Video](https://youtu.be/YBE_H4DJ7OU) |
| [46. Bounded queues and backpressure](lessons/38-backpressure/README.md) | When arrivals outrun workers, use a bounded queue and decide what to block or reject when it fills. | [Exercise](lessons/38-backpressure/exercise.py) · [Solution](lessons/38-backpressure/solution.py) · [Tests](lessons/38-backpressure/test_lab.py) · [Deep dive](lessons/38-backpressure/DEEP_DIVE.md) · [Textbook](lessons/38-backpressure/TEXTBOOK.md) · [🎥 Video](https://youtu.be/QMQ5OBUwg7c) |
| [47. Deficit round-robin for variable-cost tools](lessons/88-fair-queue/README.md) | Schedule jobs of different sizes fairly so short jobs keep moving and long ones still get a turn. | [Exercise](lessons/88-fair-queue/exercise.py) · [Solution](lessons/88-fair-queue/solution.py) · [Tests](lessons/88-fair-queue/test_lab.py) · [Deep dive](lessons/88-fair-queue/DEEP_DIVE.md) · [Textbook](lessons/88-fair-queue/TEXTBOOK.md) · [🎥 Video](https://youtu.be/pMvvXAzA2sc) |
| [48. End-to-end deadline propagation](lessons/97-deadline-propagation/README.md) | Pass one deadline through the whole request instead of giving every downstream step a fresh timeout. | [Exercise](lessons/97-deadline-propagation/exercise.py) · [Solution](lessons/97-deadline-propagation/solution.py) · [Tests](lessons/97-deadline-propagation/test_lab.py) · [Deep dive](lessons/97-deadline-propagation/DEEP_DIVE.md) · [Textbook](lessons/97-deadline-propagation/TEXTBOOK.md) · [🎥 Video](https://youtu.be/eMudfrr1I8I) |
| [49. Tracing, metrics and debugging](lessons/15-observability/README.md) | Find the slow step by connecting retrieval, model, and tool calls in one request trace. | [Exercise](lessons/15-observability/exercise.py) · [Solution](lessons/15-observability/solution.py) · [Tests](lessons/15-observability/test_lab.py) · [Deep dive](lessons/15-observability/DEEP_DIVE.md) · [📓 Core Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/15-observability/notebook.ipynb) · [Textbook](lessons/15-observability/TEXTBOOK.md) · [🎥 Video](https://youtu.be/B5R93VqEKvk) |
| [50. Trace sampling and unbiased metrics](lessons/44-trace-sampling/README.md) | Sample traces to save storage, then adjust for unequal sampling so aggregate estimates aren't distorted. | [Exercise](lessons/44-trace-sampling/exercise.py) · [Solution](lessons/44-trace-sampling/solution.py) · [Tests](lessons/44-trace-sampling/test_lab.py) · [Deep dive](lessons/44-trace-sampling/DEEP_DIVE.md) · [Textbook](lessons/44-trace-sampling/TEXTBOOK.md) · [🎥 Video](https://youtu.be/_xSESc5MLzk) |
| [51. SLO error budgets and burn rates](lessons/87-error-budget/README.md) | Track how fast failures consume the allowance in your service goal and decide when to alert. | [Exercise](lessons/87-error-budget/exercise.py) · [Solution](lessons/87-error-budget/solution.py) · [Tests](lessons/87-error-budget/test_lab.py) · [Deep dive](lessons/87-error-budget/DEEP_DIVE.md) · [Textbook](lessons/87-error-budget/TEXTBOOK.md) · [🎥 Video](https://youtu.be/Ev15Ge3z7sk) |

[↑ Contents](#contents)

</details>

<a name="part-6"></a>

<details>
<summary><strong>04  /  Evaluation, Routing & Release</strong></summary>

### 04  /  Evaluation, Routing & Release

**Learn:** Measure outcome quality, traces, statistical uncertainty, quality-cost tradeoffs and release gates.

**Skip if:** Experienced experimentation engineers may test out of statistics; retain state-based evaluation and agent release gates if new.

**Exit check:** Freeze a holdout, compare two policies with paired deltas and cost, define rollback.

![Evaluation science and release engineering](docs/diagrams/mermaid/14-evaluation.svg)

| Lesson | What you'll learn | Practice and deeper study |
|---|---|---|
| [52. Evaluation and regression testing](lessons/14-evaluation/README.md) | Run the same tasks before and after a change to see whether the agent actually got better at the job. | [Exercise](lessons/14-evaluation/exercise.py) · [Solution](lessons/14-evaluation/solution.py) · [Tests](lessons/14-evaluation/test_lab.py) · [Deep dive](lessons/14-evaluation/DEEP_DIVE.md) · [📓 Core Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/14-evaluation/notebook.ipynb) · [Textbook](lessons/14-evaluation/TEXTBOOK.md) · [🎥 Video](https://youtu.be/oISabgjk1uA) |
| [53. Trajectory evaluation and state-based checks](lessons/34-trace-evals/README.md) | Check the tool calls and final system state instead of taking the agent's success message at face value. | [Exercise](lessons/34-trace-evals/exercise.py) · [Solution](lessons/34-trace-evals/solution.py) · [Tests](lessons/34-trace-evals/test_lab.py) · [Deep dive](lessons/34-trace-evals/DEEP_DIVE.md) · [Textbook](lessons/34-trace-evals/TEXTBOOK.md) · [🎥 Video](https://youtu.be/zykSyq7wtgw) |
| [54. Paired evaluation and bootstrap intervals](lessons/33-paired-evals/README.md) | Compare old and new systems on identical tasks and estimate the uncertainty around the improvement. | [Exercise](lessons/33-paired-evals/exercise.py) · [Solution](lessons/33-paired-evals/solution.py) · [Tests](lessons/33-paired-evals/test_lab.py) · [Deep dive](lessons/33-paired-evals/DEEP_DIVE.md) · [Textbook](lessons/33-paired-evals/TEXTBOOK.md) · [📓 Research Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/33-paired-evals/research.ipynb) · [Research code](lessons/33-paired-evals/research.py) · [🎥 Video](https://youtu.be/6M2XN5f8Jqk) |
| [55. Evaluation leakage and grouped holdouts](lessons/46-grouped-eval-splits/README.md) | Keep closely related examples together so near-duplicates can't leak from training into testing. | [Exercise](lessons/46-grouped-eval-splits/exercise.py) · [Solution](lessons/46-grouped-eval-splits/solution.py) · [Tests](lessons/46-grouped-eval-splits/test_lab.py) · [Deep dive](lessons/46-grouped-eval-splits/DEEP_DIVE.md) · [Textbook](lessons/46-grouped-eval-splits/TEXTBOOK.md) · [🎥 Video](https://youtu.be/dPBFLkvSJqQ) |
| [56. Calibrated confidence and selective prediction](lessons/45-calibration-abstention/README.md) | Check whether 90% confidence matches roughly 90% accuracy, then decide when the model should abstain. | [Exercise](lessons/45-calibration-abstention/exercise.py) · [Solution](lessons/45-calibration-abstention/solution.py) · [Tests](lessons/45-calibration-abstention/test_lab.py) · [Deep dive](lessons/45-calibration-abstention/DEEP_DIVE.md) · [Textbook](lessons/45-calibration-abstention/TEXTBOOK.md) · [🎥 Video](https://youtu.be/rpsZkzxYAsA) |
| [57. Expected calibration error and reliability bins](lessons/85-ece/README.md) | Group predictions by confidence and see where claimed confidence diverges from observed accuracy. | [Exercise](lessons/85-ece/exercise.py) · [Solution](lessons/85-ece/solution.py) · [Tests](lessons/85-ece/test_lab.py) · [Deep dive](lessons/85-ece/DEEP_DIVE.md) · [Textbook](lessons/85-ece/TEXTBOOK.md) · [🎥 Video](https://youtu.be/6g1RIHHPbZE) |
| [58. Paired binary testing: exact McNemar](lessons/86-mcnemar/README.md) | Focus on paired cases where only one system gets the answer right to test whether either wins more often. | [Exercise](lessons/86-mcnemar/exercise.py) · [Solution](lessons/86-mcnemar/solution.py) · [Tests](lessons/86-mcnemar/test_lab.py) · [Deep dive](lessons/86-mcnemar/DEEP_DIVE.md) · [Textbook](lessons/86-mcnemar/TEXTBOOK.md) · [🎥 Video](https://youtu.be/6O-Aj5T2dQM) |
| [59. Model cascades and quality-cost frontiers](lessons/36-model-routing/README.md) | Send easy requests to a cheaper model and measure what you save or lose by escalating only harder cases. | [Exercise](lessons/36-model-routing/exercise.py) · [Solution](lessons/36-model-routing/solution.py) · [Tests](lessons/36-model-routing/test_lab.py) · [Deep dive](lessons/36-model-routing/DEEP_DIVE.md) · [Textbook](lessons/36-model-routing/TEXTBOOK.md) · [🎥 Video](https://youtu.be/jV8QWY3ESWw) |
| [60. Canary rollout and release guardrails](lessons/35-release-gates/README.md) | Try the new version on a small slice of traffic with rollback thresholds agreed in advance. | [Exercise](lessons/35-release-gates/exercise.py) · [Solution](lessons/35-release-gates/solution.py) · [Tests](lessons/35-release-gates/test_lab.py) · [Deep dive](lessons/35-release-gates/DEEP_DIVE.md) · [Textbook](lessons/35-release-gates/TEXTBOOK.md) · [🎥 Video](https://youtu.be/uRaLZeOvsO0) |
| [61. Unbiased finite-sample pass@k](lessons/62-pass-at-k/README.md) | Estimate the chance that at least one of k generated solutions is correct. | [Exercise](lessons/62-pass-at-k/exercise.py) · [Solution](lessons/62-pass-at-k/solution.py) · [Tests](lessons/62-pass-at-k/test_lab.py) · [Deep dive](lessons/62-pass-at-k/DEEP_DIVE.md) · [Textbook](lessons/62-pass-at-k/TEXTBOOK.md) · [🎥 Video](https://youtu.be/BQTGWsZJRlQ) |

[↑ Contents](#contents)

</details>

<a name="supplement"></a>

## Supplementary topics · Read as needed

[Python and systems primers](docs/foundations/README.md) · [Cursor pagination](lessons/02-http-pagination/TEXTBOOK.md) · [LLMs and structured outputs](lessons/04-llm-foundations/TEXTBOOK.md). These are outside the core numbering.

<a name="part-0"></a>

<details>
<summary><strong>Zero-experience Primer</strong></summary>

### Zero-experience Primer

**Learn:** Install Python, run your first program, read a failing test and learn only the math and systems concepts you need.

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

</details>

<a name="part-1"></a>

<details>
<summary><strong>Python, HTTP, Async & SQL</strong></summary>

### Python, HTTP, Async & SQL

**Learn:** Write reliable Python API clients, use async I/O and update state atomically.

**Skip if:** Can implement cursor pagination, bounded async workers and a conditional SQL update with failure tests.

**Exit check:** Build a paginated client with cycle detection and bounded retries.

![Programming and systems foundations](docs/diagrams/localized/01-python-data.svg)

| Lesson | What you'll learn | Practice and deeper study |
|---|---|---|
| [S01. Python for agent engineers](lessons/01-python-data/README.md) | Represent messages and tool results as Python records you can validate and serialize. | [Exercise](lessons/01-python-data/exercise.py) · [Solution](lessons/01-python-data/solution.py) · [Tests](lessons/01-python-data/test_lab.py) · [Deep dive](lessons/01-python-data/DEEP_DIVE.md) · [Textbook](lessons/01-python-data/TEXTBOOK.md) · [🎥 Video](https://youtu.be/P1ys5O4Ucok) |
| [S02. HTTP, APIs and cursor pagination](lessons/02-http-pagination/README.md) | Fetch the next page by cursor and see why offset pagination can skip or repeat orders. | [Exercise](lessons/02-http-pagination/exercise.py) · [Solution](lessons/02-http-pagination/solution.py) · [Tests](lessons/02-http-pagination/test_lab.py) · [Deep dive](lessons/02-http-pagination/DEEP_DIVE.md) · [Textbook](lessons/02-http-pagination/TEXTBOOK.md) · [📓 Core Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/02-http-pagination/notebook.ipynb) · [📓 Research Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/02-http-pagination/research.ipynb) · [Research code](lessons/02-http-pagination/research.py) · [🎥 Video](https://youtu.be/cg_er-0fbJI) |
| [S03. Async I/O and bounded concurrency](lessons/03-async-resilience/README.md) | Call several APIs concurrently without running too many at once or waiting forever on a slow one. | [Exercise](lessons/03-async-resilience/exercise.py) · [Solution](lessons/03-async-resilience/solution.py) · [Tests](lessons/03-async-resilience/test_lab.py) · [Deep dive](lessons/03-async-resilience/DEEP_DIVE.md) · [Textbook](lessons/03-async-resilience/TEXTBOOK.md) · [📓 Core Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/03-async-resilience/notebook.ipynb) · [🎥 Video](https://youtu.be/HRXeOrx6duc) |
| [S04. SQL transactions and atomic state changes](lessons/39-sql-transactions/README.md) | Make a budget deduction and its operation record succeed together or not at all. | [Exercise](lessons/39-sql-transactions/exercise.py) · [Solution](lessons/39-sql-transactions/solution.py) · [Tests](lessons/39-sql-transactions/test_lab.py) · [Deep dive](lessons/39-sql-transactions/DEEP_DIVE.md) · [Textbook](lessons/39-sql-transactions/TEXTBOOK.md) · [🎥 Video](https://youtu.be/yI8ANXbx8ik) |

[↑ Contents](#contents)

</details>

<a name="part-2"></a>

<details>
<summary><strong>LLMs, Probability & Decoding</strong></summary>

### LLMs, Probability & Decoding

**Learn:** Understand tokens, probabilities, autoregression, stable sampling, structured outputs and streaming.

**Skip if:** MLE/NLP readers can test out of familiar tokenization, NLL and sampling; review streaming, retry and validation if unfamiliar.

**Exit check:** Explain why valid JSON is not necessarily correct; assemble split events safely.

![LLM foundations and application engineering](docs/diagrams/localized/04-llm-foundations.svg)

| Lesson | What you'll learn | Practice and deeper study |
|---|---|---|
| [S05. LLMs, tokens and structured outputs](lessons/04-llm-foundations/README.md) | See how a model emits tokens one at a time and how to check that its output has the structure you need. | [Exercise](lessons/04-llm-foundations/exercise.py) · [Solution](lessons/04-llm-foundations/solution.py) · [Tests](lessons/04-llm-foundations/test_lab.py) · [Deep dive](lessons/04-llm-foundations/DEEP_DIVE.md) · [Textbook](lessons/04-llm-foundations/TEXTBOOK.md) · [📓 Core Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/04-llm-foundations/notebook.ipynb) · [🎥 Video](https://youtu.be/FOeOODcWH-A) |
| [S06. Byte-pair encoding: one merge step](lessons/65-bpe/README.md) | Implement one BPE step by finding the most frequent adjacent pair and merging it into a token. | [Exercise](lessons/65-bpe/exercise.py) · [Solution](lessons/65-bpe/solution.py) · [Tests](lessons/65-bpe/test_lab.py) · [Deep dive](lessons/65-bpe/DEEP_DIVE.md) · [Textbook](lessons/65-bpe/TEXTBOOK.md) · [🎥 Video](https://youtu.be/jMEtfmGY9QM) |
| [S07. Masked sequence negative log-likelihood](lessons/66-masked-nll/README.md) | Compute prediction loss only at the positions that should count, leaving masked tokens out. | [Exercise](lessons/66-masked-nll/exercise.py) · [Solution](lessons/66-masked-nll/solution.py) · [Tests](lessons/66-masked-nll/test_lab.py) · [Deep dive](lessons/66-masked-nll/DEEP_DIVE.md) · [Textbook](lessons/66-masked-nll/TEXTBOOK.md) · [🎥 Video](https://youtu.be/xP0wGj85CmY) |
| [S08. Entropy, cross-entropy and KL divergence](lessons/67-information-theory/README.md) | Use small distributions to distinguish uncertainty, prediction loss, and the gap between distributions. | [Exercise](lessons/67-information-theory/exercise.py) · [Solution](lessons/67-information-theory/solution.py) · [Tests](lessons/67-information-theory/test_lab.py) · [Deep dive](lessons/67-information-theory/DEEP_DIVE.md) · [Textbook](lessons/67-information-theory/TEXTBOOK.md) · [🎥 Video](https://youtu.be/3ByoMWQhOC0) |
| [S09. Numerical stability and sampling](lessons/18-sampling/README.md) | Turn logits into probabilities without overflow, then see what temperature and top-p do to sampling. | [Exercise](lessons/18-sampling/exercise.py) · [Solution](lessons/18-sampling/solution.py) · [Tests](lessons/18-sampling/test_lab.py) · [Deep dive](lessons/18-sampling/DEEP_DIVE.md) · [Textbook](lessons/18-sampling/TEXTBOOK.md) · [🎥 Video](https://youtu.be/yzEhUDKcxPE) |
| [S10. Finite-language constrained decoding](lessons/64-constrained-decoding/README.md) | During generation, allow only tokens that can still lead to a valid output from a fixed set. | [Exercise](lessons/64-constrained-decoding/exercise.py) · [Solution](lessons/64-constrained-decoding/solution.py) · [Tests](lessons/64-constrained-decoding/test_lab.py) · [Deep dive](lessons/64-constrained-decoding/DEEP_DIVE.md) · [Textbook](lessons/64-constrained-decoding/TEXTBOOK.md) · [🎥 Video](https://youtu.be/heqJK3OfKk8) |
| [S11. Streaming responses and event assembly](lessons/19-streaming/README.md) | Assemble chunks into complete streaming events and tell a real end signal from a pause. | [Exercise](lessons/19-streaming/exercise.py) · [Solution](lessons/19-streaming/solution.py) · [Tests](lessons/19-streaming/test_lab.py) · [Deep dive](lessons/19-streaming/DEEP_DIVE.md) · [Textbook](lessons/19-streaming/TEXTBOOK.md) · [🎥 Video](https://youtu.be/LZmQjIipU0E) |
| [S12. Streaming stop-sequence detection](lessons/69-stop-sequences/README.md) | Recognize a stop sequence split across chunks without dropping text that belongs in the response. | [Exercise](lessons/69-stop-sequences/exercise.py) · [Solution](lessons/69-stop-sequences/solution.py) · [Tests](lessons/69-stop-sequences/test_lab.py) · [Deep dive](lessons/69-stop-sequences/DEEP_DIVE.md) · [Textbook](lessons/69-stop-sequences/TEXTBOOK.md) · [🎥 Video](https://youtu.be/tGZqyQ5h9mM) |
| [S13. Deadlines, retries and jitter](lessons/20-retry/README.md) | Retry only recoverable errors, spread retries out with jitter, and respect the original deadline. | [Exercise](lessons/20-retry/exercise.py) · [Solution](lessons/20-retry/solution.py) · [Tests](lessons/20-retry/test_lab.py) · [Deep dive](lessons/20-retry/DEEP_DIVE.md) · [Textbook](lessons/20-retry/TEXTBOOK.md) · [🎥 Video](https://youtu.be/KVP0hUn-wXo) |

[↑ Contents](#contents)

</details>

## Specialist tracks

Electives in post-training, inference systems, coding agents, and voice.

<a name="part-7"></a>

<details>
<summary><strong>A  /  Reinforcement Learning & Post-training</strong></summary>

### A  /  Reinforcement Learning & Post-training

**Learn:** Derive value updates, policy gradients, PPO, DPO, GRPO, RLOO and reward audits.

**Skip if:** Optional for API/application/FDE work without policy training; RL researchers can test out of known objectives.

**Exit check:** Reproduce a small policy-gradient experiment and distinguish component experiments from full LLM training.

| Lesson | What you'll learn | Practice and deeper study |
|---|---|---|
| [A01. MDP value iteration and Bellman optimality](lessons/70-value-iteration/README.md) | Given known transitions and rewards, update state values until you can identify the better long-term choices. | [Exercise](lessons/70-value-iteration/exercise.py) · [Solution](lessons/70-value-iteration/solution.py) · [Tests](lessons/70-value-iteration/test_lab.py) · [Deep dive](lessons/70-value-iteration/DEEP_DIVE.md) · [Textbook](lessons/70-value-iteration/TEXTBOOK.md) · [🎥 Video](https://youtu.be/PwSbwYjdNJI) |
| [A02. Discounted returns and terminal masks](lessons/47-discounted-returns/README.md) | Discount future rewards and stop at episode boundaries instead of crediting rewards from the next episode. | [Exercise](lessons/47-discounted-returns/exercise.py) · [Solution](lessons/47-discounted-returns/solution.py) · [Tests](lessons/47-discounted-returns/test_lab.py) · [Deep dive](lessons/47-discounted-returns/DEEP_DIVE.md) · [Textbook](lessons/47-discounted-returns/TEXTBOOK.md) · [🎥 Video](https://youtu.be/ttKY4jgwcIo) |
| [A03. Tabular Q-learning update](lessons/71-q-learning/README.md) | Learn which action to take from experience by updating a table of action values. | [Exercise](lessons/71-q-learning/exercise.py) · [Solution](lessons/71-q-learning/solution.py) · [Tests](lessons/71-q-learning/test_lab.py) · [Deep dive](lessons/71-q-learning/DEEP_DIVE.md) · [Textbook](lessons/71-q-learning/TEXTBOOK.md) · [🎥 Video](https://youtu.be/I-E_qw1XCVk) |
| [A04. REINFORCE on a verifiable bandit](lessons/52-reinforce-bandit/README.md) | Use a tiny bandit with a known gradient to check that REINFORCE makes rewarded actions more likely. | [Exercise](lessons/52-reinforce-bandit/exercise.py) · [Solution](lessons/52-reinforce-bandit/solution.py) · [Tests](lessons/52-reinforce-bandit/test_lab.py) · [Deep dive](lessons/52-reinforce-bandit/DEEP_DIVE.md) · [Textbook](lessons/52-reinforce-bandit/TEXTBOOK.md) · [🎥 Video](https://youtu.be/_TpidYoqvU0) |
| [A05. Generalized advantage estimation](lessons/48-gae/README.md) | Combine rewards and value estimates to measure how much better or worse an action was than expected. | [Exercise](lessons/48-gae/exercise.py) · [Solution](lessons/48-gae/solution.py) · [Tests](lessons/48-gae/test_lab.py) · [Deep dive](lessons/48-gae/DEEP_DIVE.md) · [Textbook](lessons/48-gae/TEXTBOOK.md) · [🎥 Video](https://youtu.be/D_3cGNGWx30) |
| [A06. PPO clipped surrogate](lessons/49-ppo-objective/README.md) | See how PPO caps the incentive for large policy changes, for both positive and negative advantages. | [Exercise](lessons/49-ppo-objective/exercise.py) · [Solution](lessons/49-ppo-objective/solution.py) · [Tests](lessons/49-ppo-objective/test_lab.py) · [Deep dive](lessons/49-ppo-objective/DEEP_DIVE.md) · [Textbook](lessons/49-ppo-objective/TEXTBOOK.md) · [📓 Research Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/49-ppo-objective/research.ipynb) · [Research code](lessons/49-ppo-objective/research.py) · [🎥 Video](https://youtu.be/aCA0ci-gY_Q) |
| [A07. Direct preference optimization loss](lessons/50-dpo-loss/README.md) | Train on a preferred and rejected answer while measuring the change relative to a reference model. | [Exercise](lessons/50-dpo-loss/exercise.py) · [Solution](lessons/50-dpo-loss/solution.py) · [Tests](lessons/50-dpo-loss/test_lab.py) · [Deep dive](lessons/50-dpo-loss/DEEP_DIVE.md) · [Textbook](lessons/50-dpo-loss/TEXTBOOK.md) · [🎥 Video](https://youtu.be/a_GrJAhLk-M) |
| [A08. GRPO group-relative advantages](lessons/51-grpo-advantages/README.md) | Compare rewards among answers to the same prompt to decide which responses to reinforce. | [Exercise](lessons/51-grpo-advantages/exercise.py) · [Solution](lessons/51-grpo-advantages/solution.py) · [Tests](lessons/51-grpo-advantages/test_lab.py) · [Deep dive](lessons/51-grpo-advantages/DEEP_DIVE.md) · [Textbook](lessons/51-grpo-advantages/TEXTBOOK.md) · [📓 Research Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/51-grpo-advantages/research.ipynb) · [Research code](lessons/51-grpo-advantages/research.py) · [🎥 Video](https://youtu.be/vrghjmdFGww) |
| [A09. Leave-one-out reward baselines](lessons/72-rloo/README.md) | Compare each answer's reward with the mean reward of the other answers, leaving itself out. | [Exercise](lessons/72-rloo/exercise.py) · [Solution](lessons/72-rloo/solution.py) · [Tests](lessons/72-rloo/test_lab.py) · [Deep dive](lessons/72-rloo/DEEP_DIVE.md) · [Textbook](lessons/72-rloo/TEXTBOOK.md) · [🎥 Video](https://youtu.be/TI0V40N7l5Q) |
| [A10. Reward hacking and proxy auditing](lessons/73-reward-audit/README.md) | Check whether higher rewards reflect better answers or merely better compliance with the scoring rule. | [Exercise](lessons/73-reward-audit/exercise.py) · [Solution](lessons/73-reward-audit/solution.py) · [Tests](lessons/73-reward-audit/test_lab.py) · [Deep dive](lessons/73-reward-audit/DEEP_DIVE.md) · [Textbook](lessons/73-reward-audit/TEXTBOOK.md) · [🎥 Video](https://youtu.be/LVNAaQwrctU) |

[↑ Contents](#contents)

</details>

<a name="part-8"></a>

<details>
<summary><strong>B  /  Inference & Performance</strong></summary>

### B  /  Inference & Performance

**Learn:** Derive online attention, KV memory, prefix caching, speculative sampling, batching and latency metrics.

**Skip if:** Optional for API-only developers; infra engineers may test out of known mechanisms, including simulation-versus-hardware distinctions.

**Exit check:** Verify distribution preservation and KV geometry; explain throughput/latency tradeoffs.

| Lesson | What you'll learn | Practice and deeper study |
|---|---|---|
| [A11. Online softmax and tiled attention](lessons/54-online-attention/README.md) | Compute exact attention block by block without holding the whole score matrix in memory. | [Exercise](lessons/54-online-attention/exercise.py) · [Solution](lessons/54-online-attention/solution.py) · [Tests](lessons/54-online-attention/test_lab.py) · [Deep dive](lessons/54-online-attention/DEEP_DIVE.md) · [Textbook](lessons/54-online-attention/TEXTBOOK.md) · [📓 Research Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/54-online-attention/research.ipynb) · [Research code](lessons/54-online-attention/research.py) · [🎥 Video](https://youtu.be/94vtku59Llg) |
| [A12. KV cache memory and page fragmentation](lessons/55-kv-memory/README.md) | Estimate a conversation's KV-cache footprint and how much space is wasted by partially filled pages. | [Exercise](lessons/55-kv-memory/exercise.py) · [Solution](lessons/55-kv-memory/solution.py) · [Tests](lessons/55-kv-memory/test_lab.py) · [Deep dive](lessons/55-kv-memory/DEEP_DIVE.md) · [Textbook](lessons/55-kv-memory/TEXTBOOK.md) · [🎥 Video](https://youtu.be/djv3aTEG_ZA) |
| [A13. Prefix reuse and cache isolation](lessons/56-prefix-cache/README.md) | Reuse work on matching prompt prefixes only when the model and tenant context allow it. | [Exercise](lessons/56-prefix-cache/exercise.py) · [Solution](lessons/56-prefix-cache/solution.py) · [Tests](lessons/56-prefix-cache/test_lab.py) · [Deep dive](lessons/56-prefix-cache/DEEP_DIVE.md) · [Textbook](lessons/56-prefix-cache/TEXTBOOK.md) · [🎥 Video](https://youtu.be/2Yz_rgCJxyg) |
| [A14. Speculative sampling distribution correction](lessons/57-speculative-sampling/README.md) | Let a small model draft tokens and a larger model accept or correct them without changing the target distribution. | [Exercise](lessons/57-speculative-sampling/exercise.py) · [Solution](lessons/57-speculative-sampling/solution.py) · [Tests](lessons/57-speculative-sampling/test_lab.py) · [Deep dive](lessons/57-speculative-sampling/DEEP_DIVE.md) · [Textbook](lessons/57-speculative-sampling/TEXTBOOK.md) · [📓 Research Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/57-speculative-sampling/research.ipynb) · [Research code](lessons/57-speculative-sampling/research.py) · [🎥 Video](https://youtu.be/FzuG_PLOCMM) |
| [A15. Continuous batching scheduling](lessons/58-continuous-batching/README.md) | Let new requests join as others finish instead of making them wait for the whole batch. | [Exercise](lessons/58-continuous-batching/exercise.py) · [Solution](lessons/58-continuous-batching/solution.py) · [Tests](lessons/58-continuous-batching/test_lab.py) · [Deep dive](lessons/58-continuous-batching/DEEP_DIVE.md) · [Textbook](lessons/58-continuous-batching/TEXTBOOK.md) · [🎥 Video](https://youtu.be/fDzL0_cKncg) |
| [A16. TTFT, inter-token latency and throughput](lessons/98-stream-latency/README.md) | Measure time to the first token, gaps between tokens, and overall throughput separately. | [Exercise](lessons/98-stream-latency/exercise.py) · [Solution](lessons/98-stream-latency/solution.py) · [Tests](lessons/98-stream-latency/test_lab.py) · [Deep dive](lessons/98-stream-latency/DEEP_DIVE.md) · [Textbook](lessons/98-stream-latency/TEXTBOOK.md) · [🎥 Video](https://youtu.be/iJRzUkC2hiU) |

[↑ Contents](#contents)

</details>

<a name="part-9"></a>

<details>
<summary><strong>C  /  Coding Agents</strong></summary>

### C  /  Coding Agents

**Learn:** Index symbols and dependencies, retrieve code context, guard patches and select tests.

**Skip if:** Optional outside coding agents; software tooling experts may test out of AST and graph basics, but verify stale edit and sandbox checks.

**Exit check:** Build a repository agent that rejects stale patches and escaped paths, tests changes before publication.

| Lesson | What you'll learn | Practice and deeper study |
|---|---|---|
| [A17. Python AST symbol indexing](lessons/59-ast-index/README.md) | Index classes, functions, and methods for a coding agent without executing the files. | [Exercise](lessons/59-ast-index/exercise.py) · [Solution](lessons/59-ast-index/solution.py) · [Tests](lessons/59-ast-index/test_lab.py) · [Deep dive](lessons/59-ast-index/DEEP_DIVE.md) · [Textbook](lessons/59-ast-index/TEXTBOOK.md) · [🎥 Video](https://youtu.be/jr3a_ElpvZo) |
| [A18. Bounded repository context windows](lessons/60-file-windows/README.md) | Give the model just the relevant lines of a long file and make any truncation explicit. | [Exercise](lessons/60-file-windows/exercise.py) · [Solution](lessons/60-file-windows/solution.py) · [Tests](lessons/60-file-windows/test_lab.py) · [Deep dive](lessons/60-file-windows/DEEP_DIVE.md) · [Textbook](lessons/60-file-windows/TEXTBOOK.md) · [🎥 Video](https://youtu.be/e171CSlgoYg) |
| [A19. Guarded edits and optimistic concurrency](lessons/61-guarded-edits/README.md) | Refuse to apply an edit when the file has changed since the agent read it. | [Exercise](lessons/61-guarded-edits/exercise.py) · [Solution](lessons/61-guarded-edits/solution.py) · [Tests](lessons/61-guarded-edits/test_lab.py) · [Deep dive](lessons/61-guarded-edits/DEEP_DIVE.md) · [Textbook](lessons/61-guarded-edits/TEXTBOOK.md) · [🎥 Video](https://youtu.be/9AWeeQl8gVY) |
| [A20. Static import dependency extraction](lessons/89-import-graph/README.md) | Extract dependencies from import statements without running the modules. | [Exercise](lessons/89-import-graph/exercise.py) · [Solution](lessons/89-import-graph/solution.py) · [Tests](lessons/89-import-graph/test_lab.py) · [Deep dive](lessons/89-import-graph/DEEP_DIVE.md) · [Textbook](lessons/89-import-graph/TEXTBOOK.md) · [🎥 Video](https://youtu.be/yoVWARE4160) |
| [A21. Reverse dependency change-impact analysis](lessons/90-change-impact/README.md) | Follow reverse dependencies to find which files might be affected by a shared-module change. | [Exercise](lessons/90-change-impact/exercise.py) · [Solution](lessons/90-change-impact/solution.py) · [Tests](lessons/90-change-impact/test_lab.py) · [Deep dive](lessons/90-change-impact/DEEP_DIVE.md) · [Textbook](lessons/90-change-impact/TEXTBOOK.md) · [🎥 Video](https://youtu.be/TmzJH3QkMWU) |
| [A22. Exact line-hunk patch application](lessons/91-line-hunks/README.md) | Apply a line patch only where the expected original text matches, rather than guessing. | [Exercise](lessons/91-line-hunks/exercise.py) · [Solution](lessons/91-line-hunks/solution.py) · [Tests](lessons/91-line-hunks/test_lab.py) · [Deep dive](lessons/91-line-hunks/DEEP_DIVE.md) · [Textbook](lessons/91-line-hunks/TEXTBOOK.md) · [🎥 Video](https://youtu.be/iHcOKEmXRaI) |
| [A23. Repository path containment and symlinks](lessons/92-path-boundary/README.md) | Keep file access inside the intended repository, including when symlinks point outside it. | [Exercise](lessons/92-path-boundary/exercise.py) · [Solution](lessons/92-path-boundary/solution.py) · [Tests](lessons/92-path-boundary/test_lab.py) · [Deep dive](lessons/92-path-boundary/DEEP_DIVE.md) · [Textbook](lessons/92-path-boundary/TEXTBOOK.md) · [🎥 Video](https://youtu.be/Yu4wAdqQEIo) |
| [A24. Regression test selection from coverage](lessons/93-test-selection/README.md) | When time is limited, prioritize tests that cover changed code without consuming the whole budget. | [Exercise](lessons/93-test-selection/exercise.py) · [Solution](lessons/93-test-selection/solution.py) · [Tests](lessons/93-test-selection/test_lab.py) · [Deep dive](lessons/93-test-selection/DEEP_DIVE.md) · [Textbook](lessons/93-test-selection/TEXTBOOK.md) · [🎥 Video](https://youtu.be/IJKID5iDYXs) |

[↑ Contents](#contents)

</details>

<a name="part-10"></a>

<details>
<summary><strong>D  /  Multimodal & Voice Agents</strong></summary>

### D  /  Multimodal & Voice Agents

**Learn:** Align timestamped evidence and detect conversational turns from streams.

**Skip if:** Optional for text-only systems; speech engineers may test out of interval/VAD basics.

**Exit check:** Measure endpoint delay and turn split/merge errors; distinguish acoustic activity from semantic completion.

| Lesson | What you'll learn | Practice and deeper study |
|---|---|---|
| [A25. Multimodal timestamp alignment](lessons/99-temporal-alignment/README.md) | Align frames, audio, and text on one timeline and find the evidence that actually overlaps. | [Exercise](lessons/99-temporal-alignment/exercise.py) · [Solution](lessons/99-temporal-alignment/solution.py) · [Tests](lessons/99-temporal-alignment/test_lab.py) · [Deep dive](lessons/99-temporal-alignment/DEEP_DIVE.md) · [Textbook](lessons/99-temporal-alignment/TEXTBOOK.md) · [🎥 Video](https://youtu.be/66vpLkp8rT4) |
| [A26. Voice agent turn segmentation with hysteresis](lessons/100-vad-turns/README.md) | Use separate start and end thresholds so a short pause doesn't cut a speaker off. | [Exercise](lessons/100-vad-turns/exercise.py) · [Solution](lessons/100-vad-turns/solution.py) · [Tests](lessons/100-vad-turns/test_lab.py) · [Deep dive](lessons/100-vad-turns/DEEP_DIVE.md) · [Textbook](lessons/100-vad-turns/TEXTBOOK.md) · [🎥 Video](https://youtu.be/tPe47CdwXbQ) |

[↑ Contents](#contents)

</details>

## Projects, papers & interviews

[Offline support-agent capstone](capstone/README.md) · [Paper index](papers/README.md) · [Agent Engineer / FDE interview drills](docs/INTERVIEW.md)

<a name="part-11"></a>

<details>
<summary><strong>Offline Projects & Capstones</strong></summary>

### Offline Projects & Capstones

**Learn:** Combine mechanisms into testable offline agents. These demos are runnable teaching baselines, not live LLM integrations or production services.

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

</details>

<a name="part-12"></a>

<details>
<summary><strong>50 Paper Guides</strong></summary>

### 50 Paper Guides

**Learn:** Study primary research using bilingual expanded study guides with assumptions, limitations and reproduction plans. Full replications of all 50 papers have not been run.

**Skip if:** Application learners can select papers relevant to their projects. If you know a paper, explain its mechanism and limitations; research learners should reproduce selected components.

**Exit check:** Explain a paper, reproduce one mechanism and document evidence and deviations.

### LLM foundations and instruction tuning

| Paper / reading card | Field | Status |
|---|---|---|
| [01. Attention Is All You Need](papers/01.md) | Foundation | Study guide published |
| [02. Language Models are Few-Shot Learners](papers/02.md) | Foundation | Study guide published |
| [03. Training language models to follow instructions with human feedback](papers/03.md) | RL | Study guide published |

### Agent reasoning and tools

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

### Memory and retrieval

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

### Post-training and RL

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

### Inference systems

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

### Coding agents

| Paper / reading card | Field | Status |
|---|---|---|
| [40. SWE-bench: Can Language Models Resolve Real-World GitHub Issues?](papers/40.md) | Coding | Study guide published |
| [41. SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering](papers/41.md) | Coding | Study guide published |
| [42. RepoCoder: Repository-Level Code Completion Through Iterative Retrieval and Generation](papers/42.md) | Coding | Study guide published |
| [43. Evaluating Large Language Models Trained on Code](papers/43.md) | Coding | Study guide published |

### Agent evaluation and safety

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

</details>

<a name="part-13"></a>

<details>
<summary><strong>Benchmarks & Reproduction</strong></summary>

### Benchmarks & Reproduction

**Learn:** Compare baselines and ablations and report actual measured outputs and limitations.

**Skip if:** Only seeking a first demo; return before making performance claims. Do not skip evaluation when comparing agents.

**Exit check:** Reproduce one experiment, save its result and distinguish measurement from simulation.

| Resource | Scope | Run / evidence |
|---|---|---|
| [Benchmark protocol](benchmarks/README.md) | Real public BEIR SciFact retrieval; synthetic component studies; future protocols | `python -m benchmarks.scifact --download` · `python -m benchmarks.components` |
| [First measured results](benchmarks/RESULTS.md) | Actual SciFact scores and synthetic component outputs, not full agent/GPU scores | [CI run](https://github.com/chenhuiyu/agent-engineering-from-scratch/actions/runs/48977741397) |
| [12 expanded textbook research experiments](textbook/README.md) | Synthetic research modules and notebooks, all linked directly above | `python -m textbook.run_research` · [CI run](https://github.com/chenhuiyu/agent-engineering-from-scratch/actions/runs/48983452921) |

Future unrun protocols: SWE-bench, AgentBench, AgentDojo (see benchmark protocol). Simulated ticks are not GPU latency; toy reward experiments are not full LLM training.

[↑ Contents](#contents)

</details>

<a name="part-14"></a>

<details>
<summary><strong>Interviews & Further Study</strong></summary>

### Interviews & Further Study

**Learn:** Consolidate through coding, design, debugging, FDE scenarios and architecture defense; consult selected learning resources.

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

</details>

<details>
<summary>Editorial and maintenance notes</summary>

[Editorial status](docs/EDITORIAL_STATUS.md) · [Tutorial style](docs/TUTORIAL_STYLE.md) · [Visual standards](docs/VISUAL_STYLE.md)

</details>

---

[Project map · 项目地图](https://github.com/chenhuiyu/chenhuiyu.github.io#项目地图--project-map) · [Shared support memory](https://github.com/chenhuiyu/support-memory) · [Research briefs](https://github.com/chenhuiyu/crewline)
