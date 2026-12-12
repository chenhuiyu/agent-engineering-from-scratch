# Tenant isolation and retrieval ACLs

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L4 · 60–120 min**

## 1. Theory, mathematics and trade-offs

Tenant isolation is a data-plane invariant. Enforce authorization before retrieval ranking, not only after generation. Post-filtering top-k can underfill results and create leakage through caches or scores. Cache keys need identity and policy version. Deny by default; public data must be explicitly marked.

Figure: every request carries its tenant scope, and tools and data are filtered by that scope before anything runs.

```mermaid
graph LR
    A["Request"] --> B["Resolve tenant"]
    B --> C["Scope tools"]
    B --> D["Scope data query"]
    C --> E["Execute"]
    D --> E
    E --> F["Tenant scoped result"]
```

## 2. Worked engineering example

A private document belonging to tenant B matches tenant A query more closely. It must not appear among candidates.

## 3. Hands-on implementation contract

Implement retrieve(actor,documents,k): documents are dicts id, owner, score; owner must equal actor or be explicitly public via public=True. Sort descending score then ID.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 30-tenant-isolation --exercise
```

## 4. Advanced assignment

Design a multi-tenant cache and test identity confusion, deleted documents, revocation and audit visibility.

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html
