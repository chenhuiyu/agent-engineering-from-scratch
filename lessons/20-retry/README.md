# Deadlines, retries and jitter

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L1 · 60–120 min**

## 1. Theory, mathematics and trade-offs

A timeout bounds waiting, not side effects. Retry only classified transient failures and operations safe to repeat. Backoff d_i=min(cap,base*2^i) with full jitter uniform(0,d_i) avoids synchronized retry bursts. A monotonic deadline spans the entire operation. This lab plans delays; it does not cancel remote requests.

Figure: each attempt is bounded by the deadline — backoff with jitter spaces retries, and the deadline ends the sequence.

![Deadlines, retries and jitter — diagram](../../docs/diagrams/mermaid/20-retry.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Attempt"] --> B["Success?"]
    B -->|"yes"| C["Return"]
    B -->|"no"| D["Transient?"]
    D -->|"no"| E["Fail fast"]
    D -->|"yes"| F["Deadline left?"]
    F -->|"no"| G["Give up"]
    F -->|"yes"| H["Backoff with jitter"]
    H --> A
```
</details>

## 2. Worked engineering example

With 0.4 seconds left, a proposed 0.5s wait must not be scheduled. Retry-After may exceed the remaining budget.

Figure: d_i = min(cap 8, base 0.5 x 2^i), then a uniform draw in [0, d_i]; jitter keeps retries from synchronizing into bursts.

![Exponential backoff with full jitter — diagram](../../docs/diagrams/mermaid/20-retry-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Attempt 0 fails, transient"] --> B["d0 = min 8, 0.5 x 2^0 = 0.5s"]
    B --> C["Full jitter: uniform 0 to d0"]
    C --> D["Attempt 1 fails"]
    D --> E["d1 = min 8, 0.5 x 2^1 = 1s"]
    E --> F["Attempt 2 fails"]
    F --> G["d2 = min 8, 0.5 x 2^2 = 2s"]
    G --> H["Cap 8s stops growth"]
    I["Jitter"] --> J["Avoids synchronized retry bursts"]
```
</details>

## 3. Hands-on implementation contract

Implement delay(attempt, remaining, random01, base=.5, cap=8): return delay or None if it would consume remaining time; validate parameters.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 20-retry --exercise
```

## 4. Advanced assignment

Inject fake clock and transient failures in an HTTP client; measure retry amplification.

Figure: non-transient failures fail fast; writes with side effects are reconciled before any retry; a delay that would exceed the remaining deadline returns None — 0.4s left and a 0.5s wait means no wait is scheduled.

![What not to retry — diagram](../../docs/diagrams/mermaid/20-retry-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Failure"] --> B["Transient?"]
    B -->|"no"| C["Fail fast, no retry"]
    B -->|"yes"| D["Safe to repeat?"]
    D -->|"no, side effect"| E["Reconcile first, do not blind-retry"]
    D -->|"yes"| F["Deadline left?"]
    F -->|"no"| G["Give up"]
    F -->|"yes"| H["Schedule delay"]
    H --> I["Delay would exceed remaining?"]
    I -->|"yes"| J["Return None: do not schedule"]
    K["Example"] --> L["0.4s left, 0.5s wait: None"]
```
</details>

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/
