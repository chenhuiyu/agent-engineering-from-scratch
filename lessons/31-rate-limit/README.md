# Token bucket and admission control

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L4 · 60–120 min**

## 1. Theory, mathematics and trade-offs

Token bucket refills at r tokens per second up to capacity C: b(t)=min(C,b(t0)+r*(t-t0)). Accept work if available tokens cover its cost. It allows bursts unlike a fixed constant-rate gate. A distributed deployment must coordinate quota or partition it; this implementation is single-threaded.

Figure: a token bucket admits requests while tokens remain — when empty, excess requests are denied instead of queuing forever.

```mermaid
graph TD
    A["Request arrives"] --> B["Tokens available?"]
    B -->|"yes"| C["Spend token"]
    B -->|"no"| D["Deny"]
    C --> E["Allow request"]
    F["Refill over time"] --> B
    D --> G["Retry after delay"]
```

## 2. Worked engineering example

Capacity 3, rate 2/s: consume 3 at t=0, reject at t=0, consume 1 at t=.5.

## 3. Hands-on implementation contract

Implement Bucket(capacity,rate,now=0). take(cost,now) returns bool, refills using monotonic supplied timestamps, rejects invalid parameters.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 31-rate-limit --exercise
```

## 4. Advanced assignment

Compare per-user and global quotas, add bounded waiting queue, test overload and fairness.

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://sre.google/sre-book/handling-overload/
