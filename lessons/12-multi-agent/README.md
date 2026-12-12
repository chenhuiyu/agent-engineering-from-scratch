# Multi-agent routing and handoffs

[中文讲义](README.zh-CN.md) · [Previous lesson](../11-mcp/) · [Course home](../../README.md) · [Next lesson](../13-harness/)

**Level:** Advanced · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/05-production.md)

## 1. Learn the foundations

A multi-agent system separates tasks across specialized roles. A router assigns work, a handoff transfers responsibility, and an orchestrator coordinates workers. More agents mean more model calls, larger attack surfaces and harder debugging. Keep shared state explicit, bound handoff count and establish a single owner for side effects. Independent parallel work can be useful; multiple personas alone are not a benefit.

Figure: a router sends each task to one specialist, handoffs carry explicit state, and one agent owns each side effect.

![Multi-agent routing and handoffs — diagram](../../docs/diagrams/mermaid/12-multi-agent.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["User request"] --> B["Router"]
    B --> C["Billing agent"]
    B --> D["Shipping agent"]
    B --> E["Support agent"]
    C --> F["Handoff with state"]
    D --> F
    E --> F
    F --> G["Single owner acts"]
```
</details>

## 2. Walk through a concrete example

Route a support intent to a named specialist. The specialist can finish or hand off to another specialist. A visited set detects simple cycles; a hop budget bounds work. The lab models handoffs as names rather than nested model calls.

Figure: the router sends a billing intent to the billing agent, which hands off with state to shipping; a visited set detects cycles and max_hops=4 bounds the work.

![Handoff sequence: router to specialists — diagram](../../docs/diagrams/mermaid/12-multi-agent-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant R as Router
    participant B as Billing agent
    participant S as Shipping agent
    R->>B: route billing intent
    B-->>R: next shipping
    R->>S: handoff with state
    S-->>R: answer
    Note over R,S: visited set detects cycles, max_hops 4 bounds work
```
</details>

## 3. Read and run the example

The reference implementation is in [solution.py](solution.py). Read it line by line and predict the output for the examples in [test_lab.py](test_lab.py) before running them.

```bash
# From the repository root
python -m unittest discover -s lessons/12-multi-agent -p 'test_lab.py' -v
```

## 4. Hands-on lab

Implement handoff(start, handlers, max_hops=4). Each handler returns {answer: string} or {next: name}. Return answer; reject unknown names, cycles and exhausted budget with RuntimeError.

1. Open [exercise.py](exercise.py). Implement the contract without copying the reference solution.
2. Run the same acceptance tests against your work:

```bash
python scripts/check.py 12-multi-agent --exercise
```

3. Add at least two negative or boundary cases to the tests. Compare your approach with the reference only after attempting the lab.

## 5. Stretch assignment

Compare a single-agent baseline with routed specialists using task success, number of model calls and latency.

Figure: an unknown name, a repeated name or an exhausted hop budget all raise RuntimeError; compare single-agent and routed setups on success, model calls and latency.

![Handoff failure modes — diagram](../../docs/diagrams/mermaid/12-multi-agent-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["handoff start, handlers, max_hops 4"] --> B["Handler returns answer or next"]
    B -->|"next unknown"| C["RuntimeError"]
    B -->|"next visited before"| D["Cycle: RuntimeError"]
    B -->|"hops exhausted"| E["Budget spent: RuntimeError"]
    B -->|"answer"| F["Return answer"]
    G["Single agent vs routed"] --> H["Compare success, model calls, latency"]
```
</details>

## 6. Check your understanding

- Explain the core mechanism without using a framework name. Draw the input, state, output and failure path.
- Which assumption does this toy implementation make that would break at production scale?
- How would you measure correctness, latency and failure recovery? Give one concrete test case for each.

## 7. Further study (primary references where possible)

- [OpenAI agent orchestration](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/)
- [Agents SDK](https://openai.github.io/openai-agents-python/agents/)

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Advanced engineering analysis

Compare against a single-agent baseline at equal token and tool budgets. Parallel subagents can reduce wall time for independent subtasks, but duplicated prompts and merging may increase cost; correlated errors invalidate independence assumptions.

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Multiple agents are separate decision components with explicit communication and authority boundaries, not inherently smarter than one agent. Handoffs transfer a typed task and relevant state, not unlimited privileges. Coordination introduces message cost, disagreement and cycles. A deterministic controller can enforce stop conditions and aggregate results.

### Predict before revealing the answer

**Question:** An agent A hands a read-only task to B. B proposes a write after a message from C. Does handoff grant that permission?

<details><summary>Worked answer</summary>

No. Effective authority remains the intersection of user authorization and delegated scope. B's output is a proposal; runtime checks the write separately. Limit handoff count and reject unknown roles or cyclic routing without progress.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def handoff(start, handlers, max_hops=4):
    seen, name = set(), start
    for _ in range(max_hops):
        if not isinstance(name,str) or name in seen or name not in handlers: raise RuntimeError("invalid handoff")
        seen.add(name)
        action = handlers[name]()
        if isinstance(action,dict) and set(action)=={"answer"} and isinstance(action["answer"],str): return action["answer"]
        if not isinstance(action,dict) or set(action)!={"next"}: raise RuntimeError("invalid response")
        name = action["next"]
    raise RuntimeError("hop budget")
```

</details>

```bash
python scripts/check.py 12-multi-agent
python scripts/check.py 12-multi-agent --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Compare single policy, fixed workflow and multi-agent design on identical task IDs and total token/tool budgets. Verify final state, handoff permissions, messages and cost. Inject disagreement and unavailable specialists; select deterministic tie/escalation rule rather than majority confidence. Multi-agent gains require evidence, not component count.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
