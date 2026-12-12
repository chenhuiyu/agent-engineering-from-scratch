# The agent loop: observe, act, stop

<!-- landing-page -->
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/06-agent-loop/notebook.ipynb)

[中文讲义](README.zh-CN.md) · [Previous lesson](../05-tool-calling/) · [Course home](../../README.md) · [Next lesson](../07-workflows-planning/)

**Level:** Core · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/03-llm.md)

## Read the full chapter

Start here: **[Textbook: The agent loop](TEXTBOOK.md)** — the complete book-style chapter. It builds the loop from one order lookup, explains state, policy and termination, works through stuck detection, the state machine, the reliability math and the cost of remembering everything, and ends with exercises and full solutions. ([中文完整教材](TEXTBOOK.zh-CN.md))

After this lesson you will be able to explain the loop, implement it, and judge when it should stop — see Done when below.

![Agent loop](../../docs/diagrams/agent-loop.svg)
*Figure: the agent loop — every iteration consumes budget and ends at an explicit stop.*

## Hands-on lab

Implement `run(model, tool, max_steps=5)` in [exercise.py](exercise.py). The model receives the event list and returns `{final: string}` or `{tool: name, args: dict}`. Return `(answer, events)`; a malformed action or an exhausted budget raises `RuntimeError`. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py) first, write down the inputs, outputs, invariants and error paths, and implement the contract without copying the reference solution.

```bash
# From the repository root — run the reference checks
python scripts/check.py 06-agent-loop
# Check your implementation against the acceptance tests
python scripts/check.py 06-agent-loop --exercise
```

Or click the **Open in Colab** badge above to run the interactive notebook in your browser — no setup needed. The notebook draws the agent-loop step timeline and the token-budget consumption per step.

After finishing, compare with [solution.py](solution.py) and explain why each branch exists.

**Stretch:** add a repeated-action detector that distinguishes legitimate polling from a stuck loop, then add token and time budgets. Add at least two negative or boundary cases to the tests.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Links

- **Textbook:** [English](TEXTBOOK.md) · [中文](TEXTBOOK.zh-CN.md)
- **Lab:** [Exercise](exercise.py) · [Solution](solution.py) · [Tests](test_lab.py) · [Research code](research.py)
- **More:** [Deep dive](DEEP_DIVE.md) · [Core notebook](notebook.ipynb) · [Research notebook](research.ipynb) · [Foundation reading](../../docs/foundations/03-llm.md)
- **Further reading:** [Building effective agents](https://www.anthropic.com/research/building-effective-agents) · [ReAct paper](https://arxiv.org/abs/2210.03629) · [A practical guide](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/)
