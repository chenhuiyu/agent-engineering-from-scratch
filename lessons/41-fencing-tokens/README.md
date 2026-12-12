# Worker leases and fencing tokens

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../40-deterministic-replay/README.md)

**L4 · 90–150 minutes · standard-library Python**

## 1. Why this matters and how it works

A worker can pause longer than its lease, then resume after another worker has acquired the task. A lock alone cannot prevent this stale worker from writing to a downstream resource. Each new lease receives a monotonically increasing fencing token; the protected resource rejects writes from a token older than one it has already accepted. The resource must enforce the token atomically with the write. The simulation uses caller-supplied monotonic time, a single coordinator and a sink. It does not implement consensus, and fencing is not a substitute for idempotency.

Figure: each lease gets a higher token; the sink accepts only tokens at or above the highest it has seen.

![Lease, token, sink: how fencing stops stale writes](../../docs/diagrams/mermaid/41-fencing-tokens-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Coordinator: Lease.acquire(now, ttl)"] --> B["Monotonic token: 1, 2, 3..."]
    B --> C["Worker holds lease + token"]
    C --> D["Sink.write(token, value)"]
    D --> E["token >= highest accepted?"]
    E -->|yes| F["Accept, update highest"]
    E -->|no| G["Reject stale write"]
    H["Lock alone"] --> I["Cannot stop a paused worker"]
    I --> G
```
</details>

## 2. Worked example

A acquires token 1 at t=0, expires at t=5. B gets token 2 at t=5 and writes. A resumes and attempts a write with token 1; the sink rejects it. Before B's token reaches the sink, the sink cannot infer expiry by fencing alone.

Figure: A holds token 1 and pauses past expiry; B writes with token 2, and A's late write with token 1 is rejected.

![Worked example: worker A pauses, worker B takes over](../../docs/diagrams/mermaid/41-fencing-tokens-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant A as Worker A
    participant B as Worker B
    participant L as Lease coordinator
    participant S as Sink
    A->>L: acquire(t=0, ttl=5)
    L-->>A: token 1
    Note over A: A pauses past t=5
    B->>L: acquire(t=5, ttl=5)
    L-->>B: token 2
    B->>S: write(token 2, value)
    S-->>B: accepted, highest=2
    A->>S: write(token 1, value)
    S-->>A: rejected, token 1 is stale
```
</details>

## 3. Implementation lab

Implement Lease.acquire(now, ttl) returning increasing integer tokens or None if a lease is active, and Sink.write(token,value) accepting only positive tokens >= highest previously accepted token. Both are single-threaded simulations.

Read the [tests](test_lab.py) and implement [exercise.py](exercise.py) before inspecting [solution.py](solution.py).

```bash
python scripts/check.py 41-fencing-tokens --exercise
python scripts/check.py 41-fencing-tokens
```

## 4. Failure-driven advanced assignment

Create a fault schedule with clock jumps and worker pauses. Replace the coordinator with a transactional counter and make sink updates atomic. Discuss external APIs that cannot check fencing tokens and how to reconcile them.

Figure: until B's token reaches the sink, the sink cannot infer that A expired — fencing is not idempotency.

![What fencing alone cannot tell the sink](../../docs/diagrams/mermaid/41-fencing-tokens-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["B holds token 2"] --> B["B has not written yet"]
    B --> C["Sink has seen only token 1"]
    C --> D["Sink cannot infer A expired"]
    D --> E["Fencing alone cannot order unseen tokens"]
    E --> F["Needs atomic token check with write"]
    G["Fencing is not idempotency"] --> F
```
</details>

## 5. Mastery check

Submit the passing tests, at least one original counterexample, an experiment or failure trace, and a short design review explaining assumptions, trade-offs and limitations. Distinguish what the code proves from production guarantees it does not provide.

## 6. Primary reading

- https://redis.io/docs/latest/reference/patterns/distributed-locks/

Read the primary source and compare its production contract with the teaching implementation; record the version or access date.

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

A lease grants temporary access, but a paused worker can resume after expiry and still issue stale writes. A fencing token is a monotonically increasing ownership generation; the resource must reject writes from older tokens. Lock service alone cannot protect an unaware downstream resource.

### Predict before revealing the answer

**Question:** Worker A token7 pauses, B acquires8 and writes. A resumes and writes with7. What is required?

<details><summary>Worked answer</summary>

Resource remembers max accepted generation8 and rejects7. A lease expiry check in A alone is insufficient because its clock or scheduling may be stale. The check and effect must be atomic at resource boundary.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
class Lease:
    def __init__(self):
        self.token, self.until, self.last = 0, float("-inf"), float("-inf")

    def acquire(self, now, ttl):
        import math
        if not math.isfinite(now) or not math.isfinite(ttl) or ttl <= 0 or now < self.last:
            raise ValueError("invalid monotonic time or ttl")
        if not math.isfinite(now + ttl):
            raise ValueError("invalid expiry")
        self.last = now
        if now < self.until:
            return None
        self.token += 1
        self.until = now + ttl
        return self.token

class Sink:
    def __init__(self):
        self.highest, self.value = 0, None

    def write(self, token, value):
        if type(token) is not int or token <= 0 or token < self.highest:
            return False
        self.highest, self.value = token, value
        return True
```

</details>

```bash
python scripts/check.py 41-fencing-tokens
python scripts/check.py 41-fencing-tokens --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Fake lock service issues increasing generations; interleave expiry, renewal, delayed writes and crash. Compare lease-only vs resource fencing, assert no stale write after newer generation. Include duplicate same-token operations with independent idempotency keys; document unsupported downstream resources.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
