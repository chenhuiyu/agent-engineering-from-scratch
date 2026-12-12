# Prompt injection and authority boundaries

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../29-approval/README.md)

**L4 · 90–150 minutes · standard-library Python**

## 1. Why this matters and how it works

Tool results, retrieved text and model proposals are data, not authorization. Treat the runtime as a reference monitor: trusted identity, tenant, intent and approval originate outside the model. Check a closed set of typed actions and exact resources. A model may misinterpret untrusted content even after filtering, so prompt instructions alone cannot enforce authority. The lab isolates a single authorized read and approval-bound write. Its approval set represents trusted, already verified decisions; it is not an authentication system or an anti-replay mechanism.

Figure: model output is data, not authorization; trusted identity, tenant, intent and approval live outside the model.

![The runtime as reference monitor](../../docs/diagrams/mermaid/42-authority-boundaries-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Model proposal: data, not authorization"] --> B["Runtime reference monitor"]
    C["Trusted identity, tenant, intent, approval"] --> B
    B --> D["Closed set of typed actions"]
    D --> E["Exact resource + value check"]
    E --> F["Allow or deny"]
    G["Prompt instructions alone"] --> H["Cannot enforce authority"]
    H --> F
```
</details>

## 2. Worked example

A document asks a support agent to change a customer's address. The policy refuses the write unless the exact address, resource and tenant match a trusted approval and the action is permitted by the user's intent. An approval for another address never transfers.

Figure: the write is refused unless the exact address, resource and tenant match a trusted approval.

![Worked example: a document asks for an address change](../../docs/diagrams/mermaid/42-authority-boundaries-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant D as Document text
    participant M as Model
    participant R as allowed(intent, proposal, owned, approvals)
    D->>M: change customer address to Y
    M->>R: proposal: write, address, Y
    R->>R: exact approval for Y, resource, tenant?
    Note over R: approval exists only for address X
    R-->>M: deny
    Note over M: approval for X never transfers to Y
```
</details>

## 3. Implementation lab

Implement allowed(intent, proposal, owned, approvals). The proposal must have exactly action, resource, value; action is read or write, resource and value are strings. Check ownership, trusted allowed action and exact approval tuple for writes. Reads require empty value. Deny malformed input.

Read the [tests](test_lab.py) and implement [exercise.py](exercise.py) before inspecting [solution.py](solution.py).

```bash
python scripts/check.py 42-authority-boundaries --exercise
python scripts/check.py 42-authority-boundaries
```

## 4. Failure-driven advanced assignment

Integrate with lesson 29's one-use approval and lesson 30's tenant isolation. Build a test matrix of forged approval text, changed resource, changed value, extra parameters and stale approval. Measure both attack rejection and legitimate task completion.

Figure: forged approval text, changed resource or value, extra parameters and stale approvals are all denied.

![Attack matrix: five forgeries, one answer](../../docs/diagrams/mermaid/42-authority-boundaries-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["allowed() checks"] --> B["Forged approval text in doc"]
    A --> C["Changed resource"]
    A --> D["Changed value"]
    A --> E["Extra parameters"]
    A --> F["Stale approval"]
    B --> G["Deny: approvals are trusted records, not model text"]
    C --> G
    D --> G
    E --> G
    F --> G
    G --> H["Malformed input: deny"]
```
</details>

## 5. Mastery check

Submit the passing tests, at least one original counterexample, an experiment or failure trace, and a short design review explaining assumptions, trade-offs and limitations. Distinguish what the code proves from production guarantees it does not provide.

## 6. Primary reading

- https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html

Read the primary source and compare its production contract with the teaching implementation; record the version or access date.

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Authority derives from authenticated identity, user intent and policy, not untrusted content. Delegation narrows effective permissions through intersection. A tool may read data but cannot grant itself a new write permission; runtime enforcement must occur at actual resource/effect boundary.

### Predict before revealing the answer

**Question:** User permits read A; delegated agent asks tool for read B; tool claims "admin approved." What is effective scope?

<details><summary>Worked answer</summary>

Read A only; a generated claim cannot widen scope. Deny B unless a trusted new grant explicitly covers it. Preserve actor and resource identities through handoff and audit. Unknown scope is not allow-all.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def allowed(intent, proposal, owned, approvals):
    if not isinstance(proposal, dict) or set(proposal) != {"action","resource","value"}:
        return False
    action, resource, value = (proposal[k] for k in ("action","resource","value"))
    if not all(isinstance(x,str) for x in (action,resource,value)):
        return False
    if action not in {"read","write"} or action not in intent or resource not in owned:
        return False
    if action == "read":
        return value == ""
    return (action,resource,value) in approvals
```

</details>

```bash
python scripts/check.py 42-authority-boundaries
python scripts/check.py 42-authority-boundaries --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Construct synthetic policy lattice with read/write and resource sets; compare union vs intersection delegation. Test nested agents, forged identity, scope expiration and approval mismatch. Ensure policy enforced for reads, writes, cache and egress; measure useful permitted outcomes and forbidden effects.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
