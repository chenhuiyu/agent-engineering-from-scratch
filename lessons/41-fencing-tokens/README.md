<!-- landing-page -->
# Worker leases and fencing tokens

[中文讲义](README.zh-CN.md) · [Previous lesson](../40-deterministic-replay/) · [Course home](../../README.md) · [Next lesson](../42-authority-boundaries/)

**Level:** L4 · **Suggested time:** 90–150 minutes · **Prerequisites:** Lesson 40, especially deterministic replay and event ordering

## Read the full chapter

Start here: **[Textbook: Fencing tokens — a lease is permission, a token is proof](TEXTBOOK.md)** — the complete book-style chapter. It starts from a worker that sleeps through its own lease expiry and overwrites a newer result, defines the five ideas the chapter rests on (lease, fencing token, monotonic clock, sink, stale write), builds one lease coordinator and one sink line by line, measures the window fencing cannot see, proves the safety property it does provide, and ends with exercises and full solutions. ([中文完整教材](TEXTBOOK.zh-CN.md))

After this lesson you will be able to stop a stale worker at the resource, explain why the check must live in the sink, and say exactly what fencing does and does not guarantee — see Done when below.

First pass: Sections 1–4, then the lab; second pass: Sections 5–9, then the advanced assignment in the deep dive — the mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does.

![Lease, token, sink: how fencing stops stale writes](../../docs/diagrams/mermaid/41-fencing-tokens-1.svg)
*Figure: each lease gets a higher token; the sink accepts only tokens at or above the highest it has seen.*

## Chapter map

1. A question that needs a fence
2. Five words that do all the work
3. One complete run, step by step
4. Building the lease and the sink
5. Everything that can go wrong
6. The hard question: what can fencing not see?
7. From code to a state machine
8. The mathematics of the token order
9. The cost of fencing
10. Three ways to stop a stale worker
11. Five misunderstandings
12. Worked exercises with full solutions
13. Summary and next step

## Hands-on lab

Implement `Lease.acquire(now, ttl)` and `Sink.write(token, value)` in [exercise.py](exercise.py). `acquire` returns increasing integer tokens, or `None` while a lease is active; `write` accepts only positive tokens at or above the highest previously accepted token. Both are single-threaded simulations. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py) first, write down the inputs, outputs, invariants and error paths, and implement the contract without copying the reference solution. Python standard library only.

```bash
# From the repository root — run the reference checks
python scripts/check.py 41-fencing-tokens
# Check your implementation against the acceptance tests
python scripts/check.py 41-fencing-tokens --exercise
```

After finishing, compare with [solution.py](solution.py) and explain why each branch exists.

**Stretch:** create a fault schedule with clock jumps and worker pauses. Replace the coordinator with a transactional counter and make sink updates atomic.

## Done when

- [ ] I can explain what fencing guarantees and what it does not.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Links

- **Textbook:** [English](TEXTBOOK.md) · [中文](TEXTBOOK.zh-CN.md)
- **Lab:** [Exercise](exercise.py) · [Solution](solution.py) · [Tests](test_lab.py)
- **More:** [Deep dive](DEEP_DIVE.md)
- **Further reading:** [Redis distributed locks](https://redis.io/docs/latest/reference/patterns/distributed-locks/)
