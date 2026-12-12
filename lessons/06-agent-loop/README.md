# The agent loop: observe, act, stop

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/06-agent-loop/notebook.ipynb)

[中文讲义](README.zh-CN.md) · [Previous lesson](../05-tool-calling/) · [Course home](../../README.md) · [Next lesson](../07-workflows-planning/)

**Level:** Core · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/03-llm.md)

![Agent loop](../../docs/diagrams/agent-loop.svg)
*Figure: the agent loop — every iteration consumes budget and ends at an explicit stop.*


## From ordinary programs to agents: why a loop?

A function that takes an order ID, queries a database and returns a status is a conventional program. Its path is specified by the programmer. Now a user asks whether the order has shipped and, if not, whether it can be canceled. The next operation depends on an observation. More if statements may work, but as tasks, tools and context grow, a fixed path becomes difficult to enumerate. An agent lets a model participate in selecting the next step while code owns state, authority and termination.

A **loop** repeats a block of logic. **State** is the known task, observations and remaining budget. A **policy** proposes an action from state. The **environment** is the world affected by actions, such as a synthetic database. An **observation** is the returned result, which can be successful, failed or uncertain. Understand these five concepts before learning ReAct, planners or harness frameworks.

### 1. Trace one complete order lookup

![A colored trace of two decisions and one tool invocation](../../docs/diagrams/textbook/06-loop-trace.svg)

**Figure 6.1.** Mechanism illustration with shared semantic colors; see the corresponding textbook for the full interpretation.

Set a maximum of three model decisions. The first decision sees empty history and requests lookup(A100). The runtime validates and calls the tool, obtaining shipped, then appends the observation. The second decision sees shipped and returns final. One decision remains unused. Model decisions and tool invocations are different counts: here there are two decisions and one tool call. If the budget is exhausted before a valid final, the runtime must not pretend that execution succeeded.

| Step | History before decision | Proposal | Result | Decisions left |
|---|---|---|---|---:|
| 0 | [] | None | None | 3 |
| 1 | [] | lookup(A100) | shipped | 2 |
| 2 | [lookup, shipped] | final | No further tool call | 1 |

During learning, a small Python function can stand in for the model. This exposes the entire control loop without a GPU, paid API or account. Later, replace the decision function with a model adapter; the runtime's budgets and permissions must remain.

### 2. Implement and read the loop

This preserves the original lab interface: run(model, tool, max_steps) returns an answer and events. The tool is assumed to be protected by a trusted gateway; this small loop does not implement independent authorization or retry policy.

```python
import copy

def run(model, tool, max_steps=5):
    events = []
    for _ in range(max_steps):
        action = model(copy.deepcopy(events))
        if not isinstance(action, dict):
            raise RuntimeError("invalid action")
        if set(action) == {"final"} and isinstance(action["final"], str):
            return action["final"], events
        if (set(action) != {"tool", "args"}
            or not isinstance(action["tool"], str)
            or not isinstance(action["args"], dict)):
            raise RuntimeError("invalid action")
        result = tool(action["tool"], action["args"])
        events.append({"action": action, "result": result})
    raise RuntimeError("step budget exhausted")
```

events is a list of actions and results. range(max_steps) bounds the number of decisions even if the policy never finishes. deepcopy copies nested history so a model adapter cannot mutate the existing history via its input reference; it does not provide a security sandbox, and output objects and observation sizes still need protection. After checking action is a dictionary, final is processed first. return immediately exits, so a terminal decision cannot execute another tool. Other proposals must have exactly tool and args with appropriate types. The tool receives name and arguments; its result is appended so the next decision can observe it.

Try the loop with these tiny components:

```python
def model(history):
    if not history:
        return {"tool": "lookup", "args": {"order": "A100"}}
    return {"final": "Order " + history[-1]["result"]}

def tool(name, args):
    if name != "lookup" or args != {"order": "A100"}:
        raise ValueError("invalid request")
    return "shipped"

answer, events = run(model, tool, 3)
assert answer == "Order shipped"
assert len(events) == 1
```

