# SQL transactions and atomic state changes

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../01-python-data/README.md)

**L0 · 90–150 minutes · standard-library Python**

## 1. Why this matters and how it works

A transaction groups changes into a single commit or rollback. In an agent, recording a decision and debiting a budget must not leave a partially updated state. Atomicity is distinct from isolation: concurrent readers/writers require a database-specific concurrency strategy. SQLite serializes writers; it is not a distributed transaction manager. A conditional UPDATE protects a nonnegative balance, while a unique operation ID prevents repeated debits. The operation ID must be bound to the original amount to reject conflicting retries.

## 2. Worked example

With balance 10, debit 7 with ID a succeeds; replaying a with 7 returns the previous success, a with 8 is a conflict, and b with 4 fails without recording b. BEGIN IMMEDIATE acquires the write reservation before reading.

## 3. Implementation lab

Implement debit(db, op, amount) using one transaction on an idle SQLite connection. Return True for success/replay, False for insufficient balance. Reject nonpositive amounts and conflicting reuse of an ID. Roll back on failure.

Read the [tests](test_lab.py) and implement [exercise.py](exercise.py) before inspecting [solution.py](solution.py).

```bash
python scripts/check.py 39-sql-transactions --exercise
python scripts/check.py 39-sql-transactions
```

## 4. Failure-driven advanced assignment

Run two independent connections against a temporary database; inject a failure after the UPDATE and prove no partial debit. Compare optimistic concurrency and BEGIN IMMEDIATE, including lock timeouts. External tool actions still require an outbox or reconciliation protocol.

## 5. Mastery check

Submit the passing tests, at least one original counterexample, an experiment or failure trace, and a short design review explaining assumptions, trade-offs and limitations. Distinguish what the code proves from production guarantees it does not provide.

## 6. Primary reading

- https://docs.python.org/3/library/sqlite3.html

Read the primary source and compare its production contract with the teaching implementation; record the version or access date.
