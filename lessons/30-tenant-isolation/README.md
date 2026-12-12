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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Tenant isolation is a data-plane invariant: one tenant's query cannot see another tenant's resources. Filtering after scoring or generation can leak data through caches, traces or rankings. Derive tenant identity from trusted authentication; scope indexes, cache keys, memory, logs and tool parameters.

### Predict before revealing the answer

**Question:** Tenant A and B both have document id=7. Cache key is just document ID. What can go wrong?

<details><summary>Worked answer</summary>

B may receive A's cached record. Cache identity must include tenant/resource version and relevant authorization state; filter authorized candidates before retrieval. Revocation requires invalidation or a fresh authority check.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def retrieve(actor,documents,k):
    if not isinstance(actor,str) or not actor or k<0: raise ValueError('request')
    allowed=[d for d in documents if d.get('owner')==actor or d.get('public') is True]
    return [d['id'] for d in sorted(allowed,key=lambda d:(-d['score'],d['id']))[:k]]
```

</details>

```bash
python scripts/check.py 30-tenant-isolation
python scripts/check.py 30-tenant-isolation --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Create two synthetic tenants with colliding keys and different secrets; test retrieval, tool calls, cache hits, background jobs and error messages. Compare unsafe shared cache baseline versus scoped keys. Report legitimate success and unauthorized candidates/effects, including a revocation race; no real tenant data.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
