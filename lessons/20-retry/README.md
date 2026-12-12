# Deadlines, retries and jitter

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L1 · 60–120 min**

## 1. Theory, mathematics and trade-offs

A timeout bounds waiting, not side effects. Retry only classified transient failures and operations safe to repeat. Backoff d_i=min(cap,base*2^i) with full jitter uniform(0,d_i) avoids synchronized retry bursts. A monotonic deadline spans the entire operation. This lab plans delays; it does not cancel remote requests.

Figure: each attempt is bounded by the deadline — backoff with jitter spaces retries, and the deadline ends the sequence.

```mermaid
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

## 2. Worked engineering example

With 0.4 seconds left, a proposed 0.5s wait must not be scheduled. Retry-After may exceed the remaining budget.

## 3. Hands-on implementation contract

Implement delay(attempt, remaining, random01, base=.5, cap=8): return delay or None if it would consume remaining time; validate parameters.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 20-retry --exercise
```

## 4. Advanced assignment

Inject fake clock and transient failures in an HTTP client; measure retry amplification.

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/
