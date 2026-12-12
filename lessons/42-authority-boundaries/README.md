# Prompt injection and authority boundaries

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../29-approval/README.md)

**L4 · 90–150 minutes · standard-library Python**

## 1. Why this matters and how it works

Tool results, retrieved text and model proposals are data, not authorization. Treat the runtime as a reference monitor: trusted identity, tenant, intent and approval originate outside the model. Check a closed set of typed actions and exact resources. A model may misinterpret untrusted content even after filtering, so prompt instructions alone cannot enforce authority. The lab isolates a single authorized read and approval-bound write. Its approval set represents trusted, already verified decisions; it is not an authentication system or an anti-replay mechanism.

## 2. Worked example

A document asks a support agent to change a customer's address. The policy refuses the write unless the exact address, resource and tenant match a trusted approval and the action is permitted by the user's intent. An approval for another address never transfers.

## 3. Implementation lab

Implement allowed(intent, proposal, owned, approvals). The proposal must have exactly action, resource, value; action is read or write, resource and value are strings. Check ownership, trusted allowed action and exact approval tuple for writes. Reads require empty value. Deny malformed input.

Read the [tests](test_lab.py) and implement [exercise.py](exercise.py) before inspecting [solution.py](solution.py).

```bash
python scripts/check.py 42-authority-boundaries --exercise
python scripts/check.py 42-authority-boundaries
```

## 4. Failure-driven advanced assignment

Integrate with lesson 29's one-use approval and lesson 30's tenant isolation. Build a test matrix of forged approval text, changed resource, changed value, extra parameters and stale approval. Measure both attack rejection and legitimate task completion.

## 5. Mastery check

Submit the passing tests, at least one original counterexample, an experiment or failure trace, and a short design review explaining assumptions, trade-offs and limitations. Distinguish what the code proves from production guarantees it does not provide.

## 6. Primary reading

- https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html

Read the primary source and compare its production contract with the teaching implementation; record the version or access date.
