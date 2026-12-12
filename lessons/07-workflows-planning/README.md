# Workflows, routing and planning

[中文讲义](README.zh-CN.md) · [Previous lesson](../06-agent-loop/) · [Course home](../../README.md) · [Next lesson](../08-context-engineering/)

**Level:** Core · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/03-llm.md)

## 1. Learn the foundations

Common workflow patterns are chaining, routing, parallel fan-out, evaluator-reviser and orchestrator-worker. A planner can propose a directed acyclic graph (DAG) of tasks. Execution order must respect dependencies; cycles are invalid. Planning is not proof of feasibility. Validate dependencies and tool access before running a plan. Prefer simple workflows when task structure is predictable.

Figure: a plan is a DAG — tasks run only after their dependencies finish, and cycles are rejected before execution.

![Workflows, routing and planning — diagram](../../docs/diagrams/localized/07-workflows-planning.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Validate plan"] --> B["Cycle?"]
    B -->|"yes"| C["Reject plan"]
    B -->|"no"| D["Fetch order"]
    D --> F["Check policy"]
    E["Fetch profile"] --> F
    F --> G["Decide refund"]
    G --> H["Notify customer"]
```
</details>

## 2. Walk through a concrete example

For a support request, fetch_order precedes policy_check, which precedes answer. Independent tasks can run concurrently, but this lab starts with deterministic topological order. Kahn-style scheduling repeatedly picks a node whose dependencies are complete. A stalled graph has a cycle once unknown dependencies have been excluded.

Figure: repeatedly pick the alphabetically first ready node, emit it, and remove its edges; a missing dependency or an empty ready set with tasks left means ValueError.

![Kahn-style topological order — diagram](../../docs/diagrams/localized/07-workflows-planning-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Plan graph: task to dependencies"] --> B["Validate: all deps exist?"]
    B -->|"missing"| C["ValueError"]
    B -->|"ok"| D["Ready set: deps complete"]
    D --> E["Pick alphabetically first"]
    E --> F["Emit task, remove its edges"]
    F --> G["Any tasks left?"]
    G -->|"yes"| D
    G -->|"no"| H["Deterministic order done"]
    D -->|"ready set empty, tasks remain"| I["Cycle: ValueError"]
```
</details>

## 3. Read and run the example

The reference implementation is in [solution.py](solution.py). Read it line by line and predict the output for the examples in [test_lab.py](test_lab.py) before running them.

```bash
# From the repository root
python -m unittest discover -s lessons/07-workflows-planning -p 'test_lab.py' -v
```

## 4. Hands-on lab

Implement order_tasks(graph) where graph maps task names to dependency lists. Return deterministic alphabetical order among ready nodes; reject missing dependencies or cycles with ValueError.

1. Open [exercise.py](exercise.py). Implement the contract without copying the reference solution.
2. Run the same acceptance tests against your work:

```bash
python scripts/check.py 07-workflows-planning --exercise
```

3. Add at least two negative or boundary cases to the tests. Compare your approach with the reference only after attempting the lab.

## 5. Stretch assignment

Add parallel execution of independent tasks and persist completed node IDs for crash recovery.

Figure: chaining, routing, parallel fan-out, evaluator-reviser and orchestrator-worker; prefer simple workflows when the task structure is predictable.

![Five workflow patterns — diagram](../../docs/diagrams/localized/07-workflows-planning-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Chaining"] --> B["A then B then C"]
    C["Routing"] --> D["One branch by condition"]
    E["Parallel fan-out"] --> F["Independent tasks together"]
    G["Evaluator-reviser"] --> H["Draft, critique, revise"]
    I["Orchestrator-worker"] --> J["Planner splits, workers run"]
    K["Rule"] --> L["Prefer simple workflows when structure is predictable"]
```
</details>

## 6. Check your understanding

- Explain the core mechanism without using a framework name. Draw the input, state, output and failure path.
- Which assumption does this toy implementation make that would break at production scale?
- How would you measure correctness, latency and failure recovery? Give one concrete test case for each.

## 7. Further study (primary references where possible)

- [Agent workflow patterns](https://www.anthropic.com/research/building-effective-agents)
- [Python graphlib](https://docs.python.org/3/library/graphlib.html)

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Advanced engineering analysis

Repeatedly scanning nodes is simple but O(V²+VE) in a loose worst-case bound. Kahn scheduling with adjacency lists and a heap costs O(E+V log V). Parallel execution must still honor data dependencies and shared resource limits.

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

A workflow specifies control flow in code; a planner proposes a task decomposition whose dependencies must be checked. A DAG represents prerequisites and permits concurrent independent nodes; cycles cannot be topologically ordered. Plans are not permissions or proof of completion. A failed prerequisite may block descendants.

### Predict before revealing the answer

**Question:** A and B independently take 2 and 3 seconds; C takes 4 and depends on both. What is the critical path with unlimited workers?

<details><summary>Worked answer</summary>

max(2,3)+4=7 seconds; serial work totals 9. If A fails, C is blocked even if B succeeds. A missing dependency or a cycle is a plan error, not a reason to execute remaining nodes blindly.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def order_tasks(graph):
    pending = {name: set(deps) for name, deps in graph.items()}
    if any(not deps <= pending.keys() for deps in pending.values()):
        raise ValueError("unknown dependency")
    done, order = set(), []
    while pending:
        ready = sorted(name for name,deps in pending.items() if deps <= done)
        if not ready: raise ValueError("cycle")
        name = ready[0]
        del pending[name]; done.add(name); order.append(name)
    return order
```

</details>

```bash
python scripts/check.py 07-workflows-planning
python scripts/check.py 07-workflows-planning --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Validate node IDs, dependencies, cycles and allowed tools before starting. Use Kahn topological scheduling and bounded workers; propagate failure to blocked descendants, allow independent branches to finish when policy permits. Compare serial and parallel makespan and dependency violations on identical DAGs.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
