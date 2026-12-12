# SQL transactions: one commit or no change at all

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 01, especially Python data types and function calls

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working debit that cannot half-happen, and a concrete sense of what a transaction actually guarantees. Second pass: Sections 5–9, then try the advanced assignment in the [deep dive](DEEP_DIVE.md) and change one variable at a time.

The mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the `BEGIN IMMEDIATE` will feel earned rather than ritual.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a transaction](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the debit](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why can't you just read, then write?](#chapter-section-6)
- [7. From code to a state machine](#chapter-section-7)
- [8. The mathematics of the invariant](#chapter-section-8)
- [9. The cost of doing it safely](#chapter-section-9)
- [10. Three ways to move money](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a transaction

A debit of 12 arrives when the balance is 10. If it leaves no operation record, what happens when the same ID is retried after a top-up?

![Three-panel example: Insufficient funds — Balance 10; debit 12 rejected — Rollback; no operation row is written / Retry after top-up — Balance 20 → 8 — This attempt commits the first debit / Replay after success — Same ID: balance stays at 8 — A successful operation isn't charged twice](../../docs/diagrams/textbook/39-mobile-example.svg)
**Figure 39.1.** A successful operation isn't charged twice.

Imagine your agent has a budget wallet. It starts the day with 10 credits. A task costs 7 credits. The agent does the work, and then it must do two things: deduct 7 from the wallet, and record that the deduction happened, so that a retry does not charge the user twice.

Now imagine the machine crashes between those two steps. The balance says 3, but there is no record of the deduction. Or the other way round: the record exists, but the balance still says 10. Either way the books no longer add up, and nobody can tell from the database alone whether the user was charged once, twice, or not at all.

That is the problem a transaction solves, and the solution is smaller than the word suggests. A transaction groups several changes into one unit: either all of them are committed together, or none of them happens at all. There is no third outcome. No half-deducted balance, no orphaned record, no state that needs a human to untangle it afterwards.

> **Key idea.** A transaction turns "do these two things" into "do these two things, or do neither". The database enforces the "or neither" part, not your code. If you remember one sentence from this chapter, remember that one.

The mechanism that does this is one SQL statement — `BEGIN IMMEDIATE` — plus a disciplined habit: check the result of every write, and roll back on any failure. But that one statement hides a distinction that confuses almost everyone the first time they meet it: atomicity is not isolation. A transaction guarantees that your own changes commit together. It does not by itself guarantee what happens when two writers act at the same time. That is the whole chapter, stated in advance.

![Wallet, two changes, one commit; a crash rolls back to 10 coins](../../docs/diagrams/textbook/39-atomic-commit.svg)

**Figure 39.2.** Two changes, one commit: deduct 7 and record the deduction commit together, and a crash between them rolls everything back to 10 coins.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any SQL, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later section will feel mysterious.

### transaction

A transaction is a group of database statements that commit together or roll back together. The statements inside it are invisible to other connections until the commit, and if anything fails, the rollback erases all of them as if they never ran.

### atomicity

Atomicity is the "all or nothing" property: a transaction's changes either all become permanent at commit, or none of them do. Here "all" means every statement in the transaction, and "nothing" means the database looks exactly as it did before the transaction began. Atomicity says nothing about concurrent writers; that is isolation's job.

### isolation

Isolation is the property that decides what concurrent transactions can observe about each other. A transaction with weak isolation can read another transaction's half-finished state; a transaction with strong isolation cannot. SQLite's answer is blunt: one writer at a time, enforced by a lock. Other databases give subtler answers, and Section 10 compares them.

### idempotency key

An idempotency key is a caller-chosen identifier for one logical operation, stored with the operation's result. Replaying the same key with the same inputs returns the previous result instead of doing the work again. Here the key is `op`, the operation ID, and the stored result is the amount that was debited. The key must be bound to the original amount: the same key with a different amount is a conflict, not a retry.

### conditional update

A conditional update is an `UPDATE` whose `WHERE` clause tests the current database state, so the database itself decides whether the change applies. `UPDATE account SET balance = balance - 7 WHERE balance >= 7` deducts 7 only if the balance is at least 7, and reports how many rows it changed. The row count is the verdict: 1 means the debit happened, 0 means it did not.

Notice what is missing from these definitions. There is no mention of a particular database server, a particular isolation level name, or a distributed transaction protocol. That is deliberate. This chapter isolates one component — a single local transaction on one SQLite connection — and studies it until it is boring. Distributed transactions add coordinators and two-phase commit around it, and Section 9 says exactly what this chapter does not cover.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a single wallet go through four calls. The account starts with a balance of 10 and an empty operations table. Here is the whole run, exactly as the code in Section 4 produces it:

| Call | Result | Balance after | Operations recorded |
|---|---|---|---|
| `debit(db, "a", 7)` | `True` | 3 | 1 (`a`, 7) |
| `debit(db, "a", 7)` again | `True` (replay) | 3 | 1 (unchanged) |
| `debit(db, "a", 8)` | `ValueError: conflicting operation` | 3 | 1 (unchanged) |
| `debit(db, "b", 4)` | `False` (insufficient) | 3 | 1 (`b` not recorded) |

Walk through it slowly, because every later section refers back to this table.

The first call deducts 7 from 10, leaving 3, and records operation `a` with amount 7. Two changes, one commit. The second call replays the same operation ID with the same amount. The code finds `a` already recorded with amount 7, so it returns `True` without touching the balance. **A retry is not a second debit.** That is the idempotency key doing its job.

The third call replays `a` with a different amount, 8. The recorded amount is 7, the requested amount is 8, and those disagree. The code raises `ValueError("conflicting operation")`. This is the case people forget: an idempotency key that only checks "have I seen this ID?" would return the previous success and silently pretend an 8-credit debit had happened. Binding the key to the amount turns a silent lie into a loud error.

The fourth call tries a new operation, `b`, for 4 credits. The balance is 3, so the conditional update matches zero rows and the code returns `False`. Crucially, `b` is **not** recorded: the operations table still holds exactly one row. A failed debit must leave no trace that could later be mistaken for a success.

Three things in this table deserve attention.

First, **the return value has three meanings, not two**. `True` means the debit happened or had already happened. `False` means the balance was insufficient — a normal business outcome, not an error. An exception means the request itself was invalid or conflicted. Collapsing `False` and the exception into one signal would force the caller to guess whether the money moved.

Second, **the balance and the operations table always agree**. After every call, the initial balance minus the current balance equals the sum of the recorded amounts. Start with $B_0 = 10$, where $B_0$ is the opening balance. After the first call the balance is $B = 3$, where $B$ is the current balance, and the recorded amounts sum to $7$.

Check: $B_0 - B = 10 - 3 = 7$, which equals the recorded sum. That equation is the invariant of this chapter, and Section 8 proves it holds after every call.

Third, notice what does not happen. No call ever leaves the balance deducted without a record, or a record without a deduction. **The transaction makes the two changes one change.** That is the whole point, and it is enforced by the database, not by careful ordering in your code.

Now consider the unhappy version of the same run, the one the tests in [test_lab.py](test_lab.py) actually check. A database trigger is installed that fails every insert into the operations table. The debit deducts 2 from a balance of 10, then the insert fails, and the transaction rolls back. The measured result: the balance is back to 8 after the first successful debit — wait, read that again, because the numbers matter.

The first debit of 2 succeeds, leaving 8. The second debit, which hits the failing trigger, raises an error and the balance stays at 8. The failed debit changed nothing, not even partially. Section 5 is entirely about these endings.

![Ledger of the four calls: one debit, one replay, one conflict, one never written](../../docs/diagrams/textbook/39-ledger-four-calls.svg)

**Figure 39.3.** The four calls of Section 3: a debits once, its replay charges nothing, the conflicting 8 is refused, and b is never written.

<a name="chapter-section-4"></a>

## 4. Building the debit

Here is the complete teaching implementation. It is twenty-one lines long, and you should read every one of them, because there is nothing else hiding behind it — no connection pool, no ORM, no hidden state.

```python
def debit(db, op, amount):
    if type(amount) is not int or amount <= 0 or not op:
        raise ValueError("invalid debit")
    db.execute("BEGIN IMMEDIATE")
    try:
        old = db.execute("SELECT amount FROM operations WHERE id=?", (op,)).fetchone()
        if old is not None:
            if old[0] != amount:
                raise ValueError("conflicting operation")
            db.commit()
            return True
        cur = db.execute("UPDATE account SET balance=balance-? WHERE id=1 AND balance>=?", (amount, amount))
        if cur.rowcount != 1:
            db.rollback()
            return False
        db.execute("INSERT INTO operations VALUES (?,?)", (op, amount))
        db.commit()
        return True
    except BaseException:
        db.rollback()
        raise
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause runs before any SQL: `if type(amount) is not int or amount <= 0 or not op`. Three conditions, all load-bearing. `type(amount) is not int` rejects floats, strings, and — subtly — booleans: `True` is an instance of `int` in Python, but `type(True) is not int` is `True`, so `True` is rejected as an amount.

That strictness is deliberate: a boolean is never a legitimate amount of money, and accepting it would silently debit 1 credit. `amount <= 0` rejects zero and negative debits. `not op` rejects an empty operation ID, because an empty key cannot distinguish one operation from another. Anything failing these checks raises `ValueError("invalid debit")` before a transaction is ever opened.

`db.execute("BEGIN IMMEDIATE")` opens the transaction and takes the write lock immediately. The word `IMMEDIATE` is doing real work here, and it is worth pausing on. A plain `BEGIN` in SQLite is deferred: it takes no lock until the first write, so two connections can both read the same balance and then collide. `BEGIN IMMEDIATE` reserves the writer's place before reading anything, so a second writer waits instead of reading stale state. Section 6 measures exactly what that waiting looks like.

Then the idempotency check: `old = db.execute("SELECT amount FROM operations WHERE id=?", (op,)).fetchone()`. If the operation ID is already recorded, the code compares the recorded amount with the requested one. A match commits the (empty) transaction and returns `True` — the previous success, replayed for free. A mismatch raises `ValueError("conflicting operation")`, and the `except` clause rolls back. Note the order: the check happens **inside** the transaction, after the lock is taken. Checking outside the transaction would let two concurrent retries both conclude "not yet recorded" and both debit.

The heart of the function is the conditional update: `UPDATE account SET balance=balance-? WHERE id=1 AND balance>=?`. The database evaluates `balance >= ?` against the current stored balance, atomically with the update. If the balance is at least the amount, exactly one row changes and `cur.rowcount` is 1. If not, zero rows change and `cur.rowcount` is 0. **The row count is the verdict.** The code never reads the balance into Python and decides there; the decision happens in the database, where it cannot race with another writer.

If the row count is not 1, the code rolls back and returns `False`. The rollback matters even though nothing was written yet: it releases the lock and ends the transaction cleanly, so the connection is usable for the next call. If the row count is 1, the code records the operation ID and commits. The commit is the moment both changes become permanent together — the deduction and the record, or neither.

The `except BaseException` clause is the safety net: any failure after `BEGIN IMMEDIATE` — a conflicting retry, a failed insert, a crash in the database driver — rolls back before the exception propagates. Catching `BaseException` rather than `Exception` is deliberate: even a `KeyboardInterrupt` or a system-level error must not leave a transaction half-open. A half-open transaction holds the write lock, and the next call on that connection would fail or, worse, silently join the abandoned transaction.

### Trying it with the worked example

Run the four calls from Section 3 and check that the answers match your hand computation:

```python
import sqlite3
from solution import debit

db = sqlite3.connect(":memory:")
db.executescript("CREATE TABLE account(id INTEGER PRIMARY KEY,balance INTEGER CHECK(balance>=0)); INSERT INTO account VALUES(1,10); CREATE TABLE operations(id TEXT PRIMARY KEY,amount INTEGER);")
assert debit(db, "a", 7) is True
assert debit(db, "a", 7) is True    # replay: no second debit
assert debit(db, "b", 4) is False   # insufficient: balance is 3
assert db.execute("SELECT balance FROM account").fetchone()[0] == 3
assert db.execute("SELECT count(*) FROM operations").fetchone()[0] == 1
```

These assertions are the contract, written as checks. If your implementation in [exercise.py](exercise.py) passes them, it agrees with the hand computation. Run them with `python scripts/check.py 39-sql-transactions --exercise`.

Two more measured facts are worth recording before moving on. Debiting the exact remaining balance works: after the table above, `debit(db, "d", 3)` returns `True` and the balance becomes 0, and a further `debit(db, "e", 1)` returns `False` with the balance still 0 and the operations table still holding 2 rows.

Zero is a legitimate balance, not an error. And the guard clause was verified against five bad inputs — `0`, `-3`, `True`, `7.0`, and an empty operation ID — each raising `ValueError("invalid debit")` with the balance and the operations table untouched.

### What this code is not

This is not a distributed transaction. There is no coordinator, no two-phase commit, no guarantee that spans two databases or a database plus an external API. It is not a concurrency framework either: it assumes one writer at a time in practice, because SQLite serializes writers with a lock, and Section 6 shows what happens when a second writer arrives.

And it is not a ledger: the operations table records what was debited, but it cannot prove that an external effect — a payment sent, a service called — actually happened. That gap is the subject of Lesson 28, the outbox pattern.

That spareness is the point. When you later use a production database with real isolation levels, it will do many things at once: MVCC snapshots, deadlock detection, serializable retries. Each of those features will be easier to understand because you have already seen the twenty-one lines underneath. Production databases add concurrency. They do not change the transaction.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A debit that only works when everything goes right is a demo. The interesting part of the design is the failure exits, because a wallet meets far more retries, conflicts, and crashes in production than clean runs. There are four failure modes in this chapter, and one silent danger outside the code.

**Invalid input.** A zero amount, a negative amount, a float, a boolean, or an empty operation ID all raise `ValueError("invalid debit")` before any SQL runs. The test in [test_lab.py](test_lab.py) checks one of these: `debit(db, "b", 0)` must raise `ValueError`. The five-input check in Section 4 covers the rest. The guard exists so that a broken caller fails loudly at the debit, instead of quietly recording a nonsense operation.

**Conflicting retry.** The same operation ID with a different amount raises `ValueError("conflicting operation")`. The test checks `debit(db, "a", 3)` after `debit(db, "a", 2)`: the recorded amount is 2, the requested amount is 3, and the code refuses. Notice what the code does **not** do: it does not return the previous success, and it does not apply the new amount. Either would be a lie. The only honest response is an error.

**Insufficient balance.** A debit larger than the balance returns `False`, not an exception. The test checks `debit(db, "b", 4)` after the balance has fallen to 3: it returns `False`, the balance stays 3, and the operations table still holds exactly 1 row. `False` is a business answer — "you cannot afford this" — and the caller is expected to handle it as a normal outcome. Treating it as an exception would force every insufficient-funds case through an error path, which is both slower to read and easier to mishandle.

**Failure after the update.** This is the case the transaction exists for. The test installs a trigger that fails every insert into the operations table, then calls `debit(db, "c", 1)` after a successful debit of 2 has left the balance at 8. The update succeeds, the insert raises `sqlite3.IntegrityError`, the `except` clause rolls back, and the measured balance afterwards is still 8.

The deduction is undone along with the failed record. Without the transaction, the balance would read 7 with no record of why — the exact corruption from Section 1.

> **Common mistake.** Checking the balance in Python and then updating it in a separate statement. `balance = SELECT ...; if balance >= amount: UPDATE ...` reads a value that another writer can change before your update runs. The check and the update must be one statement — the conditional `UPDATE` — or one locked transaction, or both. Section 6 measures what happens when they are not.

**The silent danger: a crash between commit and acknowledgment.** The transaction guarantees that the commit is atomic, but it cannot guarantee that the caller learns the outcome. If the process crashes after the database commits but before the function returns `True`, the caller does not know whether the debit happened.

Retrying with the same operation ID is safe — the replay path returns the previous success — but only because the idempotency key exists. Without it, the caller would face an unanswerable question: debit again and risk charging twice, or give up and risk charging never. The transaction solves the database half of the problem. The idempotency key solves the caller half.

One more detail deserves a second look: the `BEGIN IMMEDIATE` lock. With a plain deferred `BEGIN`, two connections can both read a balance of 10, both decide a debit of 7 is affordable, and both write 3 — and the second write overwrites the first, so 14 credits were debited but the balance only fell by 7. Section 6 runs that experiment and shows the numbers.

<a name="chapter-section-6"></a>

## 6. The hard question: why can't you just read, then write?

So far the transaction has looked like ceremony: open it, do the work, commit it. Now the question that justifies all of it. Why not read the balance, check it in Python, and write the new balance — three simple statements, no transaction?

Because between your read and your write, another writer can act. Run the experiment yourself, with two connections in autocommit mode so that no lock is held between statements:

```python
# Connection A reads 10. Connection B reads 10. Both see the same balance.
# A writes 3 and records op a. B writes 3 (from its stale read) and records op b.
# Measured result: final balance 3, operations rows 2.
```

Both debits "succeeded". The operations table proves it: two rows, `a` for 7 and `b` for 7, a total of 14 debited from an opening balance of 10. The correct final balance would be $10 - 7 - 7 = -4$, which the `CHECK(balance >= 0)` constraint would have rejected — but the constraint never saw $-4$, because neither writer ever computed it.

Each writer computed $10 - 7 = 3$ from its own stale read. The balance fell by 7 while 14 was debited. Seven credits vanished, and the database cannot tell you which debit they belonged to. That is a lost update, measured, not theorized.

Now run the same two debits through the guarded function, on a file database with two connections:

```python
debit(c1, "a", 7)  # True, in 0.001 s
debit(c2, "b", 7)  # False: B waited for A's lock, then saw balance 3
# Measured result: final balance 3, operations rows 1.
```

The second debit returns `False` instead of silently overwriting the first. The `BEGIN IMMEDIATE` made the second writer wait for the first writer's lock, and the conditional update then evaluated `balance >= 7` against the new balance of 3, not the stale 10. The lock serialized the writers; the condition decided on fresh state. Both parts were necessary: the lock without the condition would still let the second writer deduct from 3, and the condition without the lock would still let it read 10 first.

![Two writers both read 10 and both write 3; behind one lock, B sees 3 and stops](../../docs/diagrams/textbook/39-lost-update.svg)

**Figure 39.4.** Without a lock both writers read 10 and both write 3, losing one debit; behind one lock, B waits, sees 3, and stops.

The waiting itself is measurable. With the second connection's timeout set to 0.05 seconds, its `BEGIN IMMEDIATE` fails after 0.051 seconds with `OperationalError: database is locked`. That is the cost of serialization made visible: a writer that cannot get the lock within its timeout fails loudly instead of waiting forever.

The default timeout in Python's `sqlite3` module is 5.0 seconds, which is why the guarded experiment above completed without error — the second writer simply waited a millisecond for the first to finish. A timeout is a budget, not a guarantee: set it too short and legitimate writers fail; set it too long and a stuck writer blocks everyone behind it.

There is a second lesson hidden in the failed experiment. An earlier attempt at the same interleaving, with both connections inside explicit deferred transactions, did not produce a lost update at all: it produced a lock timeout. The first connection's `UPDATE` took a write lock, and the first connection's commit blocked for the full 5-second timeout waiting for the second connection's read lock to release — a deadlock in miniature, resolved only by the timeout.

SQLite's single-writer design means the naive pattern fails in different ways depending on exactly how you interleave it: sometimes a lost update, sometimes a lock timeout. **That unpredictability is itself the argument for the transaction.** The guarded code has one behavior in all interleavings: one writer wins, the other sees fresh state.

> **Key idea.** A read-then-write outside a guarded transaction is a race, not a check. The check must happen where the write happens — inside the database, inside the lock — or it checks nothing at all. No amount of careful ordering in your code fixes a gap the database cannot see.

A production database with MVCC changes the shape of this problem without removing it. Under snapshot isolation, the second writer reads a snapshot, not the latest balance, and its update can still conflict — but instead of blocking on a lock, it fails with a serialization error that the caller must retry. The mechanism differs; the discipline is the same: the condition is evaluated by the database, and the caller handles the conflict.

<a name="chapter-section-7"></a>

## 7. From code to a state machine

Up to now we have talked about the debit as code. It is useful to step back and describe it as a state machine, because the state machine makes the design's promises explicit — and explicit promises can be tested.

Represent the state as $(B, O, T)$, where $B$ is the balance, $O$ is the set of recorded operations with their amounts, and $T$ is the transaction state: idle, in-transaction, or failed. Here $B$ is a nonnegative integer, $O$ is a set of pairs $(\text{id}, \text{amount})$, and $T$ is one of three values describing whether a transaction is open.

A state machine describes categories of state and the transitions allowed between them. The debit has a small set of transitions, and every path in the code maps to exactly one of them:

| Event | Transition | Invariant |
|---|---|---|
| Valid new debit, sufficient balance | IDLE → COMMITTED | $B_0 - B = \sum O$ |
| Replay of a recorded ID, same amount | IDLE → COMMITTED | $B$ and $O$ unchanged |
| Conflicting replay | IDLE → FAILED | $B$ and $O$ unchanged |
| Insufficient balance | IDLE → ROLLED BACK | $B$ and $O$ unchanged |
| Failure after the update | IN-TRANSACTION → ROLLED BACK | $B$ and $O$ restored |

Read the invariant column as a list of promises. Each one is a property you can write a test for. " $B$ and $O$ unchanged" is a test: call the debit, then check that the balance and the row count are exactly what they were. " $B$ and $O$ restored" is a test: install the failing trigger, call the debit, then check that the balance is back to 8. The state machine turns good intentions into checkable facts.

The invariant in the first row deserves its own name, because it is the accounting equation of this chapter:

$$B_0 - B = \sum_{(id, a) \in O} a$$

Here $B_0$ is the opening balance, $B$ is the current balance, $O$ is the set of recorded operations, and $a$ is the amount of one recorded operation; the sum runs over every operation in $O$. In words: the money that left the account equals the money the records say left the account. Section 8 proves it holds after every call.

Production needs a few more states than this chapter's debit. A transaction can be BLOCKED, waiting for a lock held by another writer, and the caller must decide how long to wait — the timeout from Section 6. A transaction can be ABORTED by a serialization conflict, which under MVCC means "retry with fresh state", not "give up".

And the crash-between-commit-and-acknowledgment case from Section 5 needs an UNKNOWN state: it says "the commit may or may not have happened." The correct response to UNKNOWN is to query by the idempotency key — ask the database what it recorded — and never to blindly debit again.

> **Common mistake.** Treating the operations table as a log you can append to freely. It is not a log; it is the other half of the accounting equation. Every row must correspond to a deduction, and every deduction must correspond to a row. An operation recorded without a deduction inflates the books; a deduction without a record deflates them. The invariant in the table above is the test that catches both.

<a name="chapter-section-8"></a>

## 8. The mathematics of the invariant

Everything so far has been about one debit. Now step back and prove the invariant, because the proof shows where the guarantees come from — and where they stop.

Start with the conditional update. It changes the balance only when the balance is sufficient, and it reports exactly what it did:

$$B' = \begin{cases} B - a & \text{if } B \geq a \\ B & \text{if } B < a \end{cases}$$

Here $B$ is the balance before the update, $B'$ is the balance after it, and $a$ is the requested amount. The row count $r$ is 1 in the first case and 0 in the second, so $r = 1$ if and only if $B \geq a$. The code branches on $r$, not on a value it read earlier, which is why the decision cannot go stale.

Next, the opening balance bounds how many debits of a fixed size can succeed. With $B_0 = 10$ and $a = 7$, the number of successful debits is $\lfloor B_0 / a \rfloor = \lfloor 10 / 7 \rfloor = 1$. Here $\lfloor x \rfloor$ is the floor function, the largest integer less than or equal to $x$, and $B_0 / a = 10 / 7 \approx 1.43$, so the floor is 1.

Exactly one debit of 7 can succeed from a balance of 10; the second must fail. That is arithmetic, not policy: the database enforces it through the row count, and no ordering of calls can change it.

Now the invariant. Claim: after every completed call to `debit`, the accounting equation holds:

$$B_0 - B = \sum_{(id, a) \in O} a$$

Here $B_0$ is the opening balance, $B$ is the current balance, $O$ is the set of recorded operations, and the sum adds the amount $a$ of every recorded operation. Prove it by induction over the calls. Before any call, $B = B_0$ and $O$ is empty, so both sides are 0. Assume the equation holds before a call, and check each outcome:

- **New debit succeeds.** The balance falls by $a$, so $B_0 - B$ grows by $a$; the operation is recorded, so the sum also grows by $a$. Both sides grow equally, and the equation still holds.
- **Replay, same amount.** Neither the balance nor the records change, so both sides are unchanged, and the equation still holds.
- **Conflict, insufficient balance, or invalid input.** The transaction rolls back or never opens, so neither side changes, and the equation still holds.
- **Failure after the update.** The rollback restores both the balance and the records to their pre-call values, so both sides return to their previous values, and the equation still holds.

Every path preserves the equation, so it holds after any sequence of calls. That is the proof, and it is short because the transaction does the hard work: the rollback is what makes the failure case preserve the invariant, and the row count is what makes the success case exact.

Two consequences follow that are worth stating plainly. First, the invariant lets you audit the wallet without trusting the code: read the balance, read the operations table, and check the equation. If it fails, something wrote outside the transaction. Second, the invariant is about the database, not about the world.

It says the books balance. It does not say the external effect the debit was paying for actually happened. A debit of 7 with a perfect invariant and a payment that never left the building is still a failure — just a failure this chapter's mechanism cannot see. That is why Lesson 28 pairs the transaction with an outbox.

![Balance scale: opening balance minus current balance equals the sum of recorded operations](../../docs/diagrams/textbook/39-balance-scale.svg)

**Figure 39.5.** After every call, opening balance minus current balance equals the sum of recorded operations; the scale stays level.

The lost-update experiment from Section 6 is the counterexample that shows what the invariant looks like when it breaks. Two naive debits of 7 from 10 left a final balance of 3 with two recorded operations: $B_0 - B = 10 - 3 = 7$, but $\sum O = 7 + 7 = 14$.

The equation fails by 7 — exactly one vanished debit. The gap between the two sides is the size of the corruption, and it is measurable from the database alone, without knowing anything about the interleaving that caused it.

<a name="chapter-section-9"></a>

## 9. The cost of doing it safely

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what safety costs, and where that cost is paid.

First, the cost of the debit itself. Measured on an in-memory SQLite database, 1,000 debits of 1 credit from a balance of 100,000 took 0.013 seconds in total — about 0.013 milliseconds per debit — and the second 1,000 took 0.014 seconds. The final balance was 99,000 after the first batch, exactly $100{,}000 - 1{,}000$, with 1,000 recorded operations.

The per-debit cost is dominated by the transaction machinery — the lock, the journal entry, the commit — not by the arithmetic, which is one subtraction. On a file database with disk journaling the numbers would be larger, and on a network database larger still; the in-memory figure is a floor, not a promise.

Second, the cost of the lock. `BEGIN IMMEDIATE` serializes writers: while one transaction is open, every other writer waits. The wait is bounded by the connection timeout — 5.0 seconds by default in Python's `sqlite3` module — and a writer that cannot get the lock in time fails with `OperationalError: database is locked`, measured at 0.051 seconds with a timeout of 0.05 seconds.

That failure is honest, but it is still a failure the caller must handle, usually by retrying with backoff. Throughput under contention is therefore capped by how long each transaction holds the lock, not by how fast the CPU is. A debit that holds the lock for a millisecond can sustain roughly a thousand writers a second in the best case; a debit that holds it for a second — because it does slow work inside the transaction — sustains one.

Third, the cost of the idempotency check. The replay path is one indexed lookup on the operations table's primary key, which is $O(\log n)$ in the number of recorded operations, where $n$ is the row count and $O(\log n)$ means the cost grows with the logarithm of $n$. For a wallet with a million recorded operations, that is about 20 comparisons — negligible next to the transaction itself. The check is cheap because the key is the primary key.

The fix for lock contention is not to drop the transaction. It is to hold the lock for less time: do the slow work — the model call, the network request, the user prompt — outside the transaction, and open the transaction only for the balance check and the record. That is the same structural answer as every other section in this chapter: do not try harder inside the mechanism. Change what the mechanism has to cover.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-call property, repeated across many calls, becomes a structural property of the system. The invariant holds after every call, so it holds after a million calls. The lock is held for a millisecond per call, so a million calls serialize into a thousand seconds of lock time.

The response is also the same in both cases: keep the transaction short, keep the check inside it, and let the database enforce what your code cannot.

<a name="chapter-section-10"></a>

## 10. Three ways to move money

Three approaches sit on the same spectrum, and choosing between them is easier once you have seen the guarded debit working. They differ in one thing: where the decision about affordability is made.

A **naive read-then-write** reads the balance into the application, checks it there, and writes the new balance back. It is simple, it is the method the other two are built from, and it is wrong under concurrency: Section 6 measured two debits of 7 from 10 leaving a balance of 3 with 14 recorded as debited.

Use it to understand the idea. Do not use it to move money, ever, in any system where two writers can exist — and in a system with retries, two writers always exist, because a retry is a second writer.

A **guarded transaction**, this chapter's method, opens with `BEGIN IMMEDIATE`, checks the operation ID, and applies a conditional update whose row count is the verdict. It is the practical version: the decision is made by the database, inside the lock, and the idempotency key makes retries safe. Its weakness is the one Section 9 measured: writers serialize on the lock, and a slow transaction blocks everyone behind it. It is also local: it covers one database, not a database plus an external payment.

**Optimistic concurrency** reads a version number with the balance, and updates only if the version is unchanged: `UPDATE account SET balance = balance - 7, version = version + 1 WHERE id = 1 AND version = 3`. If another writer changed the version first, the update matches zero rows and the caller retries with fresh state.

It is the method MVCC databases prefer, because readers never block writers. Its weakness is the retry: under heavy contention most attempts fail and retry, and a retry loop without a bound is a livelock with extra steps. Optimistic concurrency trades lock waiting for retry work, and the trade is only good when conflicts are rare.

These three compose in history, not in code: the naive version is the bug the other two fix, the guarded transaction is the fix for a single writer at a time, and optimistic concurrency is the fix for many writers on a database that supports it. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with the guarded transaction and a conditional update. If lock contention becomes the bottleneck, move to optimistic concurrency with a bounded retry. Never go back to a read-then-write, however tempting the simplicity looks — the lost update in Section 6 is what that simplicity costs.

The common failure is the reverse: keeping the naive version because "there is only one writer", and discovering the second writer the day a retry, a cron job, or a second replica arrives. There is always a second writer eventually. Design for it from the start.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "A transaction makes concurrent writes safe."** No. A transaction makes *your own* writes atomic. Concurrent safety comes from the lock and the conditional update inside it. A transaction full of read-then-write statements is still a race — it is just a race that fails atomically.

> **Misunderstanding 2 — "Atomicity means the balance can never go negative."** No. Atomicity means the changes commit together. The nonnegative balance comes from the `WHERE balance >= ?` condition and the `CHECK(balance >= 0)` constraint. A transaction that deducts without checking can atomically commit a negative balance.

> **Misunderstanding 3 — "A retry is safe because the transaction rolls back on failure."** No. A rollback undoes a failed attempt; it does nothing for an attempt that succeeded and whose answer was lost. Retry safety comes from the idempotency key, not from the transaction. Without the recorded operation ID, a retried debit charges twice.

> **Misunderstanding 4 — "SQLite's single writer means I don't need BEGIN IMMEDIATE."** No. A single writer means only one writer holds the lock at a time; it does not stop two writers from reading the same balance before either writes. The deferred `BEGIN` lets both read 10, and the second writer's stale write is the lost update. `IMMEDIATE` is what makes the second writer wait before reading.

> **Misunderstanding 5 — "If the books balance, the payment went through."** No. The invariant says the database is consistent. It says nothing about the external world. A perfectly balanced ledger and a payment that never left the building are entirely compatible. The transaction covers the database; the outbox covers the rest.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a transaction by hand before trusting it.

### Q1 · Beginner: trace four calls

**Question.** The balance starts at 10 and the operations table is empty. Trace `debit(db, "a", 7)`, `debit(db, "a", 7)`, `debit(db, "a", 8)`, and `debit(db, "b", 4)`. Give the result, the balance, and the row count after each call.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The first call deducts 7, leaving 3, and records one row. The second call finds `a` recorded with amount 7, matching the request, so it returns `True` without changing anything. The third call finds `a` recorded with 7 but is asked for 8, so it raises `ValueError("conflicting operation")`. The fourth call tries a new ID for 4, but the balance is 3, so the conditional update matches zero rows and it returns `False` without recording `b`.

**Answer.** `True`, balance 3, 1 row; `True`, balance 3, 1 row; `ValueError`, balance 3, 1 row; `False`, balance 3, 1 row.

**What this teaches.** The return value has three meanings — success, insufficient funds, and invalid request — and the row count only grows on a genuinely new debit. If you expected the replay to deduct again, re-read the idempotency check; if you expected `b` to be recorded, re-read the rollback on row count 0.

</details>

### Q2 · Calculation: how many debits fit?

**Question.** The balance is 10. How many debits of 7 can succeed, and how many debits of 3? What is the final balance in each case, and what does the invariant say?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The number of successful debits of amount $a$ from an opening balance $B_0$ is $\lfloor B_0 / a \rfloor$, where $\lfloor x \rfloor$ is the floor function and $B_0 / a$ is the opening balance divided by the amount. For $a = 7$: $\lfloor 10 / 7 \rfloor = \lfloor 1.43 \rfloor = 1$.

One debit succeeds, leaving $10 - 7 = 3$, and a second returns `False`. For $a = 3$: $\lfloor 10 / 3 \rfloor = \lfloor 3.33 \rfloor = 3$. Three debits succeed, leaving $10 - 9 = 1$, and a fourth returns `False`. Check the invariant in the second case: $B_0 - B = 10 - 1 = 9$, and the recorded amounts sum to $3 + 3 + 3 = 9$. Both sides agree.

**Answer.** One debit of 7, final balance 3; three debits of 3, final balance 1; the invariant holds in both cases.

**What this teaches.** The database enforces the count through the row count, not through any counter in your code. If you thought two debits of 7 could succeed, check the conditional update: the second sees a balance of 3, and $3 \geq 7$ is false.

</details>

### Q3 · Coding: implement and test the failure exits

**Question.** Implement `debit(db, op, amount)` and add tests for a conflicting retry, an insufficient balance, and a rollback after a failed insert.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): validate the inputs, open with `BEGIN IMMEDIATE`, check the operation ID, apply the conditional update, record the operation, and commit — rolling back on any failure. The tests in [test_lab.py](test_lab.py) check the conflict (`debit(db, "a", 3)` after `debit(db, "a", 2)` must raise `ValueError`), the insufficient balance (`debit(db, "b", 4)` after the balance falls to 3 must return `False` with 1 row recorded), and the rollback (a trigger that fails inserts makes `debit(db, "c", 1)` raise, and the balance stays at 8). Add a test of your own for the guard clause:

```python
def test_rejects_bool_amount(self):
    with self.assertRaises(ValueError):
        debit(self.db, "x", True)
```

Trace it: `type(True) is not int` is `True`, so the guard raises before any SQL runs, and the balance and the operations table are untouched.

**What this teaches.** Negative tests — tests that something *must* fail — are how you prove the guards work. A test suite that only checks successful debits cannot catch an implementation that silently accepts a boolean amount or records a failed debit.

</details>

### Q4 · Intermediate: the lost update, measured

**Question.** Two connections each read a balance of 10 and each deduct 7 with a plain read-then-write. What is the final balance, how many operations are recorded, and by how much does the invariant fail? What does the guarded version return instead?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Each writer computes $10 - 7 = 3$ from its own stale read and writes 3. The measured result: the final balance is 3 and 2 operations are recorded. The invariant says $B_0 - B = 10 - 3 = 7$ should equal the recorded sum $7 + 7 = 14$.

It fails by $14 - 7 = 7$ — exactly one vanished debit. The guarded version serializes the writers: the first returns `True` and the second returns `False`, leaving a balance of 3 and 1 recorded operation, and the invariant holds: $10 - 3 = 7 = 7$.

**Answer.** Final balance 3, 2 operations recorded, invariant fails by 7; the guarded version returns `True` then `False`, with 1 operation recorded.

**What this teaches.** The gap between the two sides of the invariant is the size of the corruption, and it is measurable from the database alone. If you expected the `CHECK(balance >= 0)` constraint to catch it, note that neither writer ever computed $-4$: the constraint checks stored values, not the arithmetic the writers should have done.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that the guarded transaction actually prevents lost updates, rather than merely changing the numbers?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a file database with a balance of 10 and two connections. Run two interleavings: the naive read-then-write from Section 6, and the guarded `debit` from Section 4, with the same operation IDs and amounts. After each run, record the final balance, the recorded operation count, and the two sides of the invariant.

Then add a third writer and a failing-insert trigger, and repeat. The guarded run should show the invariant holding in every case — balance 3 with 1 operation for the two-writer case — while the naive run shows the invariant failing by 7. Report the lock timeout behavior too: with a timeout of 0.05 seconds, the second writer's `BEGIN IMMEDIATE` fails after about 0.051 seconds with `OperationalError: database is locked`, and the balance is unchanged after the rollback.

If the guarded run ever shows a broken invariant, say so in the report rather than assuming the textbook is right.

**Limits.** An in-memory and single-file SQLite experiment establishes mechanism behavior, not production performance. It has one writer at a time by design, no network latency, no MVCC serialization errors, and no external payment to reconcile. A real deployment adds all four, and any of them can dominate the effect of the transaction. State these limits in the report, alongside the results, and do not present single-file numbers as evidence about a distributed ledger.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A transaction turns several changes into one commit or one rollback, so a debit and its record can never half-happen. The idempotency key makes retries safe, and binding it to the amount turns a conflicting retry into a loud error instead of a silent lie. The conditional update lets the database decide affordability, and its row count is the verdict — a check in Python is a race, not a check.

The accounting invariant, opening balance minus current balance equals the sum of recorded amounts, holds after every call, and its failure measures the exact size of a corruption. Safety costs a lock, and the lock serializes writers, so keep transactions short and do the slow work outside them. And the books balancing says nothing about the outside world — the transaction covers the database, and the outbox covers the rest.

**Self-check.** Can you explain the inputs, the state, the outputs, and the termination conditions without naming a database product? Can you trace the four calls in Section 3 by hand and say why the third raises and the fourth returns `False`? Can you write a new assertion, add it to the tests, and show it failing on an incorrect implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 39-sql-transactions --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into isolation anomalies and a layered research experiment. Lesson 40 turns the single transaction into a replayable history — the point where one atomic change becomes a durable record of everything that happened.
