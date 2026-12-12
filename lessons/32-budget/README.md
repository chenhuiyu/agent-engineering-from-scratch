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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

A budget ledger reserves expected resources before starting work and settles actual usage afterward. Independent limits may include tokens, model calls, tool calls, wall time and money. Reservation prevents concurrent workers individually observing enough capacity and jointly overspending. Actual cost can exceed estimate, requiring explicit policy.

### Predict before revealing the answer

**Question:** Remaining money 10, two workers each reserve6 simultaneously. What should happen?

<details><summary>Worked answer</summary>

At most one succeeds if reservation is atomic; remaining4 cannot fund second. Later settle actual usage, release unused reservation, record failures/overages rather than hiding them. Rejected work must not start.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
class Budget:
    def __init__(self,limit):
        if type(limit) is not int or limit<0: raise ValueError('limit')
        self.limit=limit; self.spent=0; self.pending={}; self.done=set()
    def reserve(self,key,max_cost):
        if key in self.pending or key in self.done or type(max_cost) is not int or max_cost<0: raise ValueError('reservation')
        if self.spent+sum(self.pending.values())+max_cost>self.limit: return False
        self.pending[key]=max_cost; return True
    def settle(self,key,actual):
        if key not in self.pending or type(actual) is not int or not 0<=actual<=self.pending[key]: raise ValueError('settlement')
        del self.pending[key]; self.done.add(key); self.spent+=actual
```

</details>

```bash
python scripts/check.py 32-budget
python scripts/check.py 32-budget --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Compare check-then-run versus transactional reserve/settle in a fake ledger with interleaved workers. Assert conservation (spent+reserved+available=cap under no overage), nonnegative remaining and idempotent settlement. Include cancellation, crash and estimate error; enforce hard external limits where possible.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
