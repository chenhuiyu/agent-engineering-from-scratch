# Expert studies and architecture design

[English](EXPERT.md) · [中文](EXPERT.zh-CN.md)


![Durable execution: checkpoints that survive crashes.](diagrams/mermaid/27-checkpoint.svg)

![Fencing tokens: rejecting stale workers in distributed execution.](diagrams/mermaid/41-fencing-tokens-1.svg)

![Security: trust boundaries, least privilege and approval binding.](diagrams/mermaid/16-security.svg)


These are research and design assignments, not implemented production systems. Submit an RFC, implementation/experiment, baseline, tests, results, limitations and reproduction commands.

## 1. Long-running harness

Design a coding/research agent that can run across context windows. Separate durable task ledger, ephemeral model context, environment sandbox, evaluator and artifact store. Model proposes a plan; a deterministic controller owns transitions. Checkpoints contain task IDs, input hashes, artifact refs, policy version and retry state. Recovery rebuilds context from evidence, never treats a model summary as authority.

**Experiment:** Compare one-shot, checkpointed and evaluator-reviser baselines at equal budgets; inject crash after tool completion and before checkpoint. Report completion, duplicate effects, recovery latency and token cost.

https://www.anthropic.com/research/harness-design-long-running-apps

## 2. Memory system architecture

Specify write policy (explicit fact versus inference), read relevance, conflict resolution, event provenance, TTL, user isolation, deletion propagation and rebuild. Model memory as events plus a materialized view; use optimistic versions and authorization filters. Evaluate longitudinal tasks, contradiction, recency and privacy separately.

**Experiment:** Construct 50 synthetic users with evolving preferences; compare no memory, last-N history, retrieval and versioned memory. Measure recall, stale fact rate, cross-user leakage and storage cost.

https://github.com/chenhuiyu/awesome-llm-memory

## 3. Distributed execution

Design API gateway, queue, lease-based workers, durable state store and dead-letter queue. A lease is a time-limited claim; use fencing tokens to reject stale workers. Acknowledgment can be lost, so operations must tolerate replay. Describe consistency boundaries and partition behavior.

**Experiment:** Simulate worker loss, lease expiration, duplicate delivery and partial failure; compare at-least-once with deduplicated effects, and document unavailable downstream idempotency.

https://sre.google/sre-book/table-of-contents/

## 4. Enterprise security

Map trust boundaries: authenticated users, model, retrieved content, third-party tools, credentials and storage. Use least privilege, tenant-scoped retrieval, network egress restrictions, approval binding and audit. Treat retrieved instructions as data. Define retention, deletion, incident response and risk ownership.

**Experiment:** Build a synthetic adversarial suite: cross-tenant retrieval, forged approval, stale nonce, malformed tool call and instructions embedded in a document. No real secrets or live attacks.

https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html

## 5. Agent evaluation science

Define task distribution, ground truth end state, trace constraints, rubrics and human agreement. Separate unit, integration, end-to-end, stochastic and online tests. Sample task families and use paired comparisons; protect holdout and record model, harness, tool and dataset versions.

**Experiment:** Compare pass@k (at least one success in k) and pass^k (all k succeed); report task count, trial count, bootstrap intervals, judge disagreements and failure taxonomy.

https://developers.openai.com/api/docs/guides/agent-evals

## 6. Agent learning and post-training

Study behavior cloning from trajectories, preference optimization and reinforcement learning with verifiable rewards. Distinguish model weights, prompt, tools and environment. Rewards may be sparse, noisy or exploitable; evaluate outside the training environment. For tool tasks, correct final state matters more than superficial trajectory mimicry.

**Experiment:** Design a tiny synthetic decision environment with explicit states, actions, rewards and terminal conditions; compare scripted policy and learned/tabular policy across unseen tasks. Training real LLMs is optional.

https://spinningup.openai.com/

## 7. Multimodal and voice agents

Separate modality adapters (ASR, visual input, OCR, TTS), timestamped events, model decisions and tool policy. Voice requires interruption handling, turn detection, latency budgeting and correction; images and documents may contain untrusted instructions. Do not use confidence alone to authorize actions.

**Experiment:** Use synthetic event streams to simulate barge-in, partial transcription and image evidence; compare first-response latency, task correctness, interruption recovery and confirmation behavior.

https://developers.openai.com/cookbook/topic/agents

## 8. Enterprise FDE and system design

Start with discovery: user journeys, baseline process, data ownership, integration contracts, constraints, risk and success criteria. Translate ambiguous goals into a bounded proof of concept, then staged rollout. Document build vs buy, change management, operational ownership and fallback to humans.

**Experiment:** Write a customer-facing proposal for a fictional support operation. Define resolution rate with denominator, escalation rate, p95, cost per resolved task and critical safety gates. Present a 30-minute architecture review and respond to objections.

https://www.anthropic.com/research/building-effective-agents

## Architecture review rubric (100 points)

Problem and metrics 15; architecture/contracts 20; correctness/security 20; reliability/capacity 15; evaluation methodology 20; reproducibility/communication 10. Cross-tenant leakage or unauthorized effects block a pass regardless of score.
