# The agent loop: observe, act, stop

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/06-agent-loop/notebook.ipynb)

[中文讲义](README.zh-CN.md) · [Previous lesson](../05-tool-calling/) · [Course home](../../README.md) · [Next lesson](../07-workflows-planning/)

**Level:** Core · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/03-llm.md)

![Agent loop](../../docs/diagrams/agent-loop.svg)
*Figure: the agent loop — every iteration consumes budget and ends at an explicit stop.*

## 1. Learn the foundations

A workflow follows code-defined paths; an agent uses model outputs to choose actions within a runtime. Model calls, tool calls and observations form a feedback loop. The environment returns ground truth. Termination must be explicit: final response, step budget, deadline, approval or failure. A deterministic state machine is often easier to debug than an unrestricted loop. Avoid conflating text about actions with actual executed actions.

Figure: the agent loop — every iteration consumes budget and ends at an explicit stop.

![The agent loop: observe, act, stop — diagram](../../docs/diagrams/mermaid/06-agent-loop.svg)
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

## 2. Walk through a concrete example

The fake model sees a list of events and returns either a final answer or a tool action. The runtime calls an injected dispatcher, records the result, and asks the model again. Each model decision consumes budget; tool exceptions in this minimal implementation propagate to the caller. The lab uses a compact protocol rather than a provider-specific chat schema.

Figure: every exit is explicit: a final answer returns, a malformed action or exhausted budget raises RuntimeError, and a repeated action trips the stuck-loop detector.

![Agent loop failure exits — diagram](../../docs/diagrams/mermaid/06-agent-loop-2.svg)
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

## 3. Read and run the example

The reference implementation is in [solution.py](solution.py). Read it line by line and predict the output for the examples in [test_lab.py](test_lab.py) before running them.

```bash
# From the repository root
python -m unittest discover -s lessons/06-agent-loop -p 'test_lab.py' -v
```

## 4. Hands-on lab

Implement run(model, tool, max_steps=5). Model receives event list, returns {final: string} or {tool: name, args: dict}. Return (answer, events); malformed action or budget exhaustion raises RuntimeError.

1. Open [exercise.py](exercise.py). Implement the contract without copying the reference solution.
2. Run the same acceptance tests against your work:

```bash
python scripts/check.py 06-agent-loop --exercise
```

3. Add at least two negative or boundary cases to the tests. Compare your approach with the reference only after attempting the lab.

## 5. Stretch assignment

Add a repeated-action detector and distinguish legitimate polling from a stuck loop. Add token and time budgets.

## 6. Check your understanding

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
