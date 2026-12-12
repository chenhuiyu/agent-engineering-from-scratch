# Approval binding and replay protection

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L4 · 60–120 min**

## 1. Theory, mathematics and trade-offs

An approval is not a boolean. Bind it to actor, action, canonical arguments, expiry, and unique nonce. Enforce it outside the model. Canonical serialization avoids ordering ambiguity. This lab assumes a trusted server-side record; an in-memory consumed set is not a concurrent or durable authorization store.

Figure: a sensitive action waits for a bound approval — approve runs exactly that action, deny stops it, expiry voids it.

![Approval binding and replay protection — diagram](../../docs/diagrams/mermaid/29-approval.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Sensitive action"] --> B["Approval request"]
    B --> C["Human decides"]
    C -->|"approve"| D["Execute exact action"]
    C -->|"deny"| E["Blocked"]
    B --> F["Expired?"]
    F -->|"yes"| G["Void request"]
    D --> H["Audit record"]
```
</details>

## 2. Worked engineering example

An approval for changing order A to address X must not authorize order B, address Y, an expired request or a second use.

Figure: accept() consumes the nonce only on an exact match before expiry; a replayed nonce returns false.

![Approval lifecycle: approve once, replay rejected](../../docs/diagrams/mermaid/29-approval-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant A as Agent
    participant H as Human
    participant S as Server record
    A->>S: request approval, actor, action, args, nonce, expiry
    S->>H: approval request
    H->>S: approve
    A->>S: accept(record, actor, action, args, now, used)
    S->>S: exact match and now before expiry?
    S->>S: consume nonce
    S-->>A: true, execute exact action
    A->>S: replay same nonce
    S-->>A: false, nonce already used
```
</details>

## 3. Hands-on implementation contract

Implement accept(record,actor,action,args,now,used): return bool and consume nonce only on exact match and now<expires.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 29-approval --exercise
```

## 4. Advanced assignment

Use a transactional database with unique nonce, trusted identity and authenticated approval event; include TOCTOU and denial tests.

Figure: wrong order, wrong address, expiry, reused nonce or changed arguments all deny — only an exact match executes.

![Every way an approval can fail](../../docs/diagrams/mermaid/29-approval-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Approval check"] --> B["Wrong order or address?"]
    A --> C["Expired?"]
    A --> D["Nonce already used?"]
    A --> E["Args differ from record?"]
    B -->|yes| F["Deny"]
    C -->|yes| F
    D -->|yes| F
    E -->|yes| F
    B -->|no| G["Exact match, in time, unused"]
    C -->|no| G
    D -->|no| G
    E -->|no| G
    G --> H["Execute exactly once"]
```
</details>

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Human approval is a scoped grant, not a general permission. Bind approver, actor, tool, canonical arguments, resource, expiry and operation identity. A single-use token must be consumed atomically at execution to prevent replay. An approval does not bypass other policy checks or authorize changed parameters.

### Predict before revealing the answer

**Question:** A user approves transfer amount 10 to recipient X; model changes amount to20. Can original token be reused?

<details><summary>Worked answer</summary>

No. Canonical parameter digest changes; request a new approval. A reused token after consumption must be rejected or mapped to the same idempotent operation receipt, never a new effect. Expiry is checked using trusted time.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
import math
def accept(record,actor,action,args,now,used):
    if not isinstance(record,dict) or not actor or not action or not isinstance(args,dict): return False
    nonce=record.get('nonce'); expires=record.get('expires')
    if not isinstance(nonce,str) or not nonce or nonce in used or not isinstance(expires,(int,float)) or not math.isfinite(expires) or not math.isfinite(now) or now>=expires: return False
    if (record.get('actor'),record.get('action'),record.get('args'))!=(actor,action,args): return False
    used.add(nonce); return True
```

</details>

```bash
python scripts/check.py 29-approval
python scripts/check.py 29-approval --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Generate fake approvals and alter one binding at a time (actor, resource, args, expiry, operation). Compare unbound approval versus exact binding, assert only authorized effect. Use a transaction for concurrent consumption; model cancellation and uncertain external result separately. Log approval reference, not sensitive credentials.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
