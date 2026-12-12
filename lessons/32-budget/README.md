# Cost budgets and reservations

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L4 · 60–120 min**

## 1. Theory, mathematics and trade-offs

Agent cost accumulates across model calls, retries and tools. Reserve a worst-case cost before executing a call; settle with actual usage afterwards. Money should use integer minor units or Decimal rather than floating point. A budget is not a provider billing guarantee; unobserved costs require reconciliation.

Figure: spend is tracked against a cap as work runs — near the cap the system degrades, at the cap it stops.

![Cost budgets and reservations — diagram](../../docs/diagrams/mermaid/32-budget.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Start task"] --> B["Track spend"]
    B --> C["Near cap?"]
    C -->|"yes"| D["Degrade quality"]
    C -->|"no"| E["Continue"]
    B --> F["Cap reached?"]
    F -->|"yes"| G["Stop task"]
    F -->|"no"| E
    E --> B
```
</details>

## 2. Worked engineering example

Budget 100 units: reserve 60, reject another 60, settle first at 30 and free 30 units.

Figure: settling the first reservation at 30 frees 30 units, so the second reservation then succeeds.

![Worked example: reserve 60, reject, settle, retry](../../docs/diagrams/mermaid/32-budget-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant B as Budget limit 100
    participant A as Agent
    A->>B: reserve(key1, max 60)
    B-->>A: true, reserved 60
    A->>B: reserve(key2, max 60)
    B-->>A: false, only 40 left
    A->>B: settle(key1, actual 30)
    B-->>A: freed 30, spent 30
    A->>B: reserve(key2, max 60)
    B-->>A: true, 70 available
```
</details>

## 3. Hands-on implementation contract

Implement Budget(limit), reserve(key,max_cost) -> bool, settle(key,actual) -> None; reject duplicate keys, invalid costs or actual above reservation; preserve completed keys.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 32-budget --exercise
```

## 4. Advanced assignment

Add atomic distributed reservations and an explicit uncertain state for timed-out billable calls; compare budget per task versus per user.

Figure: duplicate keys, over-reservation actuals and invalid costs are rejected; money uses integer minor units or Decimal.

![Budget rejections and the float-money trap](../../docs/diagrams/mermaid/32-budget-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Budget rules"] --> B["Duplicate reserve key"]
    A --> C["Actual above reservation"]
    A --> D["Nonpositive or invalid cost"]
    A --> E["Float money rounding"]
    B --> F["Reject"]
    C --> F
    D --> F
    E --> G["Use integer minor units or Decimal"]
    F --> H["Completed keys preserved"]
```
</details>

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://developers.openai.com/cookbook/topic/agents
