# Tool calling and typed contracts

<!-- landing-page -->

[中文讲义](README.zh-CN.md) · [Previous lesson](../04-llm-foundations/) · [Course home](../../README.md) · [Next lesson](../06-agent-loop/)

**Level:** Core · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/03-llm.md)

## Read the full chapter

Start here: **[Textbook: Tool calling: a suggestion is not permission](TEXTBOOK.md)** — the complete book-style chapter. It starts from a question that needs a lookup, not a guess, builds a minimal typed contract for one stock lookup, walks through the dispatcher step by step, catalogues everything that can go wrong, and separates shape validation from authority — then covers why reads are not writes, how a registry grows without losing the boundary, five common misunderstandings, and worked exercises with full solutions. ([中文完整教材](TEXTBOOK.zh-CN.md))

After this lesson you will be able to explain why a tool proposal is not permission, implement a typed dispatcher, and judge what is still missing for production — see Done when below.

![Tool calling and typed contracts](../../docs/diagrams/localized/05-tool-calling.svg)
*Figure: the model only proposes a call — the registry and dispatcher decide what actually runs, and the observation feeds back.*

## Hands-on lab

Implement `dispatch(name, args, catalog)` in [exercise.py](exercise.py) for the `lookup_stock` tool. Accept only a dict `args` with exactly one key, `sku`, a nonempty string. Return `{"ok": True, "stock": n}` on success — zero stock is a valid success, not a missing product — or `{"ok": False, "error": reason}` with `unknown_tool` for an unregistered name, `invalid_args` for malformed arguments, and `not_found` for a missing record. The acceptance tests in [test_lab.py](test_lab.py) pin the contract:

```python
dispatch("lookup_stock", {"sku": "A"}, {"A": 0}) == {"ok": True, "stock": 0}
dispatch("delete", {}, {})["error"] == "unknown_tool"
dispatch("lookup_stock", {"sku": 1}, {})["error"] == "invalid_args"
dispatch("lookup_stock", {"sku": "X"}, {})["error"] == "not_found"
```

Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py) first, write down the inputs, outputs, invariants and error paths, and implement the contract without copying the reference solution.

```bash
# From the repository root — run the reference checks
python scripts/check.py 05-tool-calling
# Check your implementation against the acceptance tests
python scripts/check.py 05-tool-calling --exercise
```

After finishing, compare with [solution.py](solution.py) and explain why each branch exists. [research.py](research.py) runs a small experiment comparing schema-only dispatch with scoped dispatch on identical allowed and forbidden fixtures: schema-only lets 1 forbidden read through, scoped lets 0 through.

**Stretch:** add a read-only order tool and demonstrate that an unregistered mutation is impossible even if the model requests it.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Links

- **Textbook:** [English](TEXTBOOK.md) · [中文](TEXTBOOK.zh-CN.md)
- **Lab:** [Exercise](exercise.py) · [Solution](solution.py) · [Tests](test_lab.py) · [Research code](research.py)
- **More:** [Deep dive](DEEP_DIVE.md) · [Research notebook](research.ipynb) · [Foundation reading](../../docs/foundations/03-llm.md)
- **Further reading:** [Writing effective tools](https://www.anthropic.com/research/writing-tools-for-agents) · [OpenAI building agents](https://developers.openai.com/tracks/building-agents)