This is not neural model training or a live LLM reasoning experiment. It isolates runtime behavior. A real model can return malformed structures, repeat a lookup or claim success prematurely, so tests cannot cover only the happy path.

### 3. From code to a state machine

Represent state as s=(goal, history, remaining_budget, status). A state machine describes categories of state and allowed transitions. RUNNING accepts a tool proposal, executes through a gate and returns to RUNNING. A valid final enters SUCCESS; exhausted budget enters BUDGET_EXHAUSTED; malformed proposals enter INVALID_ACTION. Production may also need CANCELED, WAITING_APPROVAL and UNKNOWN_EFFECT.

| Event | Transition | Invariant |
|---|---|---|
| Tool proposal | RUNNING → RUNNING | Consume budget; authorize before execution |
| Valid final | RUNNING → SUCCESS | No subsequent tool action |
| Malformed proposal | RUNNING → INVALID_ACTION | Do not execute it |
| Budget exhausted | RUNNING → BUDGET_EXHAUSTED | Do not claim task success |
| Timeout after write | RUNNING → UNKNOWN_EFFECT | Reconcile rather than blindly repeat |

A policy π(a|s) describes action probabilities conditioned on state. The runtime applies a transition s'=T(s,a,o) using an action and observed result o. A policy may be stochastic; invariants belong in testable software. Producing final text does not establish actual task success. If a user requested a change in a synthetic database, saying it was changed is insufficient; verify its final state and the authorization trace independently.

### 4. Budget, complexity and compounding error

For at most H model decisions with at most one tool invocation per decision, there can be at most H tool invocations. If the last decision is final, at most H−1 occurred. The original lab deep-copies growing history each iteration. With average event size b, total copy work is roughly b(0+1+...+H−1)=O(bH²), and retained history is O(bH). Resending the full history can also make aggregate model input grow quadratically in steps. Real cost includes output, caching, tools and model behavior. Context engineering later selects evidence; harness engineering makes state durable.

Under the simplifying assumption of independent per-step success p, H successful steps have probability p^H. With p=.95 and H=20 this is about .358. This is not a prediction for a real agent: errors may be correlated, recoverable or nonessential. It motivates feedback, verification, replanning and budgets instead of unbounded calls.

### 5. Repeated actions are not necessarily stuck

![Contrast legitimate polling with unchanged observations](../../docs/diagrams/textbook/06-failure.svg)

**Figure 6.2.** Mechanism illustration with shared semantic colors; see the corresponding textbook for the full interpretation.

Consider poll on an asynchronous job: pending, pending, ready. A detector based on repeated action names stops too early. A detector on consecutive identical (action, observation) pairs with threshold three tolerates two pending results, but stops a permanently pending job after three. A legitimate slow job could also return three pending results before ready. This detector is a heuristic, not a mathematical proof of infinite looping.

[research.py](research.py) compares a hard step budget, an action-only detector and a progress detector on deterministic fake observations. It reports success, stuck or exhausted budget and tool-call counts. A real poller also needs a suitable polling interval, service retry hints, shared deadline, normalization and cancellation. The base lab propagates tool exceptions; production must classify transient, permanent and uncertain-effect failures instead of continuing indiscriminately.

### 6. Workflow, agent and harness

A workflow specifies major paths in code; an agent dynamically selects a next action; a harness provides surrounding state, recovery, environment, budgets and evaluation. These can be composed. Start with the simplest verifiable workflow and add dynamic choice only when task feedback requires it. Multiple agents for a simple lookup may merely increase cost and failure surfaces.

## Exercises with worked answers

### Q1 · Beginner: count decisions

A five-decision budget permits three tool decisions followed by final on decision four. Count model calls, tool calls and remaining decisions.

<details><summary>Answer</summary>

Four model calls, three tool calls, one remaining decision. final is a decision but return performs no tool call. With a three-decision budget, the base loop would perform the first three tool actions and then raise step budget exhausted.

</details>

### Q2 · Calculation: reliability

Under independent per-step correctness .9, what is the probability that four steps are all correct? Why not apply it directly to production?

<details><summary>Answer</summary>

