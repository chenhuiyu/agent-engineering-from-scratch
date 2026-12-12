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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Retries trade recovery probability for extra time and load. Exponential backoff spaces attempts; jitter desynchronizes clients. The same end-to-end deadline bounds all attempts. Only retry classified transient failures; an ambiguous mutation needs idempotency/reconciliation rather than blind repetition.

### Predict before revealing the answer

**Question:** Base delay .1s, cap .5s, exponential doubling. What are first four caps? If remaining deadline=.15s before a .4s wait?

<details><summary>Worked answer</summary>

.1,.2,.4,.5 seconds. A .4s sleep cannot fit .15s remaining; cap by residual only if a meaningful next attempt can still fit, otherwise return timeout. Full jitter samples uniformly from zero to each cap.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
import math
def delay(attempt,remaining,random01,base=.5,cap=8):
    if type(attempt) is not int or attempt<0 or not all(map(math.isfinite,[remaining,random01,base,cap])) or not 0<=random01<=1 or base<=0 or cap<=0: raise ValueError('policy')
    upper=cap if attempt>=max(0, math.log2(cap)-math.log2(base)) else min(cap,math.ldexp(base,attempt))
    wait=upper*random01
    return wait if remaining>wait else None
```

</details>

```bash
python scripts/check.py 20-retry
python scripts/check.py 20-retry --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Use seeded RNG and fake clock to compare fixed, exponential and jitter delays under synchronized failures. Track attempts, total wait, success and peak retry arrivals. Honor server retry hints within shared deadline; cap attempts, avoid retries on permanent errors and verify same idempotency key for writes.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
