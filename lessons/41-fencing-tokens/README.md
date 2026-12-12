# Worker leases and fencing tokens

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../40-deterministic-replay/README.md)

**L4 · 90–150 minutes · standard-library Python**

## 1. Why this matters and how it works

A worker can pause longer than its lease, then resume after another worker has acquired the task. A lock alone cannot prevent this stale worker from writing to a downstream resource. Each new lease receives a monotonically increasing fencing token; the protected resource rejects writes from a token older than one it has already accepted. The resource must enforce the token atomically with the write. The simulation uses caller-supplied monotonic time, a single coordinator and a sink. It does not implement consensus, and fencing is not a substitute for idempotency.

## 2. Worked example

A acquires token 1 at t=0, expires at t=5. B gets token 2 at t=5 and writes. A resumes and attempts a write with token 1; the sink rejects it. Before B's token reaches the sink, the sink cannot infer expiry by fencing alone.

## 3. Implementation lab

Implement Lease.acquire(now, ttl) returning increasing integer tokens or None if a lease is active, and Sink.write(token,value) accepting only positive tokens >= highest previously accepted token. Both are single-threaded simulations.

Read the [tests](test_lab.py) and implement [exercise.py](exercise.py) before inspecting [solution.py](solution.py).

```bash
python scripts/check.py 41-fencing-tokens --exercise
python scripts/check.py 41-fencing-tokens
```

## 4. Failure-driven advanced assignment

Create a fault schedule with clock jumps and worker pauses. Replace the coordinator with a transactional counter and make sink updates atomic. Discuss external APIs that cannot check fencing tokens and how to reconcile them.

## 5. Mastery check

Submit the passing tests, at least one original counterexample, an experiment or failure trace, and a short design review explaining assumptions, trade-offs and limitations. Distinguish what the code proves from production guarantees it does not provide.

## 6. Primary reading

- https://redis.io/docs/latest/reference/patterns/distributed-locks/

Read the primary source and compare its production contract with the teaching implementation; record the version or access date.
