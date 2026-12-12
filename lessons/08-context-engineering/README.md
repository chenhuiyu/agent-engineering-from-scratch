# Context engineering and budgeting

<!-- landing-page -->

[中文讲义](README.zh-CN.md) · [Previous lesson](../07-workflows-planning/) · [Course home](../../README.md) · [Next lesson](../09-rag-retrieval/)

**Level:** Core · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/04-retrieval.md)

## Read the full chapter

Start here: **[Textbook: Context windows as a packing problem](TEXTBOOK.md)** — the complete book-style chapter. It turns the context window into a packing problem: mandatory items first, optional items ranked by value, output space reserved — then shows why priority greedy is not optimal, how the knapsack and its dynamic-programming solution work, how often greedy loses in practice, and where the knapsack model itself breaks down (dependencies, diminishing returns, versions, permissions), ending with exercises and full solutions. ([中文完整教材](TEXTBOOK.zh-CN.md))

**How to read it:** first pass, Sections 1–4, then do the lab; second pass, Sections 5–8, then run the research experiment and change one variable at a time.

After this lesson you will be able to budget a context window, implement a packer, and judge when a greedy packing is good enough — see Done when below.

![Context engineering and budgeting](../../docs/diagrams/localized/08-context-engineering.svg)
*Figure: the context budget is fixed — mandatory items go in first, optional items compete for what is left, and output space is reserved.*

## Hands-on lab

Implement `pack(required, optional, budget, cost)` in [exercise.py](exercise.py). The contract:

- `required` is a list of strings that must be kept; `optional` is a list of `(priority, text)` pairs; `cost` is an injected cost function such as `len`.
- Return a list of strings: all required items first, then optional items in descending priority order with stable ties, skipping any item that does not fit in the remaining budget.
- If the required items alone exceed the budget, raise `ValueError`.
- Example: `pack(["sys"], [(1, "aa"), (3, "longgg"), (2, "bb")], 7, len)` returns `["sys", "bb", "aa"]`.

Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py) first, write down the inputs, outputs, invariants and error paths, and implement the contract without copying the reference solution.

The lab assumes nonnegative costs; a production implementation should validate that contract.

```bash
# From the repository root — run the reference checks
python scripts/check.py 08-context-engineering
# Check your implementation against the acceptance tests
python scripts/check.py 08-context-engineering --exercise
```

After finishing, compare with [solution.py](solution.py) and explain why each branch exists.

You can also run the tests directly with `python -m unittest discover -s lessons/08-context-engineering -p 'test_lab.py' -v`.

You can also run the greedy-versus-exact experiment in [research.py](research.py) — see [research.ipynb](research.ipynb) — to measure how often greedy packing loses to the optimal solution.

**Stretch:** compare greedy priority packing with a knapsack solver; measure task accuracy at fixed token budgets and reserve capacity for generated output.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Links

- **Textbook:** [English](TEXTBOOK.md) · [中文](TEXTBOOK.zh-CN.md)
- **Lab:** [Exercise](exercise.py) · [Solution](solution.py) · [Tests](test_lab.py) · [Research code](research.py)
- **More:** [Deep dive](DEEP_DIVE.md) · [Research notebook](research.ipynb) · [Foundation reading](../../docs/foundations/04-retrieval.md)
- **Further reading:** [Effective context engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) · [Tokenization overview](https://platform.openai.com/tokenizer)
