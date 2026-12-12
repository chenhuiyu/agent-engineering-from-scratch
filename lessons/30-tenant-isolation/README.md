# Tenant isolation and retrieval ACLs

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L4 · 60–120 min**

## 1. Theory, mathematics and trade-offs

Tenant isolation is a data-plane invariant. Enforce authorization before retrieval ranking, not only after generation. Post-filtering top-k can underfill results and create leakage through caches or scores. Cache keys need identity and policy version. Deny by default; public data must be explicitly marked.

Figure: every request carries its tenant scope, and tools and data are filtered by that scope before anything runs.

![Tenant isolation and retrieval ACLs — diagram](../../docs/diagrams/mermaid/30-tenant-isolation.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Request"] --> B["Resolve tenant"]
    B --> C["Scope tools"]
    B --> D["Scope data query"]
    C --> E["Execute"]
    D --> E
    E --> F["Tenant scoped result"]
```
</details>

## 2. Worked engineering example

A private document belonging to tenant B matches tenant A query more closely. It must not appear among candidates.

Figure: only the actor's own documents or explicitly public ones are candidates, sorted by score then ID.

![How retrieve() scopes, sorts and returns top-k](../../docs/diagrams/mermaid/30-tenant-isolation-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["retrieve(actor, documents, k)"] --> B["For each document"]
    B --> C["owner == actor?"]
    C -->|no| D["public == True?"]
    D -->|no| E["Exclude"]
    C -->|yes| F["Candidate"]
    D -->|yes| F
    F --> G["Sort: score desc, then id"]
    G --> H["Return top k"]
```
</details>

## 3. Hands-on implementation contract

Implement retrieve(actor,documents,k): documents are dicts id, owner, score; owner must equal actor or be explicitly public via public=True. Sort descending score then ID.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 30-tenant-isolation --exercise
```

## 4. Advanced assignment

Design a multi-tenant cache and test identity confusion, deleted documents, revocation and audit visibility.

Figure: post-filtering top-k underfills results and leaks through caches or scores.

![Filter before ranking, not after](../../docs/diagrams/mermaid/30-tenant-isolation-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Filter AFTER ranking"] --> B["Top-k filled with tenant B docs"]
    B --> C["Post-filter removes them"]
    C --> D["Underfilled results"]
    D --> E["Leakage via cache or scores"]
    F["Filter BEFORE ranking"] --> G["Scope query by tenant"]
    G --> H["Full top-k, no leakage"]
```
</details>

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html
