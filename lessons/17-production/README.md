# Production serving and reliability

[中文讲义](README.zh-CN.md) · [Previous lesson](../16-security/) · [Course home](../../README.md) · [Capstone](../../capstone/)

**Level:** Advanced · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/05-production.md)

![Production topology](../../docs/diagrams/production-topology.svg)
*Figure: production topology — one owner per irreversible side effect; telemetry and evals live outside the model.*

## 1. Learn the foundations

A production agent is a service with an API, authentication, request limits, worker lifecycle, storage and observability. Separate liveness (process alive) from readiness (can serve traffic). Set deadlines, cancellation, load limits and circuit breakers. A circuit breaker temporarily blocks calls after repeated failures, then probes recovery. This simple exercise models breaker state, not a distributed implementation.

Figure: the gateway fronts workers behind a circuit breaker — repeated failures open the breaker and traffic falls back.

![Production serving and reliability — diagram](../../docs/diagrams/mermaid/17-production.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Request"] --> B["Gateway"]
    B --> C["Worker"]
    C --> D["Dependency"]
    D -->|"repeated failures"| E["Circuit breaker opens"]
    E --> F["Fallback response"]
    D -->|"healthy"| G["Response"]
    E --> H["Probe after cooldown"]
    H --> D
```
</details>

## 2. Walk through a concrete example

A dependency fails repeatedly. After the threshold, return a controlled failure without calling it. An injected monotonic clock makes cooldown tests deterministic. When the cooldown elapses, allow the next call to probe. A successful call resets the counter. For concurrent use, synchronize state and limit half-open probes.

Figure: closed passes calls until 2 failures open the breaker, which raises RuntimeError without calling fn; after a 10s cooldown one probe runs, success closes it and resets the counter.

![Circuit breaker state machine — diagram](../../docs/diagrams/mermaid/17-production-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Closed: calls pass through"] --> B["Failure?"]
    B -->|"yes"| C["Count failures"]
    C --> D["Threshold 2 reached?"]
    D -->|"no"| A
    D -->|"yes"| E["Open: raise RuntimeError, fn NOT called"]
    E --> F["Cooldown 10s elapsed?"]
    F -->|"no"| E
    F -->|"yes"| G["Half-open: one probe call"]
    G -->|"success"| H["Closed, counter reset"]
    G -->|"failure"| E
    I["Liveness vs readiness"] --> J["Alive is not ready to serve"]
```
</details>

## 3. Read and run the example

The reference implementation is in [solution.py](solution.py). Read it line by line and predict the output for the examples in [test_lab.py](test_lab.py) before running them.

```bash
# From the repository root
python -m unittest discover -s lessons/17-production -p 'test_lab.py' -v
```

## 4. Hands-on lab

Implement Breaker(threshold=2,cooldown=10,clock=...). call(fn) forwards return values, raises original failures; while open raises RuntimeError without invoking fn; after cooldown probe.

1. Open [exercise.py](exercise.py). Implement the contract without copying the reference solution.
2. Run the same acceptance tests against your work:

```bash
python scripts/check.py 17-production --exercise
```

3. Add at least two negative or boundary cases to the tests. Compare your approach with the reference only after attempting the lab.

## 5. Stretch assignment

Wrap the capstone in a local HTTP API; add readiness, per-request deadlines and a load test. Avoid exposing it publicly without authentication.

## 6. Check your understanding

- Explain the core mechanism without using a framework name. Draw the input, state, output and failure path.
- Which assumption does this toy implementation make that would break at production scale?
- How would you measure correctness, latency and failure recovery? Give one concrete test case for each.

## 7. Further study (primary references where possible)

- [Google SRE book](https://sre.google/sre-book/table-of-contents/)
- [Azure circuit breaker pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker)
- [FastAPI tutorial](https://fastapi.tiangolo.com/tutorial/)

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Advanced engineering analysis

A breaker prevents repeated work against an unhealthy dependency, but may amplify correlated traffic when all instances probe at once. Add randomized recovery, bounded half-open probes and meaningful error classification. The toy state is not thread-safe.

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Production reliability combines bounded resources, failure isolation, health indicators and safe releases. A rate limit caps arrivals; a concurrency limit caps active work; a queue limit caps backlog. Retries can amplify overload and worsen tail latency. SLOs are explicit user-visible objectives, not generic uptime claims.

### Predict before revealing the answer

**Question:** Arrival rate 120/s, service capacity 100/s. What happens to an unbounded queue in 30 seconds under constant rates?

<details><summary>Worked answer</summary>

Backlog grows by 20/s, about 600 requests (ignoring initial transient). Waiting time grows, and retries can further overload. Bound queue, reject or shed load, propagate deadlines, and measure goodput rather than just accepted requests.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
import time

class Breaker:
    def __init__(self,threshold=2,cooldown=10,clock=None):
        if threshold<1 or cooldown<0: raise ValueError("invalid policy")
        self.threshold,self.cooldown,self.clock=threshold,cooldown,clock or time.monotonic
        self.failures,self.opened=0,None
    def call(self,fn):
        if self.opened is not None and self.clock()-self.opened < self.cooldown: raise RuntimeError("circuit open")
        try: result=fn()
        except Exception:
            self.failures+=1
            if self.failures>=self.threshold: self.opened=self.clock()
            raise
        self.failures,self.opened=0,None
        return result
```

</details>

```bash
python scripts/check.py 17-production
python scripts/check.py 17-production --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Replay normal traffic, bursts and sustained overload with a virtual clock. Compare unbounded and bounded queues with load shedding; report accepted, completed within SLO, rejected, p95, queue peak and recovery time. Roll back on a predefined error-budget burn threshold, not an ad hoc mean.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
