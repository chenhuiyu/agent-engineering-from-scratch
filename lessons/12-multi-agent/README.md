<!-- landing-page -->
# Multi-agent routing and handoffs

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 06–11, especially the agent loop (Lesson 06) and workflows (Lesson 07)

## What you will learn

- What a router, a handoff, an orchestrator, and a specialist are, and how they fit together.
- What travels with a handoff — a typed task and the relevant state — and what never does: unlimited privileges.
- How a visited set detects cycles and a hop budget bounds the work, and why both are needed.
- Why exactly one agent must own each side effect, and what happens when two agents can perform the same irreversible action.
- What multi-agent coordination costs: message cost, duplicated context, disagreement, and correlated errors.
- How to compare a routed design against a single-agent baseline at equal token and tool budgets, and why component count is not evidence.
- How to design a deterministic tie rule for disagreement, and what a handoff contract contains.
- What this lesson does not cover: nested model calls, live multi-agent frameworks, or production orchestration — the textbook names those as the next steps.
- How to test a handoff without any models: the routing contract is checkable from names and replies alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can explain why a handoff transfers a task, not authority.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `handoff(start, handlers, max_hops=4)` in [exercise.py](exercise.py): each handler returns `{"answer": string}` or `{"next": name}`; unknown names, cycles, and exhausted budgets raise `RuntimeError`.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 12-multi-agent

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 12-multi-agent --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: compare a single-agent baseline with routed specialists using task success, number of model calls, and latency — on identical task ids and equal total token and tool budgets.
The reference design is in the textbook, §12, Q5.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