.9⁴=.6561, or 65.61%. Actual steps share models and context, errors can be correlated or recovered, and not every step is necessary. The independent product is a teaching model, not a measured system success rate.

</details>

### Q3 · Coding: implement and test failure exits

Add malformed action, exhausted budget and no-tool-after-final tests.

<details><summary>Complete reference</summary>

Section 2 implements the same interface as [solution.py](solution.py). With run defined, execute:

```python
def never_call(*args):
    raise AssertionError("tool must not run")

assert run(lambda h: {"final": "done"}, never_call, 1) == ("done", [])
for policy in (lambda h: None, lambda h: {"tool": "lookup"}):
    try:
        run(policy, never_call, 2)
    except RuntimeError as exc:
        assert "invalid action" in str(exc)
    else:
        raise AssertionError("expected invalid action")
try:
    run(lambda h: {"tool": "poll", "args": {}}, lambda n,a: "pending", 2)
except RuntimeError as exc:
    assert "step budget exhausted" in str(exc)
else:
    raise AssertionError("expected budget error")
```

never_call is a test double: invocation proves control flow violated the contract. The last test must stop even though every fake tool invocation returns normally.

</details>

### Q4 · Intermediate: polling and budgets

Avoid falsely rejecting legitimate polling while limiting elapsed time, tokens, cost and tool invocations.

<details><summary>Reference answer</summary>

The run function in [research.py](research.py) detects repeated action/observation pairs; pending,pending,ready should not stop on the second call, while an indefinitely pending job stops at the third unchanged pair. This is the runnable minimal answer. A production ledger tracks remaining decisions, tool calls, token ceilings, cost reservations and a monotonic deadline; check and reserve before each call, settle afterward. Waiting consumes deadline too. A timeout after a write enters an unknown-effect state and queries a stable operation receipt. Propagate cancellation. Tune a progress threshold on frozen slow-success, permanently-pending and recovery fixtures; measure false stops as well as call count.

</details>

### Q5 · Expert: evaluation and design

How would you establish that the new loop improves on the old one?

<details><summary>Reference experiment and limits</summary>

Freeze tasks covering immediate success, multi-step work, malformed proposals, slow polling, permanently pending jobs and tool exceptions. Record expected environment state, allowed tools and budgets for each. Compare hard-budget-only and progress-aware loops with identical models, tools and budgets. Report state success, false-stop rate, mean tool calls, deadlines and unauthorized effects. For stochastic models use paired tasks and record versions and seeds. Prefer a simple workflow when sufficient, enable bounded dynamic decisions when necessary, and pause for reconciliation after uncertain effects. Fake environments establish mechanism behavior, not live-model quality. Production requires concurrency, recovery and online SLO evaluation.

</details>

## Original lab and diagrams (additional reference)

### 1. Learn the foundations

A workflow follows code-defined paths; an agent uses model outputs to choose actions within a runtime. Model calls, tool calls and observations form a feedback loop. The environment returns ground truth. Termination must be explicit: final response, step budget, deadline, approval or failure. A deterministic state machine is often easier to debug than an unrestricted loop. Avoid conflating text about actions with actual executed actions.

Figure: the agent loop — every iteration consumes budget and ends at an explicit stop.

