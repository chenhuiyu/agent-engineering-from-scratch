# Versioned memory and conflict resolution

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L3 · 60–120 min**

## 1. Theory, mathematics and trade-offs

Memory writes are event processing, not simply appending model guesses. Optimistic concurrency checks an expected version before updating; version conflicts require reread and merge or rejection. Provenance, consent, retention, and deletion belong to memory metadata. The toy store illustrates CAS only, not transactional concurrency.

Figure: every write creates a new version — concurrent edits conflict explicitly instead of silently overwriting each other.

![Versioned memory and conflict resolution — diagram](../../docs/diagrams/mermaid/25-memory-versioning.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Write fact"] --> B["New version"]
    B --> C["Store with version"]
    D["Concurrent write"] --> E["Version conflict?"]
    E -->|"yes"| F["Resolve explicitly"]
    E -->|"no"| B
    F --> B
    C --> G["Read latest version"]
```
</details>

## 2. Worked engineering example

Two workers read version 2; one updates to 3, the other must not silently overwrite with stale version 2.

Figure: two workers read version 2; the second write must fail instead of silently overwriting.

![Two workers, one stale version: the conflict](../../docs/diagrams/mermaid/25-memory-versioning-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant W1 as Worker 1
    participant W2 as Worker 2
    participant S as Store
    W1->>S: read key, version 2
    W2->>S: read key, version 2
    W1->>S: update(expected=2, value A)
    S-->>W1: ok, now version 3
    W2->>S: update(expected=2, value B)
    S-->>W2: ValueError: version conflict
    W2->>S: reread, merge, update(expected=3)
    S-->>W2: ok, now version 4
```
</details>

## 3. Hands-on implementation contract

Implement update(store,user,key,expected,value,source), missing version 0; return new version, raise ValueError on conflict or missing provenance.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 25-memory-versioning --exercise
```

## 4. Advanced assignment

Implement SQLite conditional UPDATE and test two connections; add deletion tombstones, source confidence, expiry and privacy evaluation.

Figure: every write creates a new version; history keeps provenance, and deletion is a tombstone.

![Version chain with provenance](../../docs/diagrams/mermaid/25-memory-versioning-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["v0: empty"] --> B["v1: fact A, source S1"]
    B --> C["v2: fact B, source S2"]
    C --> D["v3: fact A updated, source S3"]
    D --> E["Read: latest version"]
    B --> F["History kept with provenance"]
    C --> F
    D --> F
    F --> G["Delete: tombstone, not silent erase"]
```
</details>

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://www.anthropic.com/engineering
