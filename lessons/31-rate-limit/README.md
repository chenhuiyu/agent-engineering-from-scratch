# Token bucket and admission control

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L4 · 60–120 min**

## 1. Theory, mathematics and trade-offs

Token bucket refills at r tokens per second up to capacity C: b(t)=min(C,b(t0)+r*(t-t0)). Accept work if available tokens cover its cost. It allows bursts unlike a fixed constant-rate gate. A distributed deployment must coordinate quota or partition it; this implementation is single-threaded.

Figure: a token bucket admits requests while tokens remain — when empty, excess requests are denied instead of queuing forever.

![Token bucket and admission control — diagram](../../docs/diagrams/mermaid/31-rate-limit.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Request arrives"] --> B["Tokens available?"]
    B -->|"yes"| C["Spend token"]
    B -->|"no"| D["Deny"]
    C --> E["Allow request"]
    F["Refill over time"] --> B
    D --> G["Retry after delay"]
```
</details>

## 2. Worked engineering example

Capacity 3, rate 2/s: consume 3 at t=0, reject at t=0, consume 1 at t=.5.

Figure: three takes at t=0 empty the bucket; the next take is rejected until the refill at t=0.5.

![Worked example: capacity 3, rate 2 per second](../../docs/diagrams/mermaid/31-rate-limit-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Capacity 3, rate 2/s"] --> B["t=0: take 1, take 1, take 1"]
    B --> C["Bucket empty"]
    C --> D["t=0: take 1, reject"]
    D --> E["t=0.5: refill +1 token"]
    E --> F["t=0.5: take 1, allow"]
    F --> G["b(t) = min(C, b(t0) + r*(t-t0))"]
```
</details>

## 3. Hands-on implementation contract

Implement Bucket(capacity,rate,now=0). take(cost,now) returns bool, refills using monotonic supplied timestamps, rejects invalid parameters.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 31-rate-limit --exercise
```

## 4. Advanced assignment

Compare per-user and global quotas, add bounded waiting queue, test overload and fairness.

Figure: a token bucket allows bursts up to capacity; a fixed gate does not. Distributed quota needs coordination or partitioning.

![Token bucket vs fixed-rate gate](../../docs/diagrams/mermaid/31-rate-limit-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Token bucket"] --> B["Bursts allowed up to C"]
    A --> C["Refills at rate r"]
    D["Fixed constant-rate gate"] --> E["No bursts"]
    D --> F["Steady rate only"]
    B --> G["Choose bucket for bursty agents"]
    E --> G
    C --> H["Distributed: coordinate or partition quota"]
    F --> H
```
</details>

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://sre.google/sre-book/handling-overload/

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

A token bucket accumulates tokens at rate r up to capacity C; admission consumes a token (or weighted cost). It allows bursts up to available tokens while limiting long-run arrivals. Use monotonic time and atomic accounting under concurrency. Rate limiting does not bound active requests or queues.

### Predict before revealing the answer

**Question:** Capacity5, refill2/s, initially full. Consume five at t0, then request one at .2s and .5s. Which passes?

<details><summary>Worked answer</summary>

At .2 only .4 tokens, reject; at .5 cumulative refill is1, accept assuming rejected attempt does not consume. Bucket never exceeds capacity. Use wait/reject policy and avoid negative time deltas.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
import math
class Bucket:
    def __init__(self,capacity,rate,now=0):
        if not all(map(math.isfinite,[capacity,rate,now])) or capacity<=0 or rate<=0: raise ValueError('policy')
        self.capacity=capacity; self.rate=rate; self.time=now; self.tokens=capacity
    def take(self,cost,now):
        if not all(map(math.isfinite,[cost,now])) or cost<=0 or now<self.time: raise ValueError('request')
        self.tokens=min(self.capacity,self.tokens+(now-self.time)*self.rate); self.time=now
        if self.tokens<cost: return False
        self.tokens-=cost; return True
```

</details>

```bash
python scripts/check.py 31-rate-limit
python scripts/check.py 31-rate-limit --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Virtual clock replay bursts, long idle periods, weighted jobs and simultaneous arrivals. Verify admitted work ≤ initial capacity+rT, no negative balances, idle cap. Compare fixed-window and bucket boundary bursts; combine with concurrency and queue caps; report rejections and goodput separately.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