![The agent loop: observe, act, stop — diagram](../../docs/diagrams/localized/06-agent-loop.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Observe"] --> B["Decide"]
    B --> C["Final answer?"]
    C -->|"yes"| D["Stop"]
    C -->|"no"| E["Budget left?"]
    E -->|"no"| F["Stop, budget spent"]
    E -->|"yes"| G["Act"]
    G --> H["New observation"]
    H --> B
```
</details>

### 2. Walk through a concrete example

The fake model sees a list of events and returns either a final answer or a tool action. The runtime calls an injected dispatcher, records the result, and asks the model again. Each model decision consumes budget; tool exceptions in this minimal implementation propagate to the caller. The lab uses a compact protocol rather than a provider-specific chat schema.

Figure: every exit is explicit: a final answer returns, a malformed action or exhausted budget raises RuntimeError, and a repeated action trips the stuck-loop detector.

![Agent loop failure exits — diagram](../../docs/diagrams/localized/06-agent-loop-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["run model, tool, max_steps 5"] --> B["Model returns final?"]
    B -->|"yes"| C["Return answer, events"]
    B -->|"no"| D["Malformed action?"]
    D -->|"yes"| E["RuntimeError"]
    D -->|"no"| F["Steps left?"]
    F -->|"no"| E
    F -->|"yes"| G["Call tool, record event"]
    G --> H["Same action repeated?"]
    H -->|"yes"| I["Stuck loop: repeated-action detector"]
    H -->|"no"| B
    J["Tool exception"] --> K["Propagates to caller"]
```
</details>

### 3. Read and run the example

The reference implementation is in [solution.py](solution.py). Read it line by line and predict the output for the examples in [test_lab.py](test_lab.py) before running them.

```bash
# From the repository root
python -m unittest discover -s lessons/06-agent-loop -p 'test_lab.py' -v
```

### 4. Hands-on lab

Implement run(model, tool, max_steps=5). Model receives event list, returns {final: string} or {tool: name, args: dict}. Return (answer, events); malformed action or budget exhaustion raises RuntimeError.

1. Open [exercise.py](exercise.py). Implement the contract without copying the reference solution.
2. Run the same acceptance tests against your work:

```bash
python scripts/check.py 06-agent-loop --exercise
```

3. Add at least two negative or boundary cases to the tests. Compare your approach with the reference only after attempting the lab.

### 5. Stretch assignment

Add a repeated-action detector and distinguish legitimate polling from a stuck loop. Add token and time budgets.

### 6. Check your understanding

- Explain the core mechanism without using a framework name. Draw the input, state, output and failure path.
- Which assumption does this toy implementation make that would break at production scale?
- How would you measure correctness, latency and failure recovery? Give one concrete test case for each.

## 7. Further study (primary references where possible)

- [Building effective agents](https://www.anthropic.com/research/building-effective-agents)
- [ReAct paper](https://arxiv.org/abs/2210.03629)
- [A practical guide](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/)

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Advanced engineering analysis

For a horizon H with independent per-step success p, success of all steps is p^H. At p=.95 and H=20 this is about .36. Real errors are correlated; the calculation motivates shorter horizons, verification and recovery rather than a literal reliability prediction.

## Run it

Two ways to run this lesson: locally with `python scripts/check.py 06-agent-loop` from the repository root, or click the **Open in Colab** badge at the top to run the interactive notebook in your browser — no setup needed. The notebook draws the agent-loop step timeline and the token-budget consumption per step.

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

The model proposes an action, the runtime validates it, tools produce observations, and a bounded loop selects the next decision. State is task/history/budget/status; a final proposal terminates tool execution but does not prove environmental success. Keep actual state and authorization external to generated reasoning.

### Predict before revealing the answer

**Question:** Three polls produce pending,pending,ready. Why is detecting repeated action names wrong, and what limitation remains if pairs are used?

<details><summary>Worked answer</summary>

Action-only stops early despite a changing future observation. Pair-based threshold three tolerates two pending observations but falsely stops three-pending-then-ready. It is a progress heuristic, not a proof. A hard step/deadline budget is still necessary.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
import copy

def run(model, tool, max_steps=5):
    events = []
    for _ in range(max_steps):
        action = model(copy.deepcopy(events))
        if not isinstance(action, dict): raise RuntimeError("invalid action")
        if set(action) == {"final"} and isinstance(action["final"], str):
            return action["final"], events
        if set(action) != {"tool", "args"} or not isinstance(action["tool"], str) or not isinstance(action["args"], dict):
            raise RuntimeError("invalid action")
        result = tool(action["tool"], action["args"])
        events.append({"action": action, "result": result})
    raise RuntimeError("step budget exhausted")
```

</details>

```bash
python scripts/check.py 06-agent-loop
python scripts/check.py 06-agent-loop --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Use a frozen set of fast success, slow success, permanent pending and tool failure fixtures. Compare budget-only, action-only and progress-aware loops with the same budget. Report true state success, false stops and calls; classify unknown side effects and reconcile rather than blindly retry.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
