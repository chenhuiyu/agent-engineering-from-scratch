# Harnesses, checkpoints and idempotency

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/13-harness/notebook.ipynb)

[中文讲义](README.zh-CN.md) · [Previous lesson](../12-multi-agent/) · [Course home](../../README.md) · [Next lesson](../14-evaluation/)

**Level:** Advanced · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/05-production.md)

## 1. Learn the foundations

A harness is the runtime around the model: tool execution, permissions, budgets, context, state, logging and recovery. Durable execution persists state before acknowledging progress. An idempotency key identifies an intended operation, not a random retry. A local checkpoint cannot make a remote side effect exactly once; the remote system must deduplicate or reconcile. Avoid executing side effects during replay.

Figure: every step is idempotent — the same key replays the same result, and checkpoints persist before progress is acknowledged.

![Harnesses, checkpoints and idempotency — diagram](../../docs/diagrams/mermaid/13-harness.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Step with op id"] --> B["Checkpoint state"]
    B --> C["Execute once"]
    C --> D["Persist result"]
    D --> E["Acknowledge"]
    F["Retry same op id"] --> G["Return stored result"]
    G --> E
```
</details>

## 2. Walk through a concrete example

Simulate a local operation that increments a balance of points once per operation ID. Store the operation ID and update in the same SQLite transaction. A duplicate with different parameters must be rejected, not silently accepted. This demonstrates atomicity for one database, not distributed exactly-once execution.

Figure: the remote operation succeeds but its response is lost in a crash; retrying with the same op id returns the stored result instead of applying twice.

![Crash recovery with the same operation id — diagram](../../docs/diagrams/mermaid/13-harness-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant C as Client
    participant R as Remote system
    participant L as Local checkpoint
    C->>R: execute op id 7, delta 10
    R-->>C: success, but response lost
    Note over C: crash before persist
    C->>R: retry same op id 7
    R-->>C: stored result, no double apply
    C->>L: persist, then acknowledge
```
</details>

## 3. Read and run the example

The reference implementation is in [solution.py](solution.py). Read it line by line and predict the output for the examples in [test_lab.py](test_lab.py) before running them.

```bash
# From the repository root
python -m unittest discover -s lessons/13-harness -p 'test_lab.py' -v
```

## 4. Hands-on lab

Implement apply(db, op_id, delta) for a sqlite connection. Use tables operations(id PRIMARY KEY, delta) and balance(id PRIMARY KEY, points). Return current points; duplicates with same delta do not apply twice; conflicting delta raises ValueError.

1. Open [exercise.py](exercise.py). Implement the contract without copying the reference solution.
2. Run the same acceptance tests against your work:

```bash
python scripts/check.py 13-harness --exercise
```

3. Add at least two negative or boundary cases to the tests. Compare your approach with the reference only after attempting the lab.

## 5. Stretch assignment

Inject a crash after a remote operation succeeds but before its response is stored. Explain recovery using the remote idempotency key and read-after-write reconciliation.

Figure: a new op id applies inside one SQLite transaction; the same id with the same delta returns the stored points, and the same id with a different delta raises ValueError.

![apply: idempotent points update — diagram](../../docs/diagrams/mermaid/13-harness-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["apply db, op_id, delta"] --> B["op_id seen before?"]
    B -->|"no"| C["Apply in one SQLite transaction"]
    C --> D["Store op_id and delta, update balance"]
    D --> E["Return current points"]
    B -->|"yes"| F["Same delta?"]
    F -->|"yes"| G["Return stored points, no double apply"]
    F -->|"no"| H["ValueError: conflicting delta"]
```
</details>

## 6. Check your understanding

- Explain the core mechanism without using a framework name. Draw the input, state, output and failure path.
- Which assumption does this toy implementation make that would break at production scale?
- How would you measure correctness, latency and failure recovery? Give one concrete test case for each.

## 7. Further study (primary references where possible)

- [SQLite transactions](https://docs.python.org/3/library/sqlite3.html)
- [AWS idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)
- [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/)

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Advanced engineering analysis

A transaction gives atomicity only within its boundary. A remote payment or email cannot be rolled back by local SQLite. Persist an intent, use a provider idempotency key where supported, and reconcile ambiguous outcomes; do not claim generic exactly-once execution.

## Run it

Two ways to run this lesson: locally with `python scripts/check.py 13-harness` from the repository root, or click the **Open in Colab** badge at the top to run the interactive notebook in your browser — no setup needed. The notebook charts retry attempts per step and the checkpoint/resume timeline around a simulated crash.

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

A harness manages the run around the model: state, checkpoints, tool execution, retry, permissions and termination. Idempotency means repeating the same logical operation does not duplicate its effect. A transaction commits local state atomically; external services have separate commit boundaries. Unknown effects must be reconciled.

### Predict before revealing the answer

**Question:** A balance starts at0. apply(op1,10), apply(op1,10), apply(op2,5), apply(op1,20). What happens?

<details><summary>Worked answer</summary>

Balances 10,10,15, then conflict without changing 15. The original lab returns the current balance on a duplicate, not necessarily the original receipt after intervening operations. Production receipt replay may require storing the original result. Bind key to arguments.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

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

</details>

```bash
python scripts/check.py 13-harness
python scripts/check.py 13-harness --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Persist intent before external calls, use stable key, atomically deduplicate at effect boundary. Outbox records message intent with business commit; worker may deliver twice, so consumer needs durable dedup. Test crash before/after effect and acknowledgment. If no remote lookup or idempotency, surface unknown rather than retry.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
