# Approval binding and replay protection

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L4 · 60–120 min**

## 1. Theory, mathematics and trade-offs

An approval is not a boolean. Bind it to actor, action, canonical arguments, expiry, and unique nonce. Enforce it outside the model. Canonical serialization avoids ordering ambiguity. This lab assumes a trusted server-side record; an in-memory consumed set is not a concurrent or durable authorization store.

Figure: a sensitive action waits for a bound approval — approve runs exactly that action, deny stops it, expiry voids it.

```mermaid
graph TD
    A["Sensitive action"] --> B["Approval request"]
    B --> C["Human decides"]
    C -->|"approve"| D["Execute exact action"]
    C -->|"deny"| E["Blocked"]
    B --> F["Expired?"]
    F -->|"yes"| G["Void request"]
    D --> H["Audit record"]
```

## 2. Worked engineering example

An approval for changing order A to address X must not authorize order B, address Y, an expired request or a second use.

## 3. Hands-on implementation contract

Implement accept(record,actor,action,args,now,used): return bool and consume nonce only on exact match and now<expires.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 29-approval --exercise
```

## 4. Advanced assignment

Use a transactional database with unique nonce, trusted identity and authenticated approval event; include TOCTOU and denial tests.

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html
