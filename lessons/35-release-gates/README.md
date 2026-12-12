# Canary rollout and release guardrails

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L5 · 60–120 min**

## 1. Theory, mathematics and trade-offs

A release must satisfy both product and safety constraints. A canary compares a small exposed cohort against a stable baseline with monitoring and rollback. Shadow execution should avoid side effects. Predefined sample sizes, quality margins and latency budgets reduce cherry-picking. This lab uses deterministic gates, not significance tests.

Figure: a release passes the eval suite through gates — green promotes, red rolls back, and nothing ships unmeasured.

![Canary rollout and release guardrails — diagram](../../docs/diagrams/mermaid/35-release-gates.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["New version"] --> B["Eval suite"]
    B --> C["Gate checks"]
    C -->|"pass"| D["Promote"]
    C -->|"fail"| E["Rollback"]
    D --> F["Monitor live"]
    F --> G["Regression?"]
    G -->|"yes"| E
    G -->|"no"| H["Stay live"]
```
</details>

## 2. Worked engineering example

A candidate is faster but introduces one forbidden write: hard veto. A tiny perfect sample is insufficient for promotion.

Figure: any violation, a quality drop over 0.02 or p95 over 2000 rolls back; too few samples holds; otherwise promote.

![Gate decision tree: rollback, hold, promote](../../docs/diagrams/mermaid/35-release-gates-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["gate(n, quality, baseline, p95, violations)"] --> B["violations > 0?"]
    B -->|yes| C["Rollback"]
    B -->|no| D["quality drop > 0.02?"]
    D -->|yes| C
    D -->|no| E["p95 > 2000ms?"]
    E -->|yes| C
    E -->|no| F["n < 100?"]
    F -->|yes| G["Hold"]
    F -->|no| H["Promote"]
```
</details>

## 3. Hands-on implementation contract

Implement gate(n,quality,baseline,p95,violations,min_n=100): return hold, rollback, or promote. Any violation, quality drop >.02 or p95>2000 rolls back; insufficient n holds otherwise.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 35-release-gates --exercise
```

## 4. Advanced assignment

Design an A/B assignment by user, guardrail monitoring and sequential testing policy; account for task mix and delayed outcomes.

Figure: a small cohort is compared against the stable baseline; a regression rolls back, shadow runs carry no side effects.

![Canary rollout with monitoring and rollback](../../docs/diagrams/mermaid/35-release-gates-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["New version"] --> B["Canary: small cohort"]
    B --> C["Compare vs stable baseline"]
    C --> D["Monitor quality + latency"]
    D --> E["Regression?"]
    E -->|yes| F["Rollback"]
    E -->|no| G["Promote wider"]
    H["Shadow execution"] --> I["No side effects"]
    I --> C
```
</details>

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://sre.google/sre-book/table-of-contents/
