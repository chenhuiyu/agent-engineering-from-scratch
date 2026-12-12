# Streaming responses and event assembly

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L1 · 60–120 min**

## 1. Theory, mathematics and trade-offs

Transport chunks are not logical events; UTF-8 characters and JSON may straddle chunk boundaries. Streaming improves time to first token, not necessarily total time. Buffer partial records, bound memory, require an explicit completion signal, and do not execute partial tool arguments. SSE has its own framing; this lab uses newline-delimited JSON as a simpler protocol.

Figure: transport chunks are not events — buffer partial lines, decode only complete ones, and wait for the explicit done signal.

![Streaming responses and event assembly — diagram](../../docs/diagrams/mermaid/19-streaming.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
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
</details>

## 2. Worked engineering example

A UTF-8 character is split after its first byte, and the completion frame arrives with a preceding delta. Decode only complete lines.

Figure: the first byte arrives alone and waits in the buffer; only a complete line is decoded into a delta event, and the done frame ends the stream.

![A UTF-8 character split across chunks — diagram](../../docs/diagrams/mermaid/19-streaming-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant T as Transport
    participant B as Byte buffer
    participant D as Decoder
    T->>B: chunk 1: first byte of UTF-8 char
    B->>B: hold, line incomplete
    T->>B: chunk 2: rest of char plus newline
    B->>D: complete line only
    D-->>B: event delta
    T->>B: done true frame
    B->>D: final output
```
</details>

## 3. Hands-on implementation contract

Implement assemble(chunks, max_line=4096) for bytes NDJSON events {delta: string} and {done: true}. Return text, reject trailing events, missing done or oversize lines.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 19-streaming --exercise
```

## 4. Advanced assignment

Add a tool-call argument accumulator keyed by call ID and compare SSE framing from the official spec.

Figure: lines over max_line=4096 are rejected, events after done are rejected, and a stream that ends without done is rejected; partial tool arguments are never executed.

![Streaming failure modes — diagram](../../docs/diagrams/mermaid/19-streaming-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["assemble chunks, max_line 4096"] --> B["Buffer bytes, split on newline"]
    B --> C["Line over max_line?"]
    C -->|"yes"| D["Reject"]
    C -->|"no"| E["Parse NDJSON event"]
    E --> F["done true seen?"]
    F -->|"yes"| G["Events after done?"]
    G -->|"yes"| D
    G -->|"no"| H["Return assembled text"]
    F -->|"no"| I["More chunks?"]
    I -->|"no"| J["Reject: missing done"]
    I -->|"yes"| B
    K["Rule"] --> L["Never execute partial tool arguments"]
```
</details>

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://html.spec.whatwg.org/multipage/server-sent-events.html
