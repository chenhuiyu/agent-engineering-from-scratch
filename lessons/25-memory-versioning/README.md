# Versioned memory and conflict resolution

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L3 · 60–120 min**

## 1. Theory, mathematics and trade-offs

Memory writes are event processing, not simply appending model guesses. Optimistic concurrency checks an expected version before updating; version conflicts require reread and merge or rejection. Provenance, consent, retention, and deletion belong to memory metadata. The toy store illustrates CAS only, not transactional concurrency.

Figure: every write creates a new version — concurrent edits conflict explicitly instead of silently overwriting each other.

```mermaid
graph TD
    A["Write fact"] --> B["New version"]
    B --> C["Store with version"]
    D["Concurrent write"] --> E["Version conflict?"]
    E -->|"yes"| F["Resolve explicitly"]
    E -->|"no"| B
    F --> B
    C --> G["Read latest version"]
```

## 2. Worked engineering example

Two workers read version 2; one updates to 3, the other must not silently overwrite with stale version 2.

## 3. Hands-on implementation contract

Implement update(store,user,key,expected,value,source), missing version 0; return new version, raise ValueError on conflict or missing provenance.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 25-memory-versioning --exercise
```

## 4. Advanced assignment

Implement SQLite conditional UPDATE and test two connections; add deletion tombstones, source confidence, expiry and privacy evaluation.

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://www.anthropic.com/engineering
