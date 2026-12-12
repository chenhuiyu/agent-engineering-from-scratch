# Context engineering and budgeting

[中文讲义](README.zh-CN.md) · [Previous lesson](../07-workflows-planning/) · [Course home](../../README.md) · [Next lesson](../09-rag-retrieval/)

**Level:** Core · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/04-retrieval.md)

## 1. Learn the foundations

Context engineering decides what information enters each model call. Separate stable instructions, recent turns, retrieved facts and tool results. More context is not automatically better: redundant content increases latency and cost and can obscure relevant facts. A budget must account for output reservation and tool schemas. Summaries are lossy; keep original references for important facts. Never silently truncate privileged instructions.

Figure: the context budget is fixed — mandatory items go in first, optional items compete for what is left, and output space is reserved.

![Context engineering and budgeting — diagram](../../docs/diagrams/mermaid/08-context-engineering.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Total budget"] --> B["Mandatory items first"]
    B --> C["Optional items by value"]
    C --> D["Fits in budget?"]
    D -->|"yes"| E["Include"]
    D -->|"no"| F["Drop or summarize"]
    E --> G["Reserve output space"]
    F --> G
    G --> H["Assemble prompt"]
```
</details>

## 2. Walk through a concrete example

Pack a prompt from mandatory instructions and optional prioritized documents. Costs are supplied by an injected tokenizer so the algorithm does not pretend that characters are tokens. A greedy priority policy is simple but not globally optimal; it can leave unused capacity. Count serialization overhead conservatively in production.

Figure: mandatory items go in first, optional items are sorted by descending priority with stable ties, items that do not fit are skipped, and output space is reserved.

![Greedy context packing, step by step — diagram](../../docs/diagrams/mermaid/08-context-engineering-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["pack required, optional, budget, cost"] --> B["Add all required items"]
    B --> C["Required over budget?"]
    C -->|"yes"| D["Reject: mandatory overflow"]
    C -->|"no"| E["Sort optional by priority desc, stable ties"]
    E --> F["Next optional item fits?"]
    F -->|"yes"| G["Include it"]
    F -->|"no"| H["Skip it"]
    G --> F
    H --> F
    F -->|"list done"| I["Reserve output space, assemble prompt"]
```
</details>

## 3. Read and run the example

The reference implementation is in [solution.py](solution.py). Read it line by line and predict the output for the examples in [test_lab.py](test_lab.py) before running them.

```bash
# From the repository root
python -m unittest discover -s lessons/08-context-engineering -p 'test_lab.py' -v
```

## 4. Hands-on lab

Implement pack(required, optional, budget, cost), with optional list of (priority, text). Keep required intact, sort optional by descending priority (stable ties), skip items that do not fit, reject mandatory overflow. Return list of strings.

1. Open [exercise.py](exercise.py). Implement the contract without copying the reference solution.
2. Run the same acceptance tests against your work:

```bash
python scripts/check.py 08-context-engineering --exercise
```

3. Add at least two negative or boundary cases to the tests. Compare your approach with the reference only after attempting the lab.

## 5. Stretch assignment

Compare greedy priority with a knapsack solver; measure task accuracy at fixed token budgets and reserve capacity for generated output.

Figure: greedy packing is simple and fast but can leave capacity unused; a knapsack solver fits better at higher compute cost — and privileged instructions are never silently truncated.

![Greedy pack vs knapsack solver — diagram](../../docs/diagrams/mermaid/08-context-engineering-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Greedy priority pack"] --> B["Simple, fast"]
    A --> C["Can leave capacity unused"]
    D["Knapsack solver"] --> E["Closer to optimal fit"]
    D --> F["More compute, more complexity"]
    G["Lesson rule"] --> H["Mandatory first, optional by value"]
    G --> I["Never silently truncate privileged instructions"]
```
</details>

## 6. Check your understanding

- Explain the core mechanism without using a framework name. Draw the input, state, output and failure path.
- Which assumption does this toy implementation make that would break at production scale?
- How would you measure correctness, latency and failure recovery? Give one concrete test case for each.

## 7. Further study (primary references where possible)

- [Effective context engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents)
- [Tokenization overview](https://platform.openai.com/tokenizer)

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Advanced engineering analysis

Context packing resembles knapsack: maximize sum of utility subject to sum of token costs <= B. Greedy priority is not optimal in general; two medium-cost useful documents may beat one large high-priority item. Tokenize with the target provider before deployment.
