<!-- landing-page -->
# Security, permissions and human approval

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 05–06 and 13–15, especially tool calling, the agent loop, and observability

## What you will learn

- What data, authorization, policy, approval, and audit are, and how they fit together.
- Why retrieved text, tool output, and memory are data, never authorization.
- How to decide authorization from actor, action, arguments, and approval — before any tool runs.
- Why unknown actions fail closed, why argument keys must match exactly, and why an approval must match actor, action, and exact arguments all at once.
- What a dictionary approval represents, and what production adds: expiry, single use, and a trusted server-side store.
- Why a prompt instruction and a content filter are not boundaries, and where enforcement belongs.
- How to measure a policy: the deny rate on a systematic case matrix, and what flips when a binding is dropped.
- What this lesson does not cover: identity verification, a real approval store, or a production authorization service — the textbook names those as the next steps.
- How to test a policy without any tools: the decision rule is checkable from the inputs alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can trace a stale approval through the policy and say which comparison denies it.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `allowed(actor, action, args, approval=None)` in [exercise.py](exercise.py): only `read_order` and `change_address` exist; both require `args.owner == actor`; `change_address` also requires an exact approval `{actor, action, args}`. Unknown actions fail closed.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 16-security

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 16-security --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: write negative tests for cross-tenant access, stale approvals, argument changes, and replay. Implement one-time approvals in a trusted local database.
The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
