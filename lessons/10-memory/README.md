# Session and long-term memory

[中文讲义](README.zh-CN.md) · [Previous lesson](../09-rag-retrieval/) · [Course home](../../README.md) · [Next lesson](../11-mcp/)

**Level:** Core · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/04-retrieval.md)

![Memory system](../../docs/diagrams/memory-system.svg)
*Figure: three memory layers — working context is temporary, session state replays, long-term facts are versioned and scoped.*

## 1. Learn the foundations

Working memory is the active context; session history records a conversation; durable memory stores selected facts across sessions. Episodic memory records events, semantic memory records facts, procedural memory describes how to perform tasks. A memory store needs provenance, scope, timestamp, updates and deletion. Do not automatically promote untrusted text to durable instructions. Tenant isolation belongs in storage queries, not prompts.

Figure: writes and reads take different paths — session history is fast and local, durable facts are scoped, sourced and deletable.

![Session and long-term memory — diagram](../../docs/diagrams/localized/10-memory.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["New fact"] --> B["Write path"]
    B --> C["Session store"]
    B --> D["Long term store"]
    E["Recall"] --> F["Read path"]
    F --> C
    F --> D
    D --> G["Scope by tenant"]
    G --> H["Return with source"]
```
</details>

## 2. Walk through a concrete example

Store a fact per user and key in SQLite. Use a composite primary key and parameterized SQL. UPSERT replaces a fact for the same scope without affecting other users. Explicit deletion demonstrates user control. SQLite is suitable for the local lab; production requires authentication, encryption and retention policies.

Figure: put upserts on the composite key (user, key), get returns None for absent facts, delete removes only that user's fact, and SQL is parameterized with the tenant in the query.

![Memory lifecycle: put, get, delete — diagram](../../docs/diagrams/localized/10-memory-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant U as User code
    participant M as Memory SQLite
    U->>M: put user, key, value
    M-->>U: UPSERT, composite key user plus key
    U->>M: get user, key
    M-->>U: value, or None if absent
    U->>M: delete user, key
    M-->>U: fact removed, other users untouched
    Note over U,M: parameterized SQL, tenant in the query
```
</details>

## 3. Read and run the example

The reference implementation is in [solution.py](solution.py). Read it line by line and predict the output for the examples in [test_lab.py](test_lab.py) before running them.

```bash
# From the repository root
python -m unittest discover -s lessons/10-memory -p 'test_lab.py' -v
```

## 4. Hands-on lab

Implement Memory with methods put(user,key,value), get(user,key), delete(user,key), close(). Constructor accepts path default :memory:. Return None for absent facts.

1. Open [exercise.py](exercise.py). Implement the contract without copying the reference solution.
2. Run the same acceptance tests against your work:

```bash
python scripts/check.py 10-memory --exercise
```

3. Add at least two negative or boundary cases to the tests. Compare your approach with the reference only after attempting the lab.

## 5. Stretch assignment

Add provenance, expiration and a consent flag. Design an eval that checks correction and deletion rather than just fact recall.

## 6. Check your understanding

- Explain the core mechanism without using a framework name. Draw the input, state, output and failure path.
- Which assumption does this toy implementation make that would break at production scale?
- How would you measure correctness, latency and failure recovery? Give one concrete test case for each.

## 7. Further study (primary references where possible)

- [SQLite Python docs](https://docs.python.org/3/library/sqlite3.html)
- [Generative Agents paper](https://arxiv.org/abs/2304.03442)
- [Awesome LLM Memory](https://github.com/chenhuiyu/awesome-llm-memory)

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Advanced engineering analysis

The key-value store implements last-write-wins, not factual consistency. A delayed old event can overwrite a new preference; use source timestamp or optimistic version checks and retain provenance. Deletion must cover derived artifacts according to retention policy.

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Working context lasts a call, session history records a conversation, durable memory persists facts across sessions. These have different consistency and scope rules. A composite key prevents unrelated users sharing a record; a parameterized SQL query treats input as data. An overwrite is not enough to prevent a stale replica resurrecting a deleted fact.

### Predict before revealing the answer

**Question:** User A stores language=en, session s1 requests zh only for now. What should new session s2 use, and what after deletion?

<details><summary>Worked answer</summary>

s2 should use en; s1 override must not update durable preference. Deletion means no eligible stored preference, not implicit en or zh. Preserve tombstone/revision for late arrivals and invalidate derived records. Logical exclusion and physical erasure are distinct.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
import sqlite3

class Memory:
    def __init__(self, path=":memory:"):
        self.db = sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS facts(user TEXT, key TEXT, value TEXT, PRIMARY KEY(user,key))")
    def put(self,user,key,value):
        with self.db:
            self.db.execute("INSERT INTO facts VALUES(?,?,?) ON CONFLICT(user,key) DO UPDATE SET value=excluded.value",(user,key,value))
    def get(self,user,key):
        row = self.db.execute("SELECT value FROM facts WHERE user=? AND key=?",(user,key)).fetchone()
        return row[0] if row else None
    def delete(self,user,key):
        with self.db: self.db.execute("DELETE FROM facts WHERE user=? AND key=?",(user,key))
    def close(self): self.db.close()
```

</details>

```bash
python scripts/check.py 10-memory
python scripts/check.py 10-memory --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Extend record identity with tenant,user,key,revision,source,expires. Read filters authorized scope and tombstone before ranking; write uses conditional revision update. Test older correction arriving after delete, same key across tenants, expired session override and derived-summary invalidation. Backups require separately documented retention/deletion behavior.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
