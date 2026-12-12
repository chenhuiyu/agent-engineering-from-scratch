<!-- landing-page -->
# SQL transactions and atomic state changes

[中文讲义](README.zh-CN.md) · [Previous lesson](../38-backpressure/) · [Course home](../../README.md) · [Next lesson](../40-deterministic-replay/)

**Level:** L0 · **Suggested time:** 90–150 minutes · **Prerequisites:** Lesson 01, especially Python data types and function calls

## Read the full chapter

Start here: **[Textbook: SQL transactions — one commit or no change at all](TEXTBOOK.md)** — the complete book-style chapter. It starts from a budget wallet that can half-charge a user, defines the five ideas the chapter rests on (transaction, atomicity, isolation, idempotency key, conditional update), builds one guarded debit line by line, measures the lost update it prevents, proves the accounting invariant it preserves, and ends with exercises and full solutions. ([中文完整教材](TEXTBOOK.zh-CN.md))

After this lesson you will be able to write a debit that cannot half-happen, explain why a read-then-write is a race, and say exactly what a transaction does and does not guarantee — see Done when below.

First pass: Sections 1–4, then the lab; second pass: Sections 5–9, then the advanced assignment in the deep dive — the mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does.

![debit() in one transaction: commit or rollback](../../docs/diagrams/mermaid/39-sql-transactions-1.svg)
*Figure: BEGIN IMMEDIATE, a balance read, a conditional UPDATE and a single commit or rollback — no partial state.*

## Chapter map

1. A question that needs a transaction
2. Five words that do all the work
3. One complete run, step by step
4. Building the debit
5. Everything that can go wrong
6. The hard question: why can't you just read, then write?
7. From code to a state machine
8. The mathematics of the invariant
9. The cost of doing it safely
10. Three ways to move money
11. Five misunderstandings
12. Worked exercises with full solutions
13. Summary and next step

## Hands-on lab

Implement `debit(db, op, amount)` in [exercise.py](exercise.py), using one transaction on an idle SQLite connection. Return `True` for success or a replay of the same operation, `False` for insufficient balance. Reject nonpositive amounts and conflicting reuse of an operation ID, and roll back on failure. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py) first, write down the inputs, outputs, invariants and error paths, and implement the contract without copying the reference solution. Python standard library only.

```bash
# From the repository root — run the reference checks
python scripts/check.py 39-sql-transactions
# Check your implementation against the acceptance tests
python scripts/check.py 39-sql-transactions --exercise
```

After finishing, compare with [solution.py](solution.py) and explain why each branch exists.

**Stretch:** run two independent connections against a temporary database, inject a failure after the UPDATE, and prove no partial debit. Compare optimistic concurrency with `BEGIN IMMEDIATE`, including lock timeouts.

## Done when

- [ ] I can explain what a transaction guarantees and what it does not.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Links

- **Textbook:** [English](TEXTBOOK.md) · [中文](TEXTBOOK.zh-CN.md)
- **Lab:** [Exercise](exercise.py) · [Solution](solution.py) · [Tests](test_lab.py)
- **More:** [Deep dive](DEEP_DIVE.md)
- **Further reading:** [Python sqlite3 documentation](https://docs.python.org/3/library/sqlite3.html)
