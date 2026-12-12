<!-- landing-page -->
# End-to-end deadline propagation

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L4 · **Suggested time:** 90–180 min with the exercises · **Prerequisites:** Lessons 06 and 20, especially the agent loop and retries

## What you will learn

- What a deadline, a monotonic clock, remaining time, a local limit, and a reserve are, and how they fit together.
- How one shared deadline bounds the whole task, while per-call timeouts only bound the parts.
- How the remaining time is computed, and why a remaining time of zero means do not start.
- How retries share the same deadline instead of resetting it, and what the overshoot costs.
- Why the deadline must be read from a monotonic clock, not a wall clock.
- Why the cleanup reserve is subtracted after the minimum, not before it.
- What a deadline does not do: enforce itself, cancel remote work, or undo an effect.
- How a shared deadline, a per-call timeout, no timeout, and a circuit breaker compare.
- How to test a deadline calculation without any network: the timeout contract is checkable from the code alone.
- What happens when a call is cancelled after it was sent.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can compute a child's timeout from a deadline by hand.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `remaining(deadline, now, local_limit)` in [exercise.py](exercise.py): reject non-finite inputs and a negative local limit, and return the remaining time capped by the local limit and floored at zero.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 97-deadline-propagation

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 97-deadline-propagation --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: build a fake clock with nested sequential and parallel calls, and show that the total never exceeds the root deadline. The reference design is in the textbook, §12, Q5.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
