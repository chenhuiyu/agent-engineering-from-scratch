<!-- landing-page -->
# MCP and interoperability

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 06–10, especially tool calling (Lesson 05) and the agent loop (Lesson 06)

## What you will learn

- What a protocol standardizes between a client and a server, and what it deliberately does not guarantee.
- How JSON-RPC envelopes work: requests with ids, responses matched by id, result or error but never both, and notifications with no id.
- What MCP adds on top of JSON-RPC: initialization, capability negotiation, tools, resources, prompts, and transports.
- How to validate a response strictly — version, id presence and type, id equality, absence of error, presence of result — before returning anything.
- Why a discovered tool is not automatically trusted or authorized, and why server output is untrusted data.
- Why replies are correlated by id and never by arrival order, and what timeouts and cancellation must clean up.
- How initialization and capability negotiation gate tool calls, and what a complete client adds beyond the envelope.
- What this lesson does not cover: a full MCP client or server, transports, or authentication — the textbook names those as the next steps.
- How to test an envelope without a server: the validation contract is checkable from the dictionaries alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can explain why a response must be matched by id, never by arrival order.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `request(req_id, method, params=None)` and `result(response, req_id)` in [exercise.py](exercise.py): return a JSON-RPC 2.0 request dictionary and result, and reject malformed version, wrong ID, errors, or missing result with `ValueError`.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 11-mcp

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 11-mcp --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: use the official MCP SDK to implement a local read-only server; inspect initialization, discovery, and a tool call. Do not expose arbitrary shell execution.
The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
