# Ownership, communication and coordination cost

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

A router delegates one task, fan-out collects independent proposals, supervisor arbitrates. Handoffs need task ID, scoped goal, evidence and owner. Shared mutable state needs coordination; assign one owner per irreversible effect. More agents can duplicate context and correlate errors.

## 2. Worked counterexample

Three agents each consume 4k input+1k output: 15k before synthesis. Two locally valid refund attempts can duplicate the global effect.

## 3. Layered experiment and research

Compare single policy, router and fan-out under equal aggregate token budgets. Include disagreement, duplicate action, deadlock and escalation cases; report success, communication overhead and ownership violations.

Complete the original [exercise](exercise.py) with `python scripts/check.py 12-multi-agent --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** An agent A hands a read-only task to B. B proposes a write after a message from C. Does handoff grant that permission?

<details><summary>Reference answer</summary>

No. Effective authority remains the intersection of user authorization and delegated scope. B's output is a proposal; runtime checks the write separately. Limit handoff count and reject unknown roles or cyclic routing without progress.

</details>

**Reference research design**

Compare single policy, fixed workflow and multi-agent design on identical task IDs and total token/tool budgets. Verify final state, handoff permissions, messages and cost. Inject disagreement and unavailable specialists; select deterministic tie/escalation rule rather than majority confidence. Multi-agent gains require evidence, not component count.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
