# Transactional outbox and deduplication

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L4 · 60–120 min**

## 1. Theory, mathematics and trade-offs

Dual writes to a database and message broker can diverge. Store business change and outbox event in one local transaction; relay retries pending messages. Delivery is at least once unless stronger guarantees are proven. A consumer deduplicates stable event IDs; remote systems need their own idempotency support.

Figure: side effects go through an outbox — the intent and the delivery are one transaction, and the ack marks it done.

![Transactional outbox and deduplication — diagram](../../docs/diagrams/mermaid/28-outbox.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Intent"] --> B["Write outbox row"]
    B --> C["Commit transaction"]
    C --> D["Deliver message"]
    D --> E["Ack received?"]
    E -->|"yes"| F["Mark delivered"]
    E -->|"no"| G["Retry delivery"]
    G --> D
```
</details>

## 2. Worked engineering example

A relay sends an event then crashes before marking sent. The retry must not apply the same credit twice.

Figure: the retry delivers the same event ID again; the consumer applies it once.

![Relay crash before marking sent: dedupe saves the balance](../../docs/diagrams/mermaid/28-outbox-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant R as Relay
    participant C as Consumer
    participant DB as Balance DB
    R->>C: deliver event e1, delta +10
    C->>DB: apply once, record e1
    DB-->>C: balance updated
    Note over R: relay crashes before marking sent
    R->>C: retry deliver e1, delta +10
    C->>DB: e1 already seen
    DB-->>C: skip, return balance
    C-->>R: ack, no double credit
```
</details>

## 3. Hands-on implementation contract

Implement consume(db,event_id,delta) using SQLite: atomically apply delta once to a balance, reject same ID with different delta, return balance.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 28-outbox --exercise
```

## 4. Advanced assignment

Add producer outbox, relay, consumer and crash simulation before/after ack; explain why this only protects one local database.

Figure: a dual write can diverge; the outbox makes the change and the event one transaction.

![Dual write vs outbox](../../docs/diagrams/mermaid/28-outbox-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Dual write"] --> B["DB commit ok"]
    A --> C["Broker publish fails"]
    B --> D["Diverged state"]
    C --> D
    E["Outbox"] --> F["Business change + outbox row"]
    F --> G["One local transaction"]
    G --> H["Relay retries pending"]
    H --> I["At-least-once delivery"]
```
</details>

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://microservices.io/patterns/data/transactional-outbox.html

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Outbox ties an intent to publish a message to the same local transaction as a business update. A worker later sends the message; it may crash after sending and before marking delivered. Delivery is typically at least once; a consumer must deduplicate by message identity at its effect boundary.

### Predict before revealing the answer

**Question:** One transaction updates balance and inserts event E; worker sends E, crashes, then sends E again. How many business effects should consumer apply?

<details><summary>Worked answer</summary>

Once, if event ID is stable and consumer atomically commits dedup record and effect. A sent flag alone cannot bridge remote acknowledgment loss. A consumer that deduplicates before a non-atomic effect can also lose work.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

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

</details>

```bash
python scripts/check.py 28-outbox
python scripts/check.py 28-outbox --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Model producer DB, queue and consumer DB as separate boundaries. Inject failure after business commit, after send, after consumer commit and before producer delivered flag. Verify one intended consumer effect per message and eventual progress under bounded retries. Add poison-message handling and replay audit; do not claim distributed exactly-once without stated guarantees.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
