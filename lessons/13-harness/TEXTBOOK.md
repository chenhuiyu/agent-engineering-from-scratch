# Harness engineering: what happens if the agent crashes halfway?

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 01–12, especially the agent loop (Lesson 06) and multi-agent systems (Lesson 12)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-10)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working idempotent operation and a concrete sense of what a checkpoint can and cannot prove. Second pass: Sections 5–8, then run the research experiment in [research.py](research.py) and change one variable at a time. The mathematics in Section 6 is the reason the engineering in Sections 4 and 7 exists. Read them in that order and the formulas will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. The payment that may have happened twice](#chapter-section-1)
- [2. Six words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building idempotent apply](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. The research experiment: one key, two outcomes](#chapter-section-5)
- [6. The mathematics of the ambiguous window](#chapter-section-6)
- [7. The outbox pattern: moving the uncertainty somewhere manageable](#chapter-section-7)
- [8. Everything that can go wrong](#chapter-section-8)
- [9. Five misunderstandings](#chapter-section-9)

**Practice and mastery**

- [10. Worked exercises with full solutions](#chapter-section-10)
- [11. Summary and next step](#chapter-section-11)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. The payment that may have happened twice

A points award commits but its reply is lost. How can a retry avoid granting points twice?

![Three-panel example: First commit — op7: +5 → balance 5 — Record the operation and balance together. / Retry the same request — op7: +5 → balance stays 5 — Find the prior record; don't credit again. / Same ID, different request — op7: +8 → conflict — An operation ID can't change its amount.](../../docs/diagrams/textbook/13-mobile-example.svg)
**Figure 13.1.** An operation ID can't change its amount.

Imagine you order a concert ticket. You press pay. The screen freezes. The browser crashes before it shows any confirmation. Did the payment go through?

You do not know. That is the whole problem, and it is not a rare edge case — it is the normal condition of every system that talks to something outside itself. The payment service may have charged you and then failed to answer. It may have failed before charging you. It may have charged you twice if you press pay again. Three possibilities, one crashed browser, and no way to tell them apart from where you are sitting.

The naive fix is to press pay again. If the first payment failed before charging you, the retry fixes everything. If the first payment succeeded and only the answer was lost, the retry charges you twice. The retry is a bet, and the stakes are real money.

The engineering fix is to make the retry safe before it is ever needed. Give the operation a stable identity — an idempotency key — and make the service remember it. The first attempt executes the charge and stores the receipt under that key. The retry carries the same key, the service finds the stored receipt, and returns it without charging again.

One charge, two attempts, one receipt. That is idempotency, and it is the difference between a system that survives a crash and a system that charges twice and apologizes later.

> **Key idea.** A crash does not create the problem; it reveals it. The problem is that an operation has two separate moments — the effect happening, and the caller learning that it happened — and a crash can land between them. Everything in this chapter is about that gap: how to shrink it, how to survive it, and how to answer honestly when you are standing inside it.

That gap is the whole chapter. Everything else is the engineering that makes it survivable: how checkpoints record progress, how idempotency keys make retries safe, how the outbox pattern moves the uncertainty to a place where it can be managed, and what to do when the remote system offers no help at all.

<a name="chapter-section-2"></a>

## 2. Six words that do all the work

Before any code, there are a few words to learn properly, because the rest of the chapter keeps using them in precise ways.

### harness

A harness is everything around the model that makes an agent a system rather than a demo: tool execution, permissions, budgets, context management, state, logging, and recovery. The loop from Lesson 06 is the engine. The harness is the vehicle around it.

### checkpoint

A checkpoint is a durable record of progress: what has been decided, what has been done, and what remains. A checkpoint is written to storage that survives a crash, so that a restarted run can resume instead of starting over.

### idempotency key

An idempotency key is a stable identifier for one intended operation — not a random retry number, but the identity of the operation itself. Repeating the operation with the same key must not repeat its effect. Repeating it with a different key is a different operation, and the system will treat it as one.

### receipt

A receipt is the durable record that an effect happened, stored at the boundary where the effect was applied. A receipt is what a retry returns instead of re-applying the effect, and what reconciliation queries when the outcome is uncertain.

### outbox

An outbox is a table, written in the same transaction as the business change, that records the intent to perform an external action — send a message, call a service, publish an event. A separate worker reads the outbox and delivers each entry. The outbox makes "the business change and the intent to tell someone about it" atomic, which is the closest a local system can get to atomicity with the outside world.

### unknown effect

An unknown effect is the state of an operation whose outcome cannot be determined: the effect may or may not have happened, and there is no receipt and no query that can settle it. It is the most honest state in the system, and the correct response to it is reconciliation — ask what actually happened — never a blind retry.

Notice what is missing from these definitions. There is no promise of exactly-once execution. That promise is the central misunderstanding of this chapter, and it is worth killing early: a local checkpoint cannot make a remote side effect happen exactly once. Exactly-once execution of an external effect requires the external system to deduplicate or to answer a reconciliation query. Without one of those, the honest answer is "unknown", and any system that claims otherwise is hiding the gap rather than closing it.

One more distinction, because it prevents a confusion that shows up in every later chapter: a **checkpoint** records local progress; a **receipt** records an external effect. A checkpoint that says "done" proves the local run finished its bookkeeping. It proves nothing about the remote system. Confusing the two is how a system reports success for a payment it never confirmed.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a single operation go through the whole harness. A client wants to add 10 points to a balance, under operation key k. The harness persists its intent, executes the effect, stores the receipt, and acknowledges completion. Here is the whole run:

![External effect count](../../docs/diagrams/textbook/13-concept.svg)

**Figure 13.2.** A local checkpoint cannot prove the external effect occurred. Intent is persisted before the call; the receipt is stored before the acknowledgment.

Walk through it slowly, because every later section refers back to this sequence.

**Step 1 — persist intent k.** Before anything external happens, the harness writes down what it intends to do: operation k, add 10 points. The intent is durable — on disk, in a transaction — before the call goes out. If the process crashes now, the restart finds the intent and knows the operation was attempted, even though nothing happened yet.

**Step 2 — execute effect k.** The harness calls the service with key k. The service applies the effect — the balance grows by 10 — and stores the receipt under k. The effect and the receipt are stored together, atomically, at the service boundary. That atomicity is the service's job, not the caller's: the caller cannot reach inside the service and make two writes atomic.

**Step 3 — store receipt, then acknowledge.** The caller receives the receipt, persists it locally, and only then marks the operation done. The order is load-bearing. The receipt is stored before the acknowledgment, so a crash after the receipt is stored but before the acknowledgment still leaves the receipt on disk. A crash before the receipt is stored leaves the intent on disk and no receipt — which is exactly the ambiguous case, and Section 6 names the window it falls in.

Now consider the three places a crash can land, because the crash point decides everything:

![External effect count](../../docs/diagrams/textbook/13-worked.svg)

**Figure 13.3.** The ambiguous window is between effect and acknowledgment. Stable IDs support service-side deduplication. A crash before the effect is safe; a crash after the acknowledgment is safe; a crash between them is the case that needs a key.

**Before the effect.** The intent is persisted, the service was never called, nothing happened. On restart, the harness retries with the same key k. The service sees a new key, applies the effect once, stores the receipt. One effect, one receipt, correct outcome.

**After the effect, before the acknowledgment.** The service applied the effect and stored the receipt, but the caller crashed before persisting it. The caller's checkpoint says "not done". On restart, the harness retries. With the same key k, the service finds the stored receipt and returns it without applying the effect again.

One effect, correct outcome. With a new key — "k-retry", a fresh random ID, anything different — the service sees a new operation and applies the effect a second time. Two effects, wrong outcome, and the error is silent: both attempts returned success.

**After the acknowledgment.** The receipt is stored and the operation is marked done. On restart, the harness sees "done" and does nothing. One effect, correct outcome. The retry never happens, because there is nothing to retry.

Three things in this run deserve attention.

First, the key must be stable across the retry. The key is the identity of the operation, not the identity of the attempt. A new key on retry is not a harmless fresh start; it is a declaration that this is a different operation, and the service will believe it. Section 5 measures exactly how much that belief costs.

Second, the intent must be persisted before the call, not after. If the intent is only in memory, a crash before the call leaves nothing behind, and the restart cannot even know the operation was attempted. Persisting intent first is what turns "the process died" from a mystery into a recoverable state.

Third, notice what does not happen. The harness never claims the effect happened until it holds the receipt. A checkpoint that says "done" without a receipt is a lie the system tells itself. The honest states are three: not attempted, attempted with a receipt, and attempted without a receipt — and the third one is the unknown effect from Section 2, which must be reconciled, never retried blindly.

<a name="chapter-section-4"></a>

## 4. Building idempotent apply

Here is the complete operation. It is a small function backed by SQLite, and you should read every line of it, because the contract it implements — same key and same arguments, no double apply; same key and different arguments, an error — is the contract the rest of the chapter tests.

```python
def apply(db, op_id, delta):
    with db:
        db.execute("CREATE TABLE IF NOT EXISTS operations(id TEXT PRIMARY KEY, delta INTEGER NOT NULL)")
        db.execute("CREATE TABLE IF NOT EXISTS balance(id INTEGER PRIMARY KEY, points INTEGER NOT NULL)")
        db.execute("INSERT OR IGNORE INTO balance VALUES(1,0)")
        cur = db.execute("INSERT OR IGNORE INTO operations VALUES(?,?)",(op_id,delta))
        if cur.rowcount == 1:
            db.execute("UPDATE balance SET points=points+? WHERE id=1",(delta,))
        else:
            prior = db.execute("SELECT delta FROM operations WHERE id=?",(op_id,)).fetchone()[0]
            if prior != delta: raise ValueError("idempotency conflict")
        return db.execute("SELECT points FROM balance WHERE id=1").fetchone()[0]
```

This is the reference implementation in [solution.py](solution.py), and it is the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`with db:` wraps everything in a single transaction. Either all of it commits or none of it does. That atomicity is the whole mechanism: the record of the operation and the update to the balance commit together, so there is no moment when the balance has moved but the operation is unrecorded, and no moment when the operation is recorded but the balance has not moved.

A crash halfway through leaves the database exactly as it was before the call. Without the transaction, the function would be a race between two writes, and a crash between them would be a corruption.

The two `CREATE TABLE IF NOT EXISTS` statements set up the schema. The `operations` table maps each operation ID to the delta it applied, with the ID as the primary key — the primary key is what makes duplicate detection a lookup rather than a scan, and what makes the database itself reject a second row with the same ID. The `balance` table holds a single row, id 1, with the current points.

`INSERT OR IGNORE INTO balance VALUES(1,0)` initializes the balance to zero if it does not exist yet, and does nothing if it already does. It is idempotent setup: calling it on every invocation is safe, and it removes the need for a separate initialization step that someone might forget.

The load-bearing line is the conditional insert: `cur = db.execute("INSERT OR IGNORE INTO operations VALUES(?,?)", (op_id, delta))`. `INSERT OR IGNORE` attempts to record the operation, and if the ID already exists, it silently does nothing instead of raising. `cur.rowcount` then tells the function which case it is in. If `rowcount == 1`, the operation is new: the insert succeeded, so the function applies the delta to the balance.

If `rowcount == 0`, the operation was seen before: the insert was ignored, and the function must decide whether this is a safe duplicate or a conflict.

That decision is the `else` branch. It reads the previously stored delta for this operation ID and compares it with the delta being requested now. If they match, the call is a duplicate of the same operation, and the function returns the current balance without changing it. If they differ, the same key is being reused for a different operation, and the function raises `ValueError("idempotency conflict")`.

Binding the key to its arguments is what makes the key an identity rather than a label: a key that can mean two different operations means nothing at all.

The final line returns the current balance — the balance after this call, whatever it is. Note carefully what it returns on a duplicate: the current balance, not the balance as it was when the operation first ran. If other operations have run since, the returned number includes them. That is a deliberate, documented property of this lab, and Section 10's Q1 asks you to trace exactly where it matters.

A production receipt replay would store the original result and return that; the lab returns the live balance, which is simpler and sufficient for its contract.

Try it with the worked example from the tests in [test_lab.py](test_lab.py):

```python
apply(db, "a", 3)   # 3 — new operation, balance 0 + 3
apply(db, "a", 3)   # 3 — duplicate, same key and delta, no double apply
apply(db, "b", 2)   # 5 — new operation, balance 3 + 2
apply(db, "a", 9)   # ValueError — same key, different delta: conflict
apply(db, "b", 2)   # 5 — duplicate, still no double apply
```

Trace the conflict carefully, because it is the most important line in the trace. The call `apply(db, "a", 9)` reuses key "a" with a different delta. The function raises before touching the balance, and the balance stays 5. The error is loud and the state is unchanged. A function that silently accepted the new delta would have corrupted the ledger; a function that silently ignored it would have hidden a bug in the caller. Raising is the only honest response.

### What this code is not

This is atomicity for one database, not exactly-once execution across systems. The transaction makes the local record and the local balance commit together. It says nothing about a remote payment, a remote email, or a remote anything: a remote system has its own commit boundary, and no local transaction can reach across it. Demonstrating atomicity for one database is the lab's scope, and mistaking it for distributed exactly-once is the misunderstanding Section 9 exists to kill.

<a name="chapter-section-5"></a>

## 5. The research experiment: one key, two outcomes

The code in [research.py](research.py) asks a sharp question: after a crash, does the retry use the same key or a new one, and what does each choice cost? The setup is a fake service that counts its own effects and stores receipts by key:

```python
class Service:
    def __init__(self):
        self.receipts = {}
        self.effects = 0
    def execute(self, key):
        if key not in self.receipts:
            self.effects += 1
            self.receipts[key] = self.effects
        return self.receipts[key]
```

The service is deliberately simple: `execute` applies the effect only when the key is new, stores the receipt, and returns the stored receipt for a repeated key. That is service-side deduplication in five lines, and it is the mechanism the whole chapter depends on. The trial then models a crash at one of three points — before the effect, after the effect but before the acknowledgment, after the acknowledgment — and a restart that retries under one of two policies: the same key, or a new key. Run it:

```bash
python lessons/13-harness/research.py
```

The results are real runs of the code, not predictions. Read them as a table before looking at the chart.

| Crash point | New key: effects | Same key: effects |
|---|---|---|
| Before effect | 1 | 1 |
| After effect, before ack | 2 | 1 |
| After ack | 1 | 1 |

Every cell also reports `done: true` — the restart always completes the operation. The difference is entirely in how many times the effect was applied.

![External effect count](../../docs/diagrams/textbook/13-quantitative.svg)

**Figure 13.4.** Fake service counts after a crash between effect and acknowledgment; no real payments. A new key on retry applies the effect twice; the same key applies it once.

Three things in this table deserve attention.

First, the two policies agree everywhere except the one cell that matters: a crash after the effect but before the acknowledgment, retried with a new key, applies the effect twice. That is the ambiguous window from Section 3, and it is the only cell where the policies differ — which is exactly why the experiment was designed around it. Five of the six cells are 1; the sixth is 2, and the sixth is the one that charges the customer twice.

Second, the "after ack" row is where both policies agree and the agreement is informative. Once the acknowledgment is stored, no retry happens at all, and the key policy is irrelevant. The experiment needs the "after effect" row to separate the policies, just as Lesson 10's experiment needed the new-session row. A benchmark that only crashes before the effect or after the acknowledgment would conclude the policies are equivalent — and would be wrong in production, where crashes land in the middle.

Third, the numbers are small and deterministic, and that is a strength. Two policies, three crash points, six cells, no randomness, no network. The experiment measures the retry policy, not the luck of a particular run. It also states its own limit plainly: the simulated restart retains the service and the checkpoint as Python objects.

In a real system both must use their own durable storage, and the simulation says nothing about disk flush semantics, concurrent retries, or a service that restarts and loses its receipts. Those are production gaps, and Section 8 names them.

> **Key idea.** The retry policy is a design decision, not a detail. "Generate a fresh ID for each attempt" sounds like hygiene, and it is the default in many retry libraries — and it is exactly wrong for an operation with an external effect. The key must identify the operation, and the operation keeps its key across every attempt, including the ones after a crash. If your retry library generates a new ID per attempt, it is generating duplicate effects.

<a name="chapter-section-6"></a>

## 6. The mathematics of the ambiguous window

The experiment shows the cost of a new key in one cell of one table. The mathematics generalizes it: the ambiguous window is an interval in time, and the number of duplicate effects is determined by how many retries fall inside it.

Name the three moments. Let $t_{\mathrm{effect}}$ be the time the effect is applied at the service, $t_{\mathrm{crash}}$ be the time the caller crashes, and $t_{\mathrm{ack}}$ be the time the caller stores the acknowledgment. The ambiguous window is the crash landing between the effect and the acknowledgment:

$$t_{\mathrm{effect}} < t_{\mathrm{crash}} < t_{\mathrm{ack}}$$

where $t_{\mathrm{effect}}$ is the time the effect was applied, $t_{\mathrm{crash}}$ is the time the caller crashed, and $t_{\mathrm{ack}}$ is the time the caller stored the acknowledgment. If the crash lands before the effect, $t_{\mathrm{crash}} < t_{\mathrm{effect}}$, nothing happened and a retry is safe. If it lands after the acknowledgment, $t_{\mathrm{ack}} < t_{\mathrm{crash}}$, everything is recorded and no retry happens. Only inside the interval is the outcome unknown: the effect happened, the caller does not know it, and the retry decision is a bet.

Under the new-key policy, every retry that follows a crash inside the window applies the effect again. If c is the number of crashes that land inside the window, the total number of effects is

$$\mathrm{effects} = 1 + c$$

where c is the number of crashes landing inside the ambiguous window, 1 is the single intended effect, and $\mathrm{effects}$ is the total number of times the effect was applied. This is a teaching model, not a measurement: it assumes each crash leads to exactly one retry with a new key, and it ignores concurrent retries and partial failures.

But it makes the structure visible. The experiment's table is the case $c = 1$: one crash inside the window, $\mathrm{effects} = 1 + 1 = 2$. Two crashes inside the window, each followed by a new-key retry, give $\mathrm{effects} = 1 + 2 = 3$. The duplicate count grows with the number of crashes, not with the number of attempts: attempts before the effect and after the acknowledgment cost nothing.

Under the same-key policy, the count stays at 1 whatever c is, because the service deduplicates every retry — which is why the policy, not the crash rate, decides the outcome.

![Crash landing between two safe grounds](../../docs/diagrams/textbook/13-crash-gap.svg)

**Figure 13.5.** A crash before the effect is safe and a crash after the acknowledgment is safe; the crash that lands in between leaves the outcome unknown.

There is a second piece of arithmetic in this chapter, quieter than the first, about what checkpoints cost. A checkpoint records the events of a run, and the record grows with the run. If each event takes s bytes on average and the run has E events, the checkpoint size is

$$S = s \cdot E$$

where s is the average size of one event in bytes, E is the number of events in the run, and S is the total checkpoint size in bytes. This is a teaching assumption — it assumes a fixed average event size and one record per event — but it makes the scaling visible: checkpoint size grows linearly with the length of the run.

Take $s = 200$ bytes and $E = 1000$ events: $S = 200 \times 1000 = 200{,}000$ bytes, about 200 KB. A run of a million events costs about 200 MB. The fix is not to stop checkpointing; it is to checkpoint selectively — compact old events, keep summaries instead of full histories, and store the checkpoint where a restart can actually read it. Lesson 26, compaction, and Lesson 27, checkpointing, are the fuller treatments of this trade-off.

> **Common mistake.** Believing a checkpoint proves the effect happened. A checkpoint proves the local run recorded progress. The remote effect is a separate fact, proven only by a receipt or a reconciliation query. A system that treats its own checkpoint as proof of an external effect will report success for operations it never confirmed — and will discover the gap from an angry customer, not from its own logs.

<a name="chapter-section-7"></a>

## 7. The outbox pattern: moving the uncertainty somewhere manageable

The local transaction in Section 4 makes two local writes atomic. It cannot make a local write and a remote call atomic. The outbox pattern is the standard answer to that impossibility, and it works by moving the uncertainty to a place where a worker can manage it instead of a place where a crash can hide it.

The pattern has two parts. First, the business change and the intent to act are written in the same local transaction: the order is recorded and an outbox row is inserted saying "send the confirmation email for order A100", and both commit together or neither does. There is no moment when the order exists but the intent does not, and no moment when the intent exists but the order does not.

Second, a separate worker reads the outbox and delivers each entry: it calls the email service, waits for the result, and marks the entry delivered. If the worker crashes mid-delivery, the entry is still marked undelivered, and the next worker attempt picks it up.

The guarantee changes shape, and the new shape must be stated honestly. The outbox guarantees at-least-once delivery of the intent, not exactly-once delivery of the effect. The worker may deliver twice — it can crash after the email is sent but before the entry is marked delivered — so the consumer needs durable deduplication of its own, exactly as the service in Section 5 does.

The outbox moves the duplicate problem from the producer to the consumer; it does not remove it. What it removes is the lost intent: an order that exists with no record that anyone was supposed to be told.

![Outbox: send twice, arrive once](../../docs/diagrams/textbook/13-outbox-twice.svg)

**Figure 13.6.** The intent is written to the outbox first, then a worker delivers it — a crash after delivery but before the mark means the letter is sent twice and arrives once.

Reconciliation is the other half of the pattern, and it is what you do when the outbox cannot help — when the remote system has no idempotency key and no receipt to return. The rule is simple and strict: do not retry blindly. Query the authoritative source first. Ask the payment service for the status of the operation by its stable identifier.

Ask the ledger whether the entry exists. If the service offers a lookup, the unknown becomes known, and the retry decision becomes safe. If it offers neither a lookup nor deduplication, the operation stays in the unknown state, surfaced to a human or a reconciliation job, and never retried on a guess.

An unknown effect that is surfaced is a problem with an owner. An unknown effect that is retried blindly is a duplicate with no owner.

<a name="chapter-section-8"></a>

## 8. Everything that can go wrong

A harness that works on a fake service meets a messier world in production. The failures fall into a few recognizable kinds, and each one has a different fix.

**A new key on retry.** Covered in Sections 3 and 5. The fix is the stable key: the key identifies the operation, and every attempt — including the ones after a crash — carries the same key. Audit your retry library: if it generates a fresh ID per attempt, it is generating duplicate effects.

**The same key with different arguments.** The lab raises a conflict, and production must do the same. A key that is reused for a different delta, a different amount, or a different recipient is a caller bug, and the service must refuse it loudly rather than applying the new arguments under the old identity. Binding the key to its canonical arguments is what makes the key an identity.

**Check-then-increment without synchronization.** The fake service checks whether the key exists and then increments, as two separate steps. Under concurrency, two callers can both check, both find the key absent, and both increment. The fix is atomicity at the effect boundary: the deduplication record and the effect must commit together, in one transaction or one conditional write. A check followed by a separate write is a race, and races are silent until they are expensive.

**Replay that executes side effects.** A harness that replays a run to reconstruct state must replay from recorded outputs, not re-execute the calls. Replaying a recorded tool result is safe; re-executing a payment is a duplicate. The rule is absolute: never execute a side effect during replay. Store nondeterministic outputs — the tool's actual return values, the timestamps, the random draws — in the checkpoint, and replay from those.

**A crash between the intent and the call.** The intent is persisted, the call never went out, the restart retries with the same key. Safe, and the only cost is a redundant attempt. This is the easy crash, and a harness that handles it but not the ambiguous window is a harness that handles the crash that does not hurt.

**A service with no deduplication and no lookup.** The worst case, and the honest one. The effect may have happened, there is no receipt, and no query can settle it. The correct response is the unknown state from Section 2: surface it, reconcile it by asking the authoritative source through another channel — a ledger, a human, a statement — and never retry blindly. A system that retries anyway is choosing a duplicate over an admission, and that choice should be made by a person, not by a retry loop.

**The checkpoint that cannot be read.** A checkpoint written to local disk is useless if the restart happens on a different machine. A checkpoint written without a flush can be lost even on the same machine. Durable means the data survives the failure it is meant to survive: same-machine restarts need a flush, cross-machine restarts need shared storage, and both need a versioned event schema so that an old checkpoint can be read by new code.

> **Common mistake.** Testing the harness only with crashes you control. Inject failures at every boundary — before the intent, after the intent, before the effect, after the effect, before the acknowledgment, after the acknowledgment — and assert zero duplicate mutations and an explicit unknown state where the outcome cannot be determined. A harness tested only on the easy crashes is a harness that has never been tested.

<a name="chapter-section-9"></a>

## 9. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "A checkpoint makes execution exactly once."** No. A checkpoint records local progress. Exactly-once execution of an external effect requires the external system to deduplicate or to answer a reconciliation query. A local checkpoint alone cannot ensure it, and a system that claims otherwise is hiding the gap.

> **Misunderstanding 2 — "Retrying with a fresh ID is safe."** No. A fresh ID is a declaration that this is a different operation, and the service will believe it. The experiment in Section 5 shows the price: two effects instead of one, in exactly the crash window where retries happen most.

> **Misunderstanding 3 — "If the checkpoint says done, the effect happened."** No. A checkpoint that says "done" proves the local run finished its bookkeeping. The effect is a separate fact, proven only by a receipt or a reconciliation query. The gap between the two is the ambiguous window, and it is where the duplicate lives.

> **Misunderstanding 4 — "Replaying a run is harmless."** No. Replaying from recorded outputs is harmless. Re-executing the calls is not: a replayed payment is a second payment. Never execute a side effect during replay. Store the outputs and replay from those.

> **Misunderstanding 5 — "Unknown means failed, so retry."** No. Unknown means unknown. The effect may have happened, and a blind retry may duplicate it. The correct response is reconciliation — ask the authoritative source what happened — and if no source can answer, surface the unknown state to a human rather than guessing.

<a name="chapter-section-10"></a>

## 10. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a crash by hand before trusting a harness.

### Q1 · Beginner: trace the balance

**Question.** A balance starts at 0. `apply(op1, 10)`, `apply(op1, 10)`, `apply(op2, 5)`, `apply(op1, 20)`. What happens at each step?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The first call is new: operation op1 is recorded and the balance becomes 10. The second call is a duplicate — same key, same delta — so nothing is applied and the balance stays 10. The third call is new: operation op2 is recorded and the balance becomes 15. The fourth call reuses key op1 with a different delta, 20 instead of 10, so the function raises `ValueError("idempotency conflict")` before touching the balance, and the balance stays 15.

**Answer.** Balances 10, 10, 15, then a conflict with the balance unchanged at 15.

**What this teaches.** Two subtleties live in this trace. First, the duplicate returns the current balance, 10, not a stored receipt — and after op2 runs, a duplicate of op1 would return 15, not 10. The lab returns the live balance, not the original result; a production receipt replay would store the original result and return that. Second, the conflict raises without changing state. An error that leaves the state unchanged is a guard; an error that leaves the state half-changed is a corruption.

</details>

### Q2 · Calculation: duplicates and checkpoint size

**Question.** Under the new-key policy, a run suffers two crashes inside the ambiguous window, each followed by a retry with a new key. How many times is the effect applied? And if a checkpoint stores events averaging 200 bytes each, how large is the checkpoint after 1000 events?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Each crash inside the window adds one duplicate effect, so with $c = 2$ crashes the total is $\mathrm{effects} = 1 + c = 1 + 2 = 3$: the intended effect plus two duplicates. For the checkpoint, $S = s \cdot E$ with $s = 200$ bytes and $E = 1000$ events, so $S = 200 \times 1000 = 200{,}000$ bytes, about 200 KB.

**Answer.** The effect is applied 3 times. The checkpoint is about 200 KB.

**What this teaches.** The duplicate count grows with the number of crashes in the window, not with the number of attempts — attempts outside the window cost nothing, which is why the same-key policy holds the count at 1 whatever the crash rate is. And the checkpoint arithmetic is linear: a run of a million events at the same average size costs about 200 MB, which is why long runs compact their checkpoints instead of keeping every event.

</details>

### Q3 · Coding: implement apply and test its edges

**Question.** Implement `apply(db, op_id, delta)` for a SQLite connection: new operations apply once, duplicates with the same delta do not apply twice, and the same ID with a different delta raises `ValueError`.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference is [solution.py](solution.py), and Section 4 traces it line by line. The tests that matter are the ones that prove the three behaviors:

```python
import sqlite3
with sqlite3.connect(":memory:") as db:
    assert apply(db, "a", 3) == 3
    assert apply(db, "a", 3) == 3
    assert apply(db, "b", 2) == 5
    try:
        apply(db, "a", 9)
    except ValueError:
        pass
    else:
        raise AssertionError("expected idempotency conflict")
    assert apply(db, "b", 2) == 5
```

The first two assertions prove the duplicate is a no-op. The third proves a new operation applies. The `try` block proves the conflict raises — and the `else` clause matters: without it, a call that never raises would pass silently. The last assertion proves the conflict left the state unchanged, since the balance is still 5.

**What this teaches.** The `else` on a `try` block turns "nothing happened" into a failure, which is exactly what a negative test must do. And the transaction is the mechanism: without `with db:`, a crash between recording the operation and updating the balance would leave the two out of agreement, and no test on the happy path would catch it.

</details>

### Q4 · Intermediate: crash injection and the outbox

**Question.** Extend the fake service to store request parameters and reject changed arguments for the same key. Then persist intent and receipts in SQLite, run actual process-restart tests, and add a service that cannot deduplicate.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Bind the key to its canonical arguments: store the parameters with the key, and on a repeat with the same key compare the full argument set, raising on any difference. Persist the intent before the external call, in the same transaction as the business change, and persist the receipt before the acknowledgment.

Run real restarts: kill the process after the effect but before the acknowledgment, restart, and assert the effect count is still 1 and the operation completes. For the service that cannot deduplicate, return an explicit unknown after a lost acknowledgment: do not retry, surface the operation for reconciliation, and document the recovery path — query the ledger, check the statement, ask a human.

Test crashes at every boundary in a failure matrix: before intent, after intent, before effect, after effect, before ack, after ack. Assert zero duplicate mutations in every cell where deduplication is supported, and an explicit unknown state in every cell where it is not.

**Limits.** The fake service represents durable state as retained objects, not actual disk and flush semantics. A real test needs a real database, real process kills, and a service whose receipts survive its own restart. The simulation proves the policy; the process test proves the persistence.

</details>

### Q5 · Expert: design a harness evaluation

**Question.** How would you establish that a harness is better than a naive retry loop?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a task suite that covers immediate success, multi-step work, malformed proposals, slow polling, permanently pending jobs, and tool exceptions. For each task, record the expected environment state, the allowed tools, and the budgets. Run the naive retry loop and the idempotent harness against the same models, the same tools, and the same budgets, with crash injection at every boundary.

Report state success — whether the environment actually reached the required state — the duplicate-effect rate, the false-stop rate, mean tool calls, deadline behavior, and unauthorized effects. For stochastic models, use paired tasks and record model versions and seeds, so that the comparison measures the harness rather than the luck of a particular sample.

Prefer a simple workflow when it is sufficient. Enable bounded dynamic decisions when the task requires them. Pause for reconciliation after uncertain effects.

**Limits.** Fake environments establish mechanism behavior, not live-model quality. A harness that is perfect on deterministic fixtures can still fail on a real service with variable latency and ambiguous errors. Production requires concurrency, recovery, and online evaluation against service-level objectives — none of which a frozen suite can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-11"></a>

## 11. Summary and next step

The chapter in six sentences.

A crash does not create the problem; it reveals the gap between an effect happening and the caller learning that it happened, and a crash inside that gap leaves the outcome unknown. The fix is a stable idempotency key: the key identifies the operation, every attempt carries the same key, and the service deduplicates on it — the experiment proves it, with a new key applying the effect twice and the same key applying it once.

A checkpoint records local progress and proves nothing about the remote system; only a receipt, or a reconciliation query, proves the effect. The ambiguous window is the interval $t_{\mathrm{effect}} < t_{\mathrm{crash}} < t_{\mathrm{ack}}$, and under a new-key policy the duplicate count grows with the number of crashes inside it, $\mathrm{effects} = 1 + c$.

The outbox makes the business change and the intent atomic, and moves the duplicate problem to the consumer, where durable deduplication handles it — it removes lost intents, not duplicates. And when the remote system offers neither deduplication nor a lookup, the honest answer is the unknown state, surfaced for reconciliation, never retried blindly.

**Self-check.** Can you explain, without naming a framework, why a retry with a new key charges twice and a retry with the same key does not? Can you trace the research experiment and say which cell separates the two policies, and why the "after ack" row cannot separate them? Can you write a test that kills a process after the effect but before the acknowledgment, restarts it, and asserts the effect count is still 1?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 13-harness --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into ambiguous effects and durable execution. Lesson 14 turns from surviving crashes to measuring whether the agent is any good — the point where the harness stops being about recovery and starts being about evidence.
