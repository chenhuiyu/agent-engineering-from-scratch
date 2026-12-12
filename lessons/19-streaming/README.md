# Streaming responses and event assembly

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L1 · 60–120 min**

## 1. Theory, mathematics and trade-offs

Transport chunks are not logical events; UTF-8 characters and JSON may straddle chunk boundaries. Streaming improves time to first token, not necessarily total time. Buffer partial records, bound memory, require an explicit completion signal, and do not execute partial tool arguments. SSE has its own framing; this lab uses newline-delimited JSON as a simpler protocol.

Figure: transport chunks are not events — buffer partial lines, decode only complete ones, and wait for the explicit done signal.

```mermaid
graph LR
    A["Token chunks"] --> B["Buffer bytes"]
    B --> C["Complete line?"]
    C -->|"no"| B
    C -->|"yes"| D["Decode event"]
    D --> E["Partial render"]
    E --> F["Done signal?"]
    F -->|"no"| B
    F -->|"yes"| G["Final output"]
```

## 2. Worked engineering example

A UTF-8 character is split after its first byte, and the completion frame arrives with a preceding delta. Decode only complete lines.

## 3. Hands-on implementation contract

Implement assemble(chunks, max_line=4096) for bytes NDJSON events {delta: string} and {done: true}. Return text, reject trailing events, missing done or oversize lines.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 19-streaming --exercise
```

## 4. Advanced assignment

Add a tool-call argument accumulator keyed by call ID and compare SSE framing from the official spec.

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://html.spec.whatwg.org/multipage/server-sent-events.html
