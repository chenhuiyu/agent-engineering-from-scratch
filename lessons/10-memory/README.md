# Session and long-term memory

[中文讲义](README.zh-CN.md) · [Previous lesson](../09-rag-retrieval/) · [Course home](../../README.md) · [Next lesson](../11-mcp/)

**Level:** Core · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/04-retrieval.md)

![Memory system](../../docs/diagrams/memory-system.svg)
*Figure: three memory layers — working context is temporary, session state replays, long-term facts are versioned and scoped.*

## 1. Learn the foundations

Working memory is the active context; session history records a conversation; durable memory stores selected facts across sessions. Episodic memory records events, semantic memory records facts, procedural memory describes how to perform tasks. A memory store needs provenance, scope, timestamp, updates and deletion. Do not automatically promote untrusted text to durable instructions. Tenant isolation belongs in storage queries, not prompts.

Figure: writes and reads take different paths — session history is fast and local, durable facts are scoped, sourced and deletable.

![Session and long-term memory — diagram](../../docs/diagrams/mermaid/10-memory.svg)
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

![Memory lifecycle: put, get, delete — diagram](../../docs/diagrams/mermaid/10-memory-2.svg)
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
