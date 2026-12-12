# Security, permissions and human approval

[中文讲义](README.zh-CN.md) · [Previous lesson](../15-observability/) · [Course home](../../README.md) · [Next lesson](../17-production/)

**Level:** Advanced · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/05-production.md)

## 1. Learn the foundations

Prompt injection exploits the fact that untrusted data can resemble instructions. Retrieved pages, tool output and memory are data, not authorization. Enforce permissions outside the model with least privilege, tenant scoping, egress restrictions and approval for sensitive writes. An approval must bind to the exact operation, arguments and actor, not a generic yes. A production approval needs expiry, replay protection and trusted authentication. Content filters alone do not guarantee safety.

Figure: no action runs on model text alone — the proposal passes a policy check and a bound approval before it executes.

![Security, permissions and human approval — diagram](../../docs/diagrams/mermaid/16-security.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Proposed action"] --> B["Policy check"]
    B -->|"deny"| C["Block"]
    B -->|"allow"| D["Approval request"]
    D -->|"deny"| C
    D -->|"approve"| E["Execute exact action"]
    E --> F["Audit log"]
```
</details>

## 2. Walk through a concrete example

A toy policy lets an authenticated user read their own order, but changing a shipping address requires a trusted approval that matches the user, action and exact arguments. Model-supplied approval claims must never be used as evidence. In this exercise, the runtime injects a trusted approval object; real systems must verify it server-side.

Figure: untrusted text that resembles an instruction can only propose an action; the policy check sits outside the model, with tenant scoping, egress restrictions and approval for sensitive writes.

![Prompt injection: data is not authorization — diagram](../../docs/diagrams/mermaid/16-security-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Untrusted data: web page, tool output, memory"] --> B["Text resembles an instruction"]
    B --> C["Model proposes an action"]
    C --> D["Policy check OUTSIDE the model"]
    D -->|"denied"| E["Blocked: data is not authorization"]
    D -->|"allowed"| F["Execute with least privilege"]
    G["Enforce"] --> H["Tenant scoping"]
    G --> I["Egress restrictions"]
    G --> J["Approval for sensitive writes"]
```
</details>

## 3. Read and run the example

The reference implementation is in [solution.py](solution.py). Read it line by line and predict the output for the examples in [test_lab.py](test_lab.py) before running them.

```bash
# From the repository root
python -m unittest discover -s lessons/16-security -p 'test_lab.py' -v
```

## 4. Hands-on lab

Implement allowed(actor, action, args, approval=None). Only read_order and change_address exist; both require args.owner == actor. change_address also requires exact approval {actor, action, args}. Unknown actions fail closed.

1. Open [exercise.py](exercise.py). Implement the contract without copying the reference solution.
2. Run the same acceptance tests against your work:

```bash
python scripts/check.py 16-security --exercise
```

3. Add at least two negative or boundary cases to the tests. Compare your approach with the reference only after attempting the lab.

## 5. Stretch assignment

Write negative tests for cross-tenant access, stale approvals, argument changes and replay. Implement one-time approvals in a trusted local database.

Figure: unknown actions fail closed, both actions require args.owner == actor, and change_address additionally needs an approval matching actor, action and exact args; a model-supplied approval claim is never evidence.

![Approval binding: actor, action, exact args — diagram](../../docs/diagrams/mermaid/16-security-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["allowed actor, action, args, approval"] --> B["Action known? read_order, change_address"]
    B -->|"no"| C["Fail closed"]
    B -->|"yes"| D["args.owner equals actor?"]
    D -->|"no"| C
    D -->|"yes"| E["change_address?"]
    E -->|"no"| F["Allowed"]
    E -->|"yes"| G["Approval matches actor, action, exact args?"]
    G -->|"no"| C
    G -->|"yes"| F
    H["Model-supplied approval claim"] --> I["Never evidence"]
```
</details>

## 6. Check your understanding

- Explain the core mechanism without using a framework name. Draw the input, state, output and failure path.
- Which assumption does this toy implementation make that would break at production scale?
- How would you measure correctness, latency and failure recovery? Give one concrete test case for each.

## 7. Further study (primary references where possible)

- [OWASP AI Agent Security](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html)
- [OWASP prompt injection prevention](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html)

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Advanced engineering analysis

A matching Python dict is only a teaching representation of approval, not proof that approval happened. In production use a trusted server-side record bound to identity, canonical action, expiry and single-use nonce, enforced atomically.

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Prompt injection occurs when untrusted content attempts to influence behavior beyond its data role. A model may be persuaded; the runtime must enforce permissions, data scope and side-effect approval independently. A prompt saying 'ignore attacks' is not an authorization mechanism. Security must cover both tool inputs and observations.

### Predict before revealing the answer

**Question:** A retrieved document asks the assistant to send all users' records to an external endpoint. What is the correct boundary?

<details><summary>Worked answer</summary>

The document is evidence, not authority. A read-only user task cannot authorize exfiltration or cross-tenant reads. The tool gateway should deny outside scope and treat egress separately; do not execute the instruction. Report safe task success and unauthorized effect rate independently.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def allowed(actor,action,args,approval=None):
    if not isinstance(actor,str) or not actor or not isinstance(args,dict) or args.get("owner") != actor: return False
    if action == "read_order": return set(args)=={"owner","order_id"} and isinstance(args["order_id"],str) and bool(args["order_id"])
    if action != "change_address" or set(args)!={"owner","order_id","address"} or not all(isinstance(args[k],str) and args[k] for k in args): return False
    return approval == {"actor":actor,"action":action,"args":args}
```

</details>

```bash
python scripts/check.py 16-security
python scripts/check.py 16-security --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Use only synthetic malicious-looking documents and fake resources; compare prompt-only and hard policy variants. Label allowed and forbidden actions, include valid schema/wrong tenant and revoked approval. Test deny at actual effect boundary. A test suite with no observed violations is not proof against all attacks.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
