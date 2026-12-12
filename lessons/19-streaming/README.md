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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Streaming emits events before an entire response finishes. A transport chunk may split an event or UTF-8 sequence; a semantic token is not a network packet. Accumulate complete frames, track tool-call IDs and validate final arguments before executing. Cancellation and terminal markers are separate from connection closure.

### Predict before revealing the answer

**Question:** A tool's JSON arrives in two pieces: {"sku": and "A1"}. Should either piece invoke the tool?

<details><summary>Worked answer</summary>

No. Accumulate by call ID and wait for protocol completion, decode UTF-8 incrementally, parse once complete, validate schema and authority. A partial connection close is an incomplete response, not a success marker.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
import json
def assemble(chunks,max_line=4096):
    buf=b''; out=[]; done=False
    for chunk in chunks:
        buf+=chunk
        while b'\n' in buf:
            line,buf=buf.split(b'\n',1)
            if len(line)>max_line or done: raise ValueError('invalid frame')
            event=json.loads(line.decode('utf8'))
            if not isinstance(event,dict): raise ValueError('event')
            if set(event)=={'delta'} and isinstance(event['delta'],str): out.append(event['delta'])
            elif set(event)=={'done'} and event['done'] is True: done=True
            else: raise ValueError('event')
        if len(buf)>max_line: raise ValueError('line limit')
    if buf or not done: raise ValueError('incomplete')
    return ''.join(out)
```

</details>

```bash
python scripts/check.py 19-streaming
python scripts/check.py 19-streaming --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Replay the same byte stream split at every possible boundary, interleave two tool calls, duplicate terminal events and cancel mid-message. Assert no partial execution, stable completed events, bounded buffers and cleanup. Measure first event and completion separately, not just total latency.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
