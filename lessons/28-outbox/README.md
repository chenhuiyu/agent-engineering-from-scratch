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
