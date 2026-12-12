# Capstone: a customer support agent

Build a local support agent from components rather than a framework. The supplied baseline uses a deterministic simulator instead of an LLM, a read-only synthetic order store and explicit tenant authorization. This isolates runtime mechanics and gives you repeatable tests. It is not a production service or a model benchmark.

```mermaid
sequenceDiagram
    participant U as User
    participant R as Runtime
    participant M as Decision function
    participant T as Order tool
    U->>R: Where is A100?
    R->>M: Question and history
    M->>R: lookup_order(A100)
    R->>T: Actor + validated arguments
    T->>R: Authorized status or generic error
    R->>M: Tool result
    M->>R: Final answer
    R->>U: Answer and trace
```

Run `python capstone/demo.py` and `python -m unittest discover -s capstone -v` from the root.

## Project 1: customer support (core baseline)

Read `agent.py`, then implement a second read-only tool for synthetic shipping policies. Add evaluation cases for valid requests, missing IDs, nonexistent orders, cross-tenant access, unknown tools, malformed arguments and looping model decisions. Record pass rate and tool-call count. The baseline has six automated capstone tests.

## Project 2: knowledge assistant (extension assignment)

Create 20 fictional policy documents, split them into chunks, assign source IDs, retrieve top-k with lesson 9, and pack context with lesson 8. Require a citation or an abstention. Build ten labeled queries, evaluate retrieval recall@k separately from answer correctness, and include out-of-scope questions. No external datasets are necessary.

## Project 3: durable research workflow (extension assignment)

Plan three dependent tasks with lesson 7, fetch synthetic pages using lesson 2, execute independent tasks with lesson 3 and checkpoint task state. Simulate a crash before and after a checkpoint. Resume without repeating completed local work. Add timeouts and a circuit breaker. Avoid scraping real sites or executing arbitrary model-generated commands.

## Project 4: production-style agent (extension assignment)

Expose a localhost-only API, validate request schemas, derive actor identity from a trusted layer, add rate limits and trace IDs. Build a test-only write tool that uses exact approval binding and idempotency; inject ambiguous failures and ensure no duplicate mutation. Add a held-out regression suite, p95 latency and costs (only when real usage is measured). Document SLOs, rollback and a threat model.

## Optional real-model integration

See `../examples/live_model.py`. It demonstrates only a text-model call, not an autonomous tool executor. To connect a model to the capstone, implement a typed decision adapter and retain the authorization checks and step budget. Run a separate real-model eval. Do not deploy the simulator or a naive adapter as a real service.

## Expanded capstones (v0.2)

- Project 2 now includes an offline evidence-retrieval baseline in `knowledge_demo.py`. It returns exact source excerpts and abstains on no lexical overlap; it is not a generative QA benchmark. Extend with dense retrieval and RRF, labeled queries and citation evals.
- Project 5: Long-term memory architecture. Create 50 synthetic users with changing facts; compare no memory, history, retrieval and versioned memory; test provenance, expiration, conflicts, deletion and leakage.
- Project 6: Agent evaluation and model cascade. Create at least 100 held-out tasks, stratify, compare small/large/cascade, report paired intervals, quality/cost/p95 and hard safety gates.
- Project 7: Multimodal or voice agent. Simulate partial transcriptions, interruptions, visual evidence, tool execution and confirmation. Measure latency, correction, task completion and safety; live ASR/TTS optional.
- Project 8: Enterprise FDE architecture defense. For a fictional enterprise, document discovery, baseline, PoC, integration, ADRs, capacity, governance, risk register, evaluation and rollback. Use the [expert review rubric](../docs/EXPERT.md).

Projects 3–8 are implementation/design assignments, not completed applications. [中文毕业项目](README.zh-CN.md).
