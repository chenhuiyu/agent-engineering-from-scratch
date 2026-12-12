# Session and long-term memory

<!-- landing-page -->

[中文讲义](README.zh-CN.md) · [Previous lesson](../09-rag-retrieval/) · [Course home](../../README.md) · [Next lesson](../11-mcp/)

**Level:** Core · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/04-retrieval.md)

## Read the full chapter

Start here: **[Textbook: Memory: remember the right fact, not every fact](TEXTBOOK.md)** — the complete book-style chapter. It starts from a preference that followed its user home, separates working, session and durable memory, walks through one complete run of setting, overriding, correcting and deleting a preference, builds a scoped SQLite fact store, and shows why the latest fact is not always the right one — then covers versioning, deletion, everything that can go wrong, five common misunderstandings, and worked exercises with full solutions. ([中文完整教材](TEXTBOOK.zh-CN.md))

**How to read it:** first pass, Sections 1–4, then do the lab; second pass, Sections 5–8, then run the research experiment and change one variable at a time.

After this lesson you will be able to store facts with scope and provenance, and judge when a memory system is serving a deleted or out-of-scope fact — see Done when below.

![Session and long-term memory](../../docs/diagrams/textbook/10-concept.svg)
*Figure: scope and deletion are eligibility rules, not ranking scores. A fact is retrieved only if it is in scope, unexpired, and not deleted.*

## Hands-on lab

Implement a `Memory` class with `put(user, key, value)`, `get(user, key)`, `delete(user, key)` and `close()` in [exercise.py](exercise.py). The constructor takes a `path` defaulting to `":memory:"`; SQLite stores facts under the composite primary key `(user, key)` with UPSERT, and `get` returns `None` for an absent fact.

Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py) first, write down the inputs, outputs, invariants and error paths, and implement the contract without copying the reference solution.

```bash
# From the repository root — run the reference checks
python scripts/check.py 10-memory
# Check your implementation against the acceptance tests
python scripts/check.py 10-memory --exercise
```

You can also run the tests directly with `python -m unittest discover -s lessons/10-memory -p 'test_lab.py' -v`.

After finishing, compare with [solution.py](solution.py) and explain why each branch exists.

Then run the research experiment in [research.py](research.py): it compares a latest-wins policy with a scoped policy on five queries from the chapter's timeline — latest scores 4 of 5, scoped scores 5 of 5, and the one miss is a session override leaking into a new session.

**Stretch:** add provenance, expiration and a consent flag. Design an eval that checks correction and deletion rather than just fact recall.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Links

- **Textbook:** [English](TEXTBOOK.md) · [中文](TEXTBOOK.zh-CN.md)
- **Lab:** [Exercise](exercise.py) · [Solution](solution.py) · [Tests](test_lab.py) · [Research code](research.py)
- **More:** [Deep dive](DEEP_DIVE.md) · [Research notebook](research.ipynb) · [Foundation reading](../../docs/foundations/04-retrieval.md)
- **Further reading:** [SQLite Python docs](https://docs.python.org/3/library/sqlite3.html) · [Generative Agents paper](https://arxiv.org/abs/2304.03442) · [Awesome LLM Memory](https://github.com/chenhuiyu/awesome-llm-memory)
