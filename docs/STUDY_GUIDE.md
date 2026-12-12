# 24-week mastery path
[English](STUDY_GUIDE.md) · [中文](STUDY_GUIDE.zh-CN.md)
Plan 8–12 hours per week, approximately 192–288 hours. Beginners may need additional programming practice. Read, implement independently, test, then review; follow the curriculum order rather than numeric IDs.

**No programming background:** Complete [zero-experience onboarding](../textbook/START.md) first. On pass one, use core and intuition sections; on pass two, select deep dives. The original 24 weeks cover the core path; allow 200–400 additional hours for all deep dives plus independent project time. No fixed graduation time is promised.

| Weeks | Level | Study and project | Mastery |
|---|---|---|---|
| 1–3 | L0 | Python, HTTP, SQLite, async; implement paginated client | Explain complexity and failure semantics; pass core labs |
| 4–6 | L1 | LLM, sampling, schemas, streaming, retries; build typed adapter | Separate validation from authorization; handle partial frames |
| 7–10 | L2 | Tools, loop, DAG, MCP, handoffs; support capstone | Trace every step; demonstrate bounded termination |
| 11–14 | L3 | Context, retrieval, memory, grounding; knowledge agent | Report recall, MRR, nDCG and stale-memory errors |
| 15–19 | L4 | Transactions, checkpoints, ACL, approvals, rate limits, budget, tracing | Fault injection, tenant isolation and recovery; document SLO |
| 20–24 | L5 | Paired evals, release, routing; research project and architecture review | Held-out results, reproducible benchmark, RFC and rollback |
## Weekly rhythm
2 hours theory and papers; 3 implementation; 2 debugging and tests; 2 project/review. Record assumptions, errors, complexity and alternatives. Every four weeks do a 60-minute no-IDE coding drill and architecture defense.
## Tracks
Beginner: all lessons plus official Python exercises. MLE: test out of probability/embedding basics and emphasize backend/runtime. FDE: APIs, troubleshooting, enterprise security, discovery and design communication. Research: add post-training, evaluation science and reproducible ablation.


![The full path: L0 systems to L5 architecture.](diagrams/mermaid/readme-overview.svg)

![The agent loop — the core runtime every level builds on.](diagrams/mermaid/06-agent-loop.svg)

![Evaluation: how you know whether an agent actually works.](diagrams/mermaid/14-evaluation.svg)


## Optional four-week advanced engineering sprint (v0.3)

Complete the 24-week core first, then use these focused reviews (8–12 hours/week). Revisit SQL early if you are new to transactions.

| Week | Labs | Deliverable |
|---|---|---|
| 25 | 39, 40 | Atomic debit and replay report; crash injection |
| 26 | 41, 42 | Stale worker and authority-boundary test matrix |
| 27 | 43, 44 | Memory deletion lineage and sampling simulation |
| 28 | 45, 46 | Risk-coverage curve and frozen grouped holdout |

Use the relevant prerequisite links in each lesson; report reproducible results, limitations and a short architecture decision record.
