<!-- landing-page -->
# Streaming responses and event assembly

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 02 and 04, especially network framing and model outputs

## What you will learn

- What a chunk, a frame, an event, a buffer, a terminal marker, and SSE are, and how they fit together.
- How to assemble a streamed response from split bytes by buffering until a complete line arrives.
- Why a transport chunk is not a logical event, and why the result must not depend on where chunks split.
- Why only an explicit done signal says a response is finished, and why a closed connection does not.
- How the line limit bounds the buffer, and what happens to oversize lines, trailing events, and missing done signals.
- Why partial tool arguments must never execute, and what accumulation by call ID means.
- How streaming changes time to first token without necessarily changing total time.
- What production adds on top of the teaching assembler: tool-call accumulation, SSE framing, cancellation, and backpressure.
- What this lesson does not cover: executing tools or rendering partial text — the textbook names those as the next steps.
- How to test an assembler without any network: replaying the same bytes under every split is checkable from the bytes alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can trace a split byte stream by hand.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `assemble(chunks, max_line=4096)` in [exercise.py](exercise.py): it joins NDJSON events `{"delta": string}` and `{"done": true}`, returns the assembled text, and rejects invalid or incomplete streams with `ValueError`.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 19-streaming

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 19-streaming --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: add a tool-call argument accumulator keyed by call ID, and compare SSE framing from the official specification with the lab's NDJSON protocol.
The reference design is in the textbook, §12, Q4–Q5.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
