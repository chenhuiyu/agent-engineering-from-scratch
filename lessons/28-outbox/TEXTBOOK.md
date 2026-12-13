# The transactional outbox: one transaction, two promises kept

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** L4 · **Suggested time:** 60–120 min with the exercises · **Prerequisites:** Lessons 13 and 27, especially harness state (Lesson 13) and checkpoints (Lesson 27)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a consumer that applies each event exactly once, and a concrete sense of what a crash in the middle can and cannot break. Second pass: Sections 5–9, then build the relay-and-crash extension from the deep dive and change one failure point at a time.

The mathematics in Sections 6 and 8 is the reason the engineering in Sections 4 and 5 exists. Read them in that order and the deduplication table will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A refund that was paid twice](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the consumer](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: can you promise exactly-once?](#chapter-section-6)
- [7. From code to a state machine](#chapter-section-7)
- [8. The mathematics of a stalled relay](#chapter-section-8)
- [9. The cost of remembering every event](#chapter-section-9)
- [10. Outbox, dual write, two-phase commit, saga](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A refund that was paid twice

Event e1 adds three units and is delivered twice. Event e2 adds three once. What breaks if you deduplicate by number of units?

![Three-panel example: First delivery — e1: add 3 units — Stock goes from 0 to 3 / Redelivery — e1: stock stays at 3 — The same event cannot post twice / Different event — e2: add 3 units — Same amount, different ID: stock is 6](../../docs/diagrams/textbook/28-mobile-example.svg)
**Figure 28.1.** Same amount, different ID: stock is 6.

Imagine you run a small online shop. A customer returns a faulty headset, and your agent refunds S\$10 to her wallet. Two things must happen: the wallet balance must go up by S\$10, and a message must go out saying the refund happened, so the notification service can email her. Both, or the customer is confused. Neither is an option either, because then nothing happened at all. But exactly one of them is the worst outcome of all.

Here is how the worst outcome happens. The code updates the balance in the database, commits, and then publishes the message to the broker. Between the commit and the publish, the process crashes. The balance is up S\$10, the message never went out, and nobody knows the refund happened. The database and the broker have diverged, and no retry of the publish can fix it, because the code that knew about the refund is gone.

So a careful engineer reverses the order: publish first, then update the balance. Now the crash happens between the publish and the commit. The message went out, the balance never moved, and the notification service tells the customer about money she does not have. The divergence is the same, only the direction flipped.

The problem is not the order. The problem is that two writes to two different systems cannot be atomic together. There is no transaction that spans your database and your message broker. Any sequence of two writes has a gap between them, and a crash can land in that gap. This chapter is about closing the gap — not by making the two writes atomic, which is impossible, but by turning them into one write plus a retry loop that is safe to repeat.

> **Key idea.** Write the business change and the intent to publish in one local transaction, then let a relay deliver the message, retrying as often as needed. Delivery becomes at-least-once, and the consumer makes it effectively-once by deduplicating. If you remember one sentence from this chapter, remember that one.

That is the whole idea. The rest of this chapter is the engineering that makes it safe: how the relay retries, how the consumer deduplicates, how a crash at each point is handled, and where the guarantees stop.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any broker, any pattern name, or any code, there are five words. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later section will feel mysterious.

### transaction

A transaction is a group of database writes that commit together or not at all. Either every write in the group becomes visible, or none of them does. There is no middle state where half the group is visible.

### outbox

An outbox is a table in the same database as the business data, holding one row per message that still needs to be published. The business change and the outbox row are written in the same transaction, so they commit together or not at all.

### relay

A relay is a worker that reads pending rows from the outbox, publishes each one to the broker, and marks the row delivered. It retries rows that are still pending, and it may crash at any point in that cycle.

### idempotency

An operation is idempotent when applying it twice has the same effect as applying it once. A deduplicating consumer is idempotent: the second delivery of the same event changes nothing.

### delivery semantics

Delivery semantics describe how many times a message can arrive. At-most-once means it may arrive zero or one times, and may be lost. At-least-once means it arrives one or more times, and may be duplicated. Exactly-once means it arrives once and is applied once — and across two systems, that last one is a claim that needs proof, not a default.

Notice what is missing from these definitions. There is no mention of a particular broker, a particular database, or a particular framework. That is deliberate. The outbox is a transaction idea, not a vendor idea. You can understand all of it with SQLite and a Python function, no broker, no cluster, no account. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: the outbox guarantees that the business change and the *intent to publish* are atomic. It does not guarantee that the message is published exactly once, or that the consumer applies it exactly once. Those are separate guarantees, built by separate mechanisms — the relay's retries and the consumer's deduplication table — and Section 6 proves exactly what each one buys.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a single refund go through the whole path. A relay delivers event `e1`, a credit of S\$10, to a consumer whose balance starts at S\$0. Then the relay crashes before marking the row delivered, and delivers `e1` again. Then it delivers a second event, `e2`, a credit of S\$5. Here is the whole run, measured by running the reference code:

![Postman delivers the same envelope twice; the piggy bank credits it once](../../docs/diagrams/textbook/28-postman.svg)

**Figure 28.2.** The same envelope e1 is delivered twice but credited once (+10, then nothing); e2 credits +5. Balance: 0 → 10 → 10 → 15.

Walk through it slowly, because every later section refers back to this trace.

The first delivery of `e1` finds a balance of S\$0 and no record of `e1`. The consumer applies the credit and records `e1` in the same transaction. The balance becomes S\$10, and the function returns `10`.

The second delivery of `e1` — the retry after the relay crash — carries the same event ID and the same delta, S\$10. The consumer sees that `e1` is already recorded, with the same delta, and applies nothing. The balance stays S\$10, and the function returns `10` again. One delivery happened twice; the effect happened once.

The delivery of `e2` is a new event, so it applies: the balance becomes S\$15, and the function returns `15`. Two distinct events are now recorded in the `received` table, and the `total` table holds one row with the value `15`.

| Delivery | Event | Balance before | Effect applied | Balance after | Return value |
|---|---|---|---|---|---|
| 1 | `e1`, +10 | 0 | Yes, +10 | 10 | 10 |
| 2 | `e1`, +10 (retry) | 10 | No, already seen | 10 | 10 |
| 3 | `e2`, +5 | 10 | Yes, +5 | 15 | 15 |

Three things in this table deserve attention.

First, **the return value is the same for a first delivery and a retry**. The caller cannot tell from the return value alone whether the effect was applied or skipped. That is deliberate: the retry is supposed to be indistinguishable from success, because the relay's job is to keep retrying until the consumer acknowledges, and the acknowledgement must not depend on whether this was the first attempt.

Second, **the dedup record and the effect commit together**. The consumer records `e1` and adds S\$10 in the same transaction. If it recorded `e1` first and then crashed before adding the S\$10, the retry would see `e1` as already seen and skip the credit — the money would be lost. If it added the S\$10 first and then crashed before recording `e1`, the retry would credit S\$10 a second time — the money would be doubled. Only the atomic pair is safe. Section 5 returns to both failure orders.

Third, notice what does not happen. The consumer never asks the relay whether this delivery is a retry. It never trusts a flag on the message. **Deduplication is decided from the consumer's own table, by event ID.** The relay can crash, restart, and redeliver as many times as it likes; the consumer's answer depends only on what it has already recorded. That independence is what makes the two halves composable.

Now consider the unhappy version of the same run. Suppose the retry of `e1` arrives with a different delta — S\$11 instead of S\$10. The consumer must not apply S\$11, and it must not silently skip it either. It raises `ValueError('conflict')`, and the balance stays S\$15. A same-ID-different-payload event is not a retry; it is a contradiction, and the honest response is to stop and report it. Section 4 shows exactly where that check lives.

<a name="chapter-section-4"></a>

## 4. Building the consumer

Here is the complete consumer. It is eleven lines long, and you should read every one of them, because there is nothing else hiding behind it — no framework, no hidden state, no magic.

```python
def consume(db,event_id,delta):
    with db:
        db.execute('CREATE TABLE IF NOT EXISTS received(id TEXT PRIMARY KEY, delta INTEGER)')
        db.execute('CREATE TABLE IF NOT EXISTS total(id INTEGER PRIMARY KEY, value INTEGER)')
        db.execute('INSERT OR IGNORE INTO total VALUES(1,0)')
        cur=db.execute('INSERT OR IGNORE INTO received VALUES(?,?)',(event_id,delta))
        if cur.rowcount: db.execute('UPDATE total SET value=value+? WHERE id=1',(delta,))
        elif db.execute('SELECT delta FROM received WHERE id=?',(event_id,)).fetchone()[0]!=delta: raise ValueError('conflict')
        return db.execute('SELECT value FROM total WHERE id=1').fetchone()[0]
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`with db:` opens a transaction. In SQLite, the connection object used as a context manager commits when the block exits normally and rolls back when it raises. Everything inside the block — the dedup insert, the balance update, the conflict check — commits together or not at all. This one line is the whole atomicity guarantee of the consumer. Without it, the two writes could split across a crash, and Section 3 showed what each split costs.

The next two lines create the tables if they do not exist yet. `received(id TEXT PRIMARY KEY, delta INTEGER)` is the deduplication table: one row per event ID, holding the delta that was applied. The primary key on `id` is load-bearing — it is what makes the insert-or-ignore in the next step able to detect a duplicate at all. `total(id INTEGER PRIMARY KEY, value INTEGER)` is the balance table, holding a single row with `id = 1`.

`INSERT OR IGNORE INTO total VALUES(1,0)` seeds the balance row the first time the function runs, and does nothing on later calls. It is idempotent by construction, which is fitting: the function that teaches idempotency seeds its own state idempotently.

Then the core step: `INSERT OR IGNORE INTO received VALUES(?,?)` tries to record the event. If the event ID is new, the insert succeeds, and `cur.rowcount` is `1`. If the ID is already present, the insert is ignored because of the primary key, and `cur.rowcount` is `0`. That single number — 1 or 0 — is the entire duplicate detector. No separate `SELECT` is needed to ask whether the event was seen; the database answers the question as a side effect of the insert, atomically.

If `cur.rowcount` is `1`, the event is new, and the balance is updated: `UPDATE total SET value=value+? WHERE id=1`. The update happens inside the same transaction as the insert, so the record and the effect commit together. This is the atomic pair from Section 3.

If `cur.rowcount` is `0`, the event was seen before, and the code checks whether the stored delta matches: `SELECT delta FROM received WHERE id=?`. If it differs, the code raises `ValueError('conflict')`. Read that `raise` as an ethical statement, not just an error. The consumer refuses to guess which delta is right.

It does not apply the new one, and it does not silently swallow the contradiction. It reports that the same ID now means two different things, and stops. A system that fails honestly is worth more than a system that succeeds by lying.

Finally, the function returns the current balance: `SELECT value FROM total WHERE id=1`. Note that this read is also inside the transaction, so the returned value is the balance after this delivery's effect — or after its deliberate non-effect. That is why the retry in Section 3 returned `10`: the balance was `10`, and the retry changed nothing, so `10` is the correct answer to report.

### Trying it with the lab trace

The test file [test_lab.py](test_lab.py) encodes the contract as four assertions. Trace them by hand before you run them:

```python
assert consume(db,'e1',5)==5
assert consume(db,'e1',5)==5
assert consume(db,'e2',3)==8
with self.assertRaises(ValueError): consume(db,'e1',6)
```

The first call applies +5 to a balance of 0 and returns 5. The second call is a duplicate: same ID, same delta, so it applies nothing and returns 5 again. The third call is a new event, +3, so the balance becomes 8. The fourth call reuses `e1` with a different delta, 6 instead of 5, so it raises `ValueError`. Run them with `python scripts/check.py 28-outbox`.

A debit works the same way, because the code never assumes the delta is positive. Measured by running the reference: a debit event `e9` of −7 takes the balance to −7, its redelivery leaves it at −7, and a later credit `e10` of +20 brings it to 13. The arithmetic is `−7 + 20 = 13`, and the duplicate debit is skipped exactly like a duplicate credit. Sign does not matter; identity does.

### What this code is not

This is not a message broker. Nothing here publishes, subscribes, or routes. This is not a distributed transaction; there is no two-phase commit, no coordinator, no consensus. And this is not a production consumer — it has no retry policy, no dead-letter handling, no monitoring, and its `received` table grows forever.

That spareness is the point. When you later use a real outbox library, it will do many things at once: poll the outbox, batch publishes, track delivery state, expire old rows. Each of those features will be easier to understand because you have already seen the eleven lines underneath. Libraries add convenience. They do not change the invariant: record and effect commit together, or the money is wrong.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A consumer that only works when everything goes right is a demo. The interesting part of the design is the failure exits, because a relay meets far more crashes and duplicates in production than clean runs. There are five failure points, and each one has a different honest response.

**Dual write divergence.** The producer writes the business change and publishes the message as two separate steps. A crash between them leaves one done and the other undone, and no order of the two steps fixes it — reversing the order only flips which side is stale. The outbox removes this failure entirely, by making the business change and the outbox row one transaction. **The dual write is the one failure this chapter eliminates, not mitigates.**

**Relay crash after send, before marking delivered.** The relay published the message, then crashed before marking the outbox row delivered. On restart it publishes the same event again. This is the normal case, not an error: the consumer's deduplication absorbs it, and the balance is correct. The cost is one wasted delivery, not one wrong balance.

**Relay crash before send.** The relay crashed before publishing anything. The outbox row is still pending, so the relay publishes it on restart. The consumer sees it for the first time. Nothing is duplicated and nothing is lost. The pending row is the memory of the intent, and it survives the crash because it was committed with the business change.

**Consumer crash between dedup record and effect.** This is the failure the atomic pair exists to prevent. If the consumer recorded `e1` and then crashed before adding the S\$10, the retry would see `e1` as already seen and skip the credit — the money would be lost. If it added the S\$10 and then crashed before recording `e1`, the retry would credit S\$10 again — the money would be doubled.

The `with db:` block makes both orders impossible: either both writes commit, or neither does. **Test this by killing the process between the two statements in a copy of the code, and watch which of the two losses appears.**

**Same ID, different payload.** The retry of `e1` arrives with S\$11 instead of S\$10. This is not a duplicate; it is a contradiction, and the code raises `ValueError('conflict')`. Measured: after the conflict, the balance is unchanged at S\$15, and the `received` table still holds exactly two rows, `('e1', 10)` and `('e2', 5)`.

The conflicting delivery changed nothing. That is the correct behavior, because silently applying S\$11 would corrupt the balance, and silently skipping it would hide a producer bug — probably an unstable event ID, or a relay that reuses IDs across different events.

> **Common mistake.** Treating the delivered flag as the deduplication mechanism. Marking an outbox row "sent" tells you the relay believes it published the message. It says nothing about whether the consumer applied it, because the relay can crash after publishing and before marking — and then the row is published twice. A sent flag is a relay bookkeeping field. Deduplication lives in the consumer, keyed by event ID, at the effect boundary.

One more detail deserves a second look: the `received` table grows by one row per distinct event, forever. In the lab that is fine. In production it is a retention decision: how long must an event ID be remembered before a late duplicate becomes impossible — or at least, before you accept the risk of forgetting it? Section 9 prices that decision.

<a name="chapter-section-6"></a>

## 6. The hard question: can you promise exactly-once?

So far the chapter has used the phrase "effectively-once" carefully, and now is the time to say why. Delivery and effect are two different counts, and confusing them is the most expensive mistake in this chapter.

Let $D$ be the number of times an event is delivered, and let $E$ be the number of times its effect is applied. Here $D$ counts deliveries, including retries, and $E$ counts balance changes caused by that event. Without deduplication, every delivery applies its effect, so $E = D$. With the atomic dedup pair from Section 4, the first delivery applies the effect and every later delivery is skipped, so $E = 1$ for any $D \geq 1$.

That is the whole guarantee, written as one line: **delivery is at-least-once, $D \geq 1$, and the effect is exactly-once, $E = 1$, because the consumer collapses every $D$ to a single $E$.**

Now ask how large $D$ can get. Suppose each relay attempt crashes after sending but before marking delivered, with probability $c$, and attempts are independent. Here $c$ is the per-attempt crash probability, a number between 0 and 1. The number of deliveries $N$ follows a geometric distribution: the relay keeps trying until one attempt survives long enough to mark the row delivered. The expected number of deliveries is $E[N] = \frac{1}{1 - c}$, where $E[N]$ is the expected value of $N$ and $c$ is the crash probability.

Work it out for numbers you can feel. If $c = 0.1$, one attempt in ten crashes after sending, then $E[N] = \frac{1}{0.9} \approx 1.11$ deliveries per event — barely more than one. If $c = 0.5$, half the attempts crash, then $E[N] = \frac{1}{0.5} = 2$ deliveries. If $c = 0.9$, a relay that crashes nine times out of ten, then $E[N] = \frac{1}{0.1} = 10$ deliveries for a single event.

The balance is still correct in every case — $E = 1$ regardless — but the wasted work grows fast as $c$ grows.

![Hand-drawn curve of expected deliveries against crash probability](../../docs/diagrams/textbook/28-geometric.svg)

**Figure 28.3.** Expected deliveries E[N] = 1/(1 − c) against crash probability c, with the three hand-computed points c = 0.1 → 1.11, c = 0.5 → 2, c = 0.9 → 10.

![Delivery van loops around a house dropping the same parcel three times; inside, one tick mark](../../docs/diagrams/textbook/28-van.svg)

**Figure 28.4.** The van delivers the same parcel three times (counter 1, 2, 3) but the house opens it once: D counts deliveries, E counts effects.

Now the assumptions, because they matter as much as the formula. The derivation assumed each attempt crashes independently with the same probability $c$, and that a crash after sending is the only failure. Real relays violate both. Crashes cluster — a broker outage makes many consecutive attempts fail — and a relay can also crash before sending, which costs a retry but no duplicate.

So $E[N] = \frac{1}{1-c}$ is not a prediction of a real relay's duplicate rate. Treat anyone who quotes it as one with suspicion. It is a teaching model, and its value is what it motivates: keep $c$ small by marking delivered promptly, and never let the correctness of the balance depend on $c$ being small, because the dedup table is what protects the balance, not the relay's reliability.

There is one more limit to state plainly. The guarantee $E = 1$ covers one consumer and one local database. It says nothing about a second system downstream — a notification service, a ledger, a search index — that also needs to apply the event. Each of those needs its own idempotency support, and a system that deduplicates in one place but not the next still double-applies at the next. **Exactly-once across systems is not a property you buy once; it is a property you re-establish at every boundary.**

> **Key idea.** At-least-once delivery plus atomic deduplication equals effectively-once effect — for one consumer, one database, one event ID. Every other boundary needs its own copy of the same argument.

<a name="chapter-section-7"></a>

## 7. From code to a state machine

Up to now we have talked about the outbox as code. It is useful to step back and describe it as a state machine, because the state machine makes the design's promises explicit — and explicit promises can be tested.

The outbox row has three states: PENDING, DELIVERED, and FAILED. PENDING means the row is written and waiting for the relay. DELIVERED means the relay published it and marked it. FAILED means the relay gave up after bounded retries, and a human or a dead-letter policy must decide what happens next. The consumer has two states per event ID: UNSEEN and APPLIED. UNSEEN means no row exists in the `received` table. APPLIED means the row exists and the effect committed with it.

| Event | Transition | Invariant |
|---|---|---|
| Business change commits | — → PENDING | Outbox row and business change commit together |
| Relay publishes, marks delivered | PENDING → DELIVERED | Row marked only after publish |
| Relay crashes after publish | PENDING → PENDING | Redelivery is safe; consumer deduplicates |
| Consumer applies new event | UNSEEN → APPLIED | Record and effect commit together |
| Consumer sees duplicate | APPLIED → APPLIED | No second effect; balance unchanged |
| Same ID, different delta | APPLIED → CONFLICT | Raise; apply nothing; balance unchanged |
| Retries exhausted | PENDING → FAILED | Never silently drop; needs a human decision |

Read the invariant column as a list of promises. Each one is a property you can write a test for. "Record and effect commit together" is a test: crash between the two statements and check that the balance is either unchanged or fully applied, never half-applied. "No second effect" is a test: deliver the same event twice and check that the balance moved once — the lab's second assertion does exactly this, `consume(db,'e1',5)==5` twice. "Raise; apply nothing" is a test: deliver `e1` with delta 6 after delta 5 and check that the balance is unchanged and a `ValueError` is raised.

A policy $\pi$ is not needed here, because nothing in this chapter proposes actions probabilistically. The relay is deterministic: read pending rows, publish, mark, repeat. That determinism is a feature. The outbox pattern moves the uncertainty out of the decision — there is no model choosing what to do — and into the failure handling, where the rules are explicit and the invariants are checkable.

Production needs a few more states than this chapter's consumer. A row can be IN_FLIGHT while a publish is in progress, so that two relay workers do not publish the same row concurrently. A row can be POISONED when the consumer rejects it repeatedly — for example, a permanent conflict — so that one bad event does not block the whole relay.

And the consumer needs a retention state: after a configured window, an event ID may be forgotten, which trades a bounded duplicate risk for bounded storage. Section 9 prices that trade.

> **Common mistake.** Treating a final answer as evidence about the world. Producing the text "the refund is sent" does not send the refund. The text is a claim; the outbox row and the consumer's table are the facts. If a user asked for a change, verify the final state and the delivery record independently of whatever the model said. This is the same mistake as Lesson 06's silent danger, stated at the level of the whole system: text about actions is not actions.

<a name="chapter-section-8"></a>

## 8. The mathematics of a stalled relay

Everything so far has been about one event and one crash. Now step back and ask what happens when the relay stalls and events keep arriving. The answer is a piece of arithmetic that explains why outbox monitoring is a first-class concern, not an afterthought.

Let $R$ be the rate at which the producer writes events, in events per second, and let $T$ be the length of the relay outage, in seconds. Here $R$ is the write rate and $T$ is the outage duration. While the relay is down, no row is marked delivered, so the number of pending rows grows linearly: $P = R \cdot T$, where $P$ is the pending row count.

Work it out for numbers you can feel. Take $R = 100$ events per second, a busy shop, and $T = 60$ seconds, a one-minute relay restart. Then $P = 100 \times 60 = 6{,}000$ pending rows. Take $R = 100$ and $T = 3{,}600$, a one-hour broker outage: $P = 100 \times 3{,}600 = 360{,}000$ rows.

The backlog is linear in the outage, which is good news — it does not explode — but it is also unbounded in $T$, which is the bad news: a long enough outage produces an arbitrarily large backlog, and the relay must drain it after recovery.

Draining takes time too. Suppose the relay can publish $S$ events per second after recovery, where $S$ is the relay throughput, while new events keep arriving at rate $R$. The drain rate is $S - R$ rows per second, and the time to clear a backlog of $P$ rows is $\frac{P}{S - R}$, as long as $S > R$.

If $S = 150$ and $R = 100$, the drain rate is $50$ rows per second, and the $6{,}000$-row backlog from the one-minute outage clears in $\frac{6{,}000}{50} = 120$ seconds — two minutes to catch up from one minute down. If $S \leq R$, the backlog never drains at all: the relay falls further behind forever, and no amount of waiting fixes it.

That inequality, $S > R$, is the single most important capacity condition for the relay, and it is worth checking before you deploy rather than after the backlog is measured in millions.

Now the assumptions. The arithmetic assumed a constant write rate $R$, a constant relay throughput $S$, and no other bottleneck — no broker throttling, no consumer slowness, no database lock contention. Real systems violate all three: traffic spikes, the broker slows under load, and the consumer's own transaction can become the bottleneck.

So $P = R \cdot T$ is a planning model, not a prediction. Its value is what it motivates: alert on pending-row age, not just pending-row count — a row that has been pending for an hour is a different problem from six thousand rows that are one minute old — and provision relay throughput with headroom above the peak write rate, not the average.

<a name="chapter-section-9"></a>

## 9. The cost of remembering every event

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the consumer remembers, and what remembering costs.

Look again at the code. Every distinct event adds one row to the `received` table, and nothing ever deletes a row. After $N$ distinct events, the table holds $N$ rows, where $N$ is the total number of distinct event IDs ever seen. The storage is linear in $N$, which sounds harmless — until you multiply it out.

A rough back-of-envelope estimate, not a measurement: an event ID of a dozen characters plus a small integer is a few dozen bytes per row, plus index overhead. At one million distinct events, that is tens of megabytes — trivial. At one hundred million events, it is a few gigabytes — noticeable, but still manageable on a single database.

The growth is linear, so it never explodes; it just never stops. The question is not whether the table fits today, but whether it fits in a year, and what you will do when it does not.

The usual answer is a retention window: forget event IDs older than $W$, where $W$ is the window length. Forgetting is safe only if no duplicate can arrive after $W$ — which requires a bound on relay retry delay. If the relay retries for at most one hour, a window of $W = 24$ hours is safe with a large margin, and a duplicate arriving after 24 hours would be a relay bug, not a normal retry.

If the relay has no retry bound, no finite window is safe, and forgetting an ID reopens the double-apply hole. **The retention window and the retry bound are one decision, not two: the window must exceed the longest possible retry delay.**

There is a second cost, subtler than storage: the duplicate check itself. The `INSERT OR IGNORE` relies on the primary-key index on `id`, so the check is an index lookup, fast even for large tables. But if the index is missing — if someone creates the table without the primary key — every delivery degrades to a full scan, and the consumer slows linearly with history. The primary key is not schema decoration. It is the performance guarantee, and it is worth a test that asserts it exists.

The same quadratic-versus-linear lesson from Lesson 06 appears here in a gentler form. The history retained is linear in $N$, and the work per delivery is constant — one index lookup, one insert, one update — as long as the index exists. The outbox consumer scales because each delivery touches only its own row. That is the property to preserve when you extend it: never let a delivery scan the whole table.

<a name="chapter-section-10"></a>

## 10. Outbox, dual write, two-phase commit, saga

Four patterns solve nearby problems, and choosing between them is the first architectural decision in any system that publishes events. Each one is the right tool for a different shape of the problem, and each one is wrong for the others.

A **dual write** publishes the message and updates the database as two separate steps. It is simple, it is fast, and it is wrong whenever a crash between the steps matters — which is whenever the message and the change must agree. Use it only when divergence is tolerable, for example a best-effort analytics event that nobody reconciles. Never use it for money.

An **outbox** writes the change and the intent in one local transaction, then relays the message with at-least-once delivery and consumer deduplication. It is the right tool when one database owns the business change and the message is a notification about it. Its weakness is the one from Section 6: the guarantee covers one consumer and one database, and every downstream boundary needs its own idempotency.

A **two-phase commit** coordinates several databases in one atomic transaction, with a prepare phase and a commit phase. It is the right tool when several databases must agree or none of them changes. Its weakness is availability: if the coordinator fails between the phases, participants block, holding locks until it recovers. It is also unavailable across a database and a message broker, because the broker does not participate in the protocol. Do not reach for it to fix a dual write; the broker cannot vote.

A **saga** breaks a multi-step business process into local transactions, one per step, with a compensating action for each step that can undo it. It is the right tool when a process spans several services and each step is owned by a different one. Its weakness is that compensation is business logic, not magic: writing a correct undo for "charge the card" is a product decision, and a saga that cannot compensate a step cannot roll back past it.

Sagas and outboxes compose — a saga step can publish its events through an outbox — but they solve different problems.

These four compose in history, not in code: the outbox replaced the dual write wherever correctness mattered, two-phase commit retreated to the few places where blocking is acceptable, and sagas took over the multi-service processes. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** If one database owns the change, use an outbox. If several databases must agree atomically, use two-phase commit and accept the blocking. If several services must cooperate over time, use a saga and write the compensations first. Never use a dual write for anything you would reconcile by hand.

The common failure is the reverse: reaching for a saga or a two-phase commit to solve a problem that one outbox table handles cleanly. Each additional mechanism adds cost, latency, and failure surfaces. A refund notification does not need a committee. If you find yourself designing a distributed transaction for a message that one relay could deliver, stop and write the outbox first.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "The outbox gives exactly-once delivery."** No. The outbox gives at-least-once delivery, $D \geq 1$. Exactly-once is a property of the effect, $E = 1$, and it comes from the consumer's deduplication, not from the outbox. A relay that promises exactly-once delivery across a crash is promising something it cannot prove.

> **Misunderstanding 2 — "Marking a row sent means the consumer applied it."** No. Marking a row sent means the relay believes it published the message. The consumer may not have received it, may have crashed before applying it, or may have rejected it as a conflict. The sent flag is relay bookkeeping, not a delivery receipt.

> **Misunderstanding 3 — "A duplicate delivery is an error."** No. A duplicate delivery is the normal consequence of a crash after sending. The relay is designed to produce duplicates, and the consumer is designed to absorb them. Treating duplicates as errors — alerting on them, or failing the relay — fights the design instead of using it.

> **Misunderstanding 4 — "The same event ID with a different payload is a retry."** No. It is a contradiction. A retry repeats the same event; a different payload under the same ID means the ID is unstable or reused, and the honest response is a conflict error, not a silent skip or a blind re-apply. Section 3 measured this: the balance stays at S\$15 and the `received` table keeps exactly two rows.

> **Misunderstanding 5 — "The outbox solves distributed exactly-once."** No. The outbox solves atomicity between one database and one intent to publish. Every downstream system — the notification service, the ledger, the search index — needs its own idempotency, its own dedup table, its own conflict rule. Exactly-once is re-established at every boundary, never inherited across one.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a delivery by hand before trusting it.

### Q1 · Beginner: count deliveries and effects

**Question.** A relay delivers event `e1` (+10) twice and event `e2` (+5) once, starting from a balance of 0. How many deliveries happened, how many effects were applied, and what is the final balance?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** There are three deliveries: `e1`, `e1` again, and `e2`. The first `e1` applies +10, taking the balance to 10. The second `e1` is a duplicate with the same delta, so it applies nothing and the balance stays 10. The `e2` delivery applies +5, taking the balance to 15. So three deliveries, two effects, final balance 15.

**Answer.** 3 deliveries, 2 effects, balance 15.

**What this teaches.** Deliveries and effects are different counts, and confusing them is the most common arithmetic mistake in this chapter. The duplicate delivery is not wasted work in the harmful sense — it is the price of surviving a crash — but it must never be counted as a second effect.

</details>

### Q2 · Calculation: expected duplicates

**Question.** A relay crashes after sending with probability $c = 0.25$ per attempt, independently. What is the expected number of deliveries per event? What if $c = 0.75$?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The expected number of deliveries is $E[N] = \frac{1}{1 - c}$, where $N$ is the delivery count and $c$ is the per-attempt crash probability. For $c = 0.25$: $E[N] = \frac{1}{0.75} = \frac{4}{3} \approx 1.33$ deliveries. For $c = 0.75$: $E[N] = \frac{1}{0.25} = 4$ deliveries. In both cases the effect count stays $E = 1$, because the consumer deduplicates.

**Answer.** About 1.33 deliveries for $c = 0.25$; 4 deliveries for $c = 0.75$; the effect is applied once in both cases.

**What this teaches.** Do not apply the formula directly to production, for the reasons in Section 6: real crashes cluster, and a crash before sending costs a retry but no duplicate. The product is a teaching model. Its job is to motivate keeping the crash probability small and never letting correctness depend on it being small.

</details>

### Q3 · Coding: implement and test the failure exits

**Question.** Add tests for a duplicate delivery, a conflicting delivery, and a debit that must not double-apply.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing "this must not happen twice" is to deliver the same event twice and assert on the balance, not on the return value alone — the return value is the same for a first delivery and a retry, as Section 3 showed. Use the lab's own assertions as the model, and add a debit case measured against the reference:

```python
import sqlite3
from solution import consume

with sqlite3.connect(':memory:') as db:
    assert consume(db, 'e9', -7) == -7
    assert consume(db, 'e9', -7) == -7   # duplicate debit: no second -7
    assert consume(db, 'e10', 20) == 13  # -7 + 20 = 13
    try:
        consume(db, 'e9', -8)
    except ValueError as exc:
        assert 'conflict' in str(exc)
    else:
        raise AssertionError('expected conflict')
    assert consume(db, 'e10', 20) == 13  # balance unchanged by the conflict
```

Trace the debit: the first `e9` takes the balance to −7. The duplicate `e9` applies nothing, so the balance stays −7. The `e10` credit of +20 brings it to 13. The conflicting `e9` with −8 raises `ValueError`, and the final assertion proves the conflict changed nothing — the balance is still 13.

**What this teaches.** Negative tests are as important as positive ones, and the balance assertion after a conflict is the standard technique for proving that a rejected delivery had no effect. Notice the `else` clause on the `try`: without it, a test that never raises would pass silently. The `else` turns "nothing happened" into a failure, which is exactly what a negative test must do.

</details>

### Q4 · Intermediate: relay, crash points, and backlog

**Question.** Build a producer outbox, a relay, and a consumer, and inject a crash at each of four points: after the business commit, after send, after the consumer commit, and before the producer's delivered flag. What must hold at each point?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Start from the runnable minimal answer in [solution.py](solution.py): the consumer's atomic dedup pair. Then model the producer with two tables in one database — a `balance` table and an `outbox` table — written in a single transaction, and a relay that reads pending rows, calls the consumer, and marks rows delivered.

Inject the crash after the business commit but before the relay reads: the row is pending, the relay publishes it on restart, and the consumer applies it once. Inject the crash after send but before marking delivered: the relay republishes, the consumer sees a duplicate and applies nothing, and the balance moves once.

Inject the crash after the consumer commit but before the relay's mark: same as the previous case, one effect. Inject the crash before the delivered flag is written: same again. In all four cases the invariant is identical — one intended consumer effect per message, and eventual progress under bounded retries — which is the point: the design makes the crash point irrelevant to correctness.

Add poison-message handling: an event that always conflicts must not block the relay forever. After a bounded number of retries, move it to a dead-letter record and alert a human. Add a replay audit: log every delivery with its event ID and outcome, so that a disputed balance can be reconstructed from the log.

**Limits.** A simulation with a fake broker establishes mechanism behavior, not production reliability. It has no network partitions, no concurrent relay workers, and no broker-side duplication. Production requires idempotent producers, concurrent relay coordination, and monitoring of pending-row age — none of which a single-process simulation can provide. State these limits in the report, alongside the results.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that the outbox actually helps, rather than merely adding a table?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a workload: a fixed sequence of credits and debits with known final balances, delivered through a fake broker that drops or duplicates messages according to a seed. Run two producers against the same workload and the same failure injection: one with a dual write — balance update, then publish — and one with an outbox and a relay.

For each run, record the final balance against the expected balance, the number of duplicate deliveries, the number of lost messages, and the number of conflicting deliveries. The outbox run should show zero lost messages and zero double-applied effects; the dual-write run should show losses or divergences whenever a crash lands between its two writes.

Repeat with several seeds and report the counts per seed, not just the average, so that a single lucky seed cannot hide a systematic failure.

For the consumer, compare the atomic dedup pair against two broken variants: record-then-effect, and effect-then-record. Inject a crash between the two statements in each variant and show which loss appears — lost credit for record-then-effect, double credit for effect-then-record — while the atomic pair shows neither.

**Limits.** Fake brokers establish mechanism behavior, not live-system quality. A consumer that is perfect on a single SQLite database can still fail against a real broker with ordering quirks, redelivery delays, and concurrent consumers. Production requires cross-system reconciliation, exactly-once claims stated per boundary, and online evaluation against service-level objectives — none of which a frozen suite can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Two writes to two systems cannot be atomic together, so the business change and the intent to publish are written as one local transaction in an outbox, and a relay delivers the message with at-least-once semantics, $D \geq 1$. The consumer collapses every delivery count to a single effect, $E = 1$, by recording the event ID and applying the effect in the same transaction — and a duplicate delivery changes nothing, while a same-ID-different-payload delivery raises a conflict and changes nothing.

A relay crash after sending costs a duplicate delivery, not a wrong balance, and the expected duplicate count $E[N] = \frac{1}{1-c}$ grows as the per-attempt crash probability $c$ grows, which is why the dedup table — not the relay's reliability — protects the money. A stalled relay accumulates a backlog of $P = R \cdot T$ rows, and it only drains if its throughput $S$ exceeds the write rate $R$, so pending-row age is the metric to alert on.

And the guarantee covers one consumer and one database: every downstream boundary needs its own idempotency, its own dedup table, its own conflict rule.

**Self-check.** Can you explain the inputs, the state, the outputs, and the termination conditions without naming a broker? Can you explain why a duplicate delivery is normal and a conflicting delivery is an error, and what each one does to the balance? Can you write a new assertion, add it to the tests, and show it failing on an implementation that records the event before applying the effect?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 28-outbox --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into a relay with crash injection at four points and a dead-letter policy. Lesson 29 turns from delivering effects to gating them: an approval that binds one actor to one action, once, before expiry.
