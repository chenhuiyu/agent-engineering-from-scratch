# Harnesses, checkpoints and idempotency

<!-- landing-page -->
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/13-harness/notebook.ipynb)

[中文讲义](README.zh-CN.md) · [Previous lesson](../12-multi-agent/) · [Course home](../../README.md) · [Next lesson](../14-evaluation/)

**Level:** Advanced · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/05-production.md)

## Read the full chapter

Start here: **[Textbook: Harness engineering: what happens if the agent crashes halfway?](TEXTBOOK.md)** — the complete book-style chapter. It starts from a payment that may have happened twice, defines the harness, checkpoint, idempotency key, receipt and outbox, walks through one complete run, builds an idempotent apply in SQLite, and shows how one key leads to two outcomes in a crash experiment — then covers the mathematics of the ambiguous window, the outbox pattern, everything that can go wrong, five common misunderstandings, and worked exercises with full solutions. ([中文完整教材](TEXTBOOK.zh-CN.md))

**How to read it:** first pass, Sections 1–4, then do the lab; second pass, Sections 5–8, then run the research experiment and change one variable at a time.

After this lesson you will be able to make retries safe, build a checkpointed operation, and say what a crash leaves unknown — see Done when below.

![Harnesses, checkpoints and idempotency](../../docs/diagrams/textbook/13-concept.svg)
*Figure: a local checkpoint cannot prove the external effect occurred. Intent is persisted before the call; the receipt is stored before the acknowledgment.*

## Hands-on lab

Implement `apply(db, op_id, delta)` in [exercise.py](exercise.py) for a sqlite connection. Use tables `operations(id PRIMARY KEY, delta)` and `balance(id PRIMARY KEY, points)`. Return the current points; a duplicate with the same delta does not apply twice, and a conflicting delta raises `ValueError`.

Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py) first, write down the inputs, outputs, invariants and error paths, and implement the contract without copying the reference solution.

```bash
# From the repository root — run the reference checks
python scripts/check.py 13-harness
# Check your implementation against the acceptance tests
python scripts/check.py 13-harness --exercise
```

After finishing, compare with [solution.py](solution.py) and explain why each branch exists.

Or click the **Open in Colab** badge above to run the interactive notebook in your browser — no setup needed. The notebook charts retry attempts per step and the checkpoint/resume timeline around a simulated crash.

Then run the research experiment in [research.py](research.py): it crashes a fake service at three points and retries with the same key or a new one — the same key applies the effect once in all six cells, while a new key after a crash between effect and acknowledgment applies it twice.

**Stretch:** inject a crash after a remote operation succeeds but before its response is stored. Explain recovery using the remote idempotency key and read-after-write reconciliation.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Links

- **Textbook:** [English](TEXTBOOK.md) · [中文](TEXTBOOK.zh-CN.md)
- **Lab:** [Exercise](exercise.py) · [Solution](solution.py) · [Tests](test_lab.py) · [Research code](research.py)
- **More:** [Deep dive](DEEP_DIVE.md) · [Core notebook](notebook.ipynb) · [Research notebook](research.ipynb) · [Foundation reading](../../docs/foundations/05-production.md)
- **Further reading:** [SQLite transactions](https://docs.python.org/3/library/sqlite3.html) · [AWS idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) · [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/)
