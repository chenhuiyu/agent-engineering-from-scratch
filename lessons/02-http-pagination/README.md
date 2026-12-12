# 02. HTTP, REST APIs and cursor pagination

<!-- landing-page -->
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/02-http-pagination/notebook.ipynb)

[中文](README.zh-CN.md) · [Previous lesson](../01-python-data/) · [Course home](../../README.md) · [Next lesson](../03-async-resilience/)

**Level:** Foundation · **Suggested time:** 90–120 minutes · **Prerequisites:** [Lesson 01 (Python data)](../01-python-data/) · **Stack:** Python 3.11+

**Foundation reading:** [Extended notes](../../docs/foundations/02-http.md)

## Read the full chapter

Start here: **[Textbook: Pagination](TEXTBOOK.md)** — the complete book-style chapter. It starts from a list that does not sit still, defines the six words that do all the work, walks one complete run step by step, builds the collector, then covers everything that can go wrong, the three-strategy experiment, the arithmetic of shifting indices, and what a snapshot charges. It closes with five misunderstandings and exercises Q1–Q5 with full solutions. ([中文完整教材](TEXTBOOK.zh-CN.md))

After this lesson you will be able to collect a complete result from a paginated API, terminate reliably, and avoid duplicating effects after a timeout — see Done when below.

![Cursor pagination](../../docs/diagrams/textbook/02-concept.svg)
*Figure: a cursor is an opaque continuation contract, not a page number.*

## Hands-on lab

Implement `collect(fetch, max_pages=100)` in [exercise.py](exercise.py). The teaching `fetch(cursor)` returns `(items, next_cursor)`; `fetch` is supplied as an argument, so the lab makes no HTTP requests and runs offline. Only a `None` continuation means normal completion: an empty page may continue, a repeated cursor raises `RuntimeError("cursor cycle")`, and an exhausted page budget raises `RuntimeError("page limit")`. Read [test_lab.py](test_lab.py) first, implement the contract independently, then review [solution.py](solution.py).

```bash
# From the repository root — run the reference checks
python scripts/check.py 02-http-pagination
# Check your implementation against the acceptance tests
python scripts/check.py 02-http-pagination --exercise
```

Or click the **Open in Colab** badge above to run the interactive notebook in your browser — no setup needed.

After finishing, compare with [solution.py](solution.py) and explain why each branch exists.

**Stretch:** implement stable-ID deduplication preserving first-appearance order, and a bounded backoff function that returns `None` when there is not enough time for the full delay. Then run the experiment in [research.py](research.py): compare offset, keyset and snapshot strategies on identical data under concurrent insertion and deletion, and record duplicates, omissions, call counts and termination reasons.

## Done when

- [ ] I can explain HTTP request fields and common response codes.
- [ ] I can derive the concurrent-insertion counterexample.
- [ ] I can distinguish empty pages, cursor cycles and exhausted budgets.
- [ ] I can distinguish read timeouts from ambiguous write effects.
- [ ] I completed the lab and added a boundary test.

## Links

- **Textbook:** [English](TEXTBOOK.md) · [中文](TEXTBOOK.zh-CN.md)
- **Lab:** [Exercise](exercise.py) · [Solution](solution.py) · [Tests](test_lab.py) · [Research code](research.py)
- **More:** [Deep dive](DEEP_DIVE.md) · [Core notebook](notebook.ipynb) · [Research notebook](research.ipynb) · [Foundation reading](../../docs/foundations/02-http.md)
- **Further reading:** [MDN HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview) · [GitHub API pagination](https://docs.github.com/en/rest/using-the-rest-api/using-pagination-in-the-rest-api) · [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110)
