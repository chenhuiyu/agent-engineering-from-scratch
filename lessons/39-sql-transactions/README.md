# SQL transactions and atomic state changes

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../01-python-data/README.md)

**L0 · 90–150 minutes · standard-library Python**

## 1. Why this matters and how it works

A transaction groups changes into a single commit or rollback. In an agent, recording a decision and debiting a budget must not leave a partially updated state. Atomicity is distinct from isolation: concurrent readers/writers require a database-specific concurrency strategy. SQLite serializes writers; it is not a distributed transaction manager. A conditional UPDATE protects a nonnegative balance, while a unique operation ID prevents repeated debits. The operation ID must be bound to the original amount to reject conflicting retries.

Figure: BEGIN IMMEDIATE, a balance read, a conditional UPDATE and a single commit or rollback — no partial state.

![debit() in one transaction: commit or rollback](../../docs/diagrams/mermaid/39-sql-transactions-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["debit(db, op, amount)"] --> B["BEGIN IMMEDIATE"]
    B --> C["Read balance"]
    C --> D["Balance >= amount?"]
    D -->|no| E["ROLLBACK, return False"]
    D -->|yes| F["Conditional UPDATE, record op id"]
    F --> G["COMMIT, return True"]
    E --> H["No partial state"]
    G --> H
```
</details>

## 2. Worked example

With balance 10, debit 7 with ID a succeeds; replaying a with 7 returns the previous success, a with 8 is a conflict, and b with 4 fails without recording b. BEGIN IMMEDIATE acquires the write reservation before reading.

Figure: replaying op a with 7 returns the previous success, a with 8 conflicts, and b with 4 fails without recording b.

![Worked example: replay, conflict, insufficient balance](../../docs/diagrams/mermaid/39-sql-transactions-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Balance 10"] --> B["debit(a, 7): success, balance 3"]
    B --> C["Replay debit(a, 7): previous success"]
    C --> D["debit(a, 8): conflict, reject"]
    D --> E["debit(b, 4): insufficient, False"]
    E --> F["b is NOT recorded"]
    F --> G["One transaction: all or nothing"]
```
</details>

## 3. Implementation lab

Implement debit(db, op, amount) using one transaction on an idle SQLite connection. Return True for success/replay, False for insufficient balance. Reject nonpositive amounts and conflicting reuse of an ID. Roll back on failure.

Read the [tests](test_lab.py) and implement [exercise.py](exercise.py) before inspecting [solution.py](solution.py).

```bash
python scripts/check.py 39-sql-transactions --exercise
python scripts/check.py 39-sql-transactions
```

## 4. Failure-driven advanced assignment

Run two independent connections against a temporary database; inject a failure after the UPDATE and prove no partial debit. Compare optimistic concurrency and BEGIN IMMEDIATE, including lock timeouts. External tool actions still require an outbox or reconciliation protocol.

Figure: a crash before COMMIT leaves no partial debit; atomicity is not the same as isolation.

![Crash after UPDATE: rollback proves atomicity](../../docs/diagrams/mermaid/39-sql-transactions-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant C as Connection
    participant DB as SQLite
    C->>DB: BEGIN IMMEDIATE
    C->>DB: UPDATE balance, record op
    Note over C: crash before COMMIT
    C->>DB: reconnect, ROLLBACK
    DB-->>C: no partial debit
    Note over DB: atomicity holds, isolation needs strategy
```
</details>

## 5. Mastery check

Submit the passing tests, at least one original counterexample, an experiment or failure trace, and a short design review explaining assumptions, trade-offs and limitations. Distinguish what the code proves from production guarantees it does not provide.

## 6. Primary reading

- https://docs.python.org/3/library/sqlite3.html

Read the primary source and compare its production contract with the teaching implementation; record the version or access date.
