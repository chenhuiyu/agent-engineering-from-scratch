# Streaming: putting a response back together, one piece at a time

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 02 and 04, especially network framing and model outputs

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have assembled a streamed response from split bytes by hand and in code, and you will know exactly why decoding each chunk on its own fails. Second pass: Sections 5–9, then run the extension in [DEEP_DIVE.md](DEEP_DIVE.md) and change one variable at a time.

The mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the buffer will feel earned rather than arbitrary.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. The first word arrives before the sentence exists](#chapter-section-1)
- [2. Six words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the assembler](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: is a closed connection a finished response?](#chapter-section-6)
- [7. From code to a state machine](#chapter-section-7)
- [8. The mathematics of framing](#chapter-section-8)
- [9. The cost of showing the first word](#chapter-section-9)
- [10. NDJSON, SSE, and waiting for the whole thing](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. The first word arrives before the sentence exists

The network splits one JSON line across two chunks. Can the first chunk go straight to the JSON parser?

![Three-panel example: First fragment arrives — Only part of the line — Buffer it until a newline arrives. / The rest of the line arrives — Complete delta plus newline — Decode JSON and append its text. / Check for done — Complete only with done — A closed connection isn't enough.](../../docs/diagrams/textbook/19-mobile-example.svg)
**Figure 19.1.** A closed connection isn't enough.

Imagine you run a small chatbot. A user asks a question, and the model starts answering. In the old design, the program waits until the whole answer is ready, and only then shows anything. The user stares at a blank screen for seconds. In the new design, the program shows each piece as soon as it arrives: the first word appears quickly, then the next, then the next. The answer feels fast, even if the total time is the same.

That feeling is the whole point of streaming, and it is also the whole danger. The pieces do not arrive neatly. The network delivers bytes in chunks, and a chunk boundary can fall anywhere: in the middle of a word, in the middle of a JSON object, or in the middle of a single Chinese character. The receiver cannot assume that one chunk is one event, or that one event arrives in one chunk.

Consider a concrete case. The model wants to send the Chinese greeting "你好", two characters. In UTF-8, "你" is three bytes, `E4 BD A0`, and "好" is three bytes, `E5 A5 BD`. With the JSON framing, the first line of the stream is `{"delta":"你好"}`, 18 bytes long. Suppose the network delivers the first 12 bytes, then the remaining 21 bytes.

The first chunk ends after the first two bytes of "你", `E4 BD`. Those two bytes are not a character. They are not even decodable on their own. A program that decodes each chunk independently fails here, on real traffic, not on a contrived edge case.

- **A chunk is a transport accident.** Its boundaries are decided by the network, by buffers, and by timing. They carry no meaning about the content.
- **An event is a logical unit.** It is one complete line, one complete JSON object, one delta or one done signal. Only complete events can be decoded and acted on.
- **The done signal is the only finish line.** A closed connection is not a finish line. A quiet network is not a finish line. Only an explicit completion marker says the response is complete.

That distinction is the whole chapter, stated in advance. The rest of the chapter is about the buffer that enforces it, the limits that keep the buffer honest, and the failure modes that appear when any part of the contract is skipped.

> **Key idea.** Buffer bytes until you have a complete line, decode only complete lines, and trust only an explicit done signal. If you remember one sentence from this chapter, remember that one.

<a name="chapter-section-2"></a>

## 2. Six words that do all the work

Before any code, there are six ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every streaming bug will look like a network problem.

### chunk

A chunk is one delivery of bytes from the transport: one item of the `chunks` list the lab function receives. Here a chunk is measured in bytes, not in characters and not in events. A chunk can hold part of an event, a whole event, several events, or the tail of one event and the head of the next.

### frame

A frame is one complete line of the stream, ending with a newline byte. In this lab, a frame is one line of newline-delimited JSON, called NDJSON. The frame is the unit that can be parsed. Anything shorter than a frame is a partial record, and parsing it is an error, not an optimization.

![A byte stream cut into uneven chunks that reassemble into complete lines only at newline boundaries, with a half-finished line sitting in a buffer box labelled not yet a frame](../../docs/diagrams/textbook/19-chunks-to-lines.svg)
**Figure 19.2.** Uneven chunks, whole lines: the stream is cut into five uneven chunks, lines form only where a newline lands, and the half-finished tail sits in the buffer — not yet a frame. Section 2.

### event

An event is one parsed frame, and in this lab it has exactly one of two shapes: `{"delta": "..."}` or `{"done": true}`. Here `delta` is a string, a piece of the response text, and `done` is the boolean value `true`, the explicit completion marker. Any other shape is an invalid event.

### buffer

The buffer is the bytes received so far that do not yet form a complete frame. It grows when a chunk arrives and shrinks when a complete line is taken out of it. A buffer that is allowed to grow without a limit is a memory leak waiting for a slow sender.

### terminal marker

The terminal marker is the `done` event. It says the sender has finished, and no more deltas will follow. A stream that ends without one is incomplete, whatever else it contained. A delta after the terminal marker is a protocol violation.

### SSE

Server-Sent Events, or SSE, is the standard streaming format defined by the WHATWG HTML specification. It has its own framing: lines starting with `data:`, blank lines separating events, and optional event types and IDs. This lab uses the simpler NDJSON format instead, and the advanced assignment asks you to compare the two. Do not confuse the lab protocol with SSE; they share the ideas, not the bytes.

Notice what is missing from these definitions. There is no mention of a particular model, a particular network library, or a particular user interface. That is deliberate. Streaming assembly is an operation on bytes, not on models. You can understand all of it with 33 bytes and a pencil, no server, no API key, no account.

One more distinction, because it prevents a common confusion later: **streaming improves time to first token, not necessarily total time**. The first piece arrives sooner, so the user sees something sooner. The total time can be the same or even slightly longer, because framing and parsing add overhead. If someone tells you streaming made a model faster, ask whether they measured the first token or the whole response.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us assemble one stream by hand. Work it slowly, because every later section refers back to these bytes.

The stream is two lines. The first line is `{"delta":"你好"}`, and the second line is `{"done":true}`. Each line ends with a newline byte, `\n`, which is one byte. The whole stream, encoded as UTF-8, is 33 bytes long. The first line is 18 bytes, the second line is 13 bytes, and the two newline bytes bring the total to $18 + 1 + 13 + 1 = 33$.

Here 18 is the length of the first line in bytes, 13 is the length of the second line in bytes, and the two ones are the two newline bytes.

The test in [test_lab.py](test_lab.py) splits the stream after 12 bytes: `assemble([raw[:12], raw[12:]])`. The first chunk is 12 bytes long. Count what is inside it. The first 10 bytes are `{"delta":"`, which is the opening of the JSON object. Bytes 10 and 11 are `E4 BD`, the first two bytes of "你".

The third byte of "你", `A0`, is byte 12, and it sits in the second chunk. So the first chunk ends in the middle of a character, and it also ends in the middle of a line: there is no newline byte in it at all.

| Chunk | Bytes | Contents | Complete line? |
|---|---|---|---|
| 1 | 0–11, 12 bytes | `{"delta":"` plus `E4 BD` | No |
| 2 | 12–32, 21 bytes | `A0` plus the rest of "你好", then `{"done":true}` and newlines | Yes, two lines |

Walk through the assembly. The first chunk arrives and is appended to the buffer. The buffer holds 12 bytes and contains no newline, so nothing is decoded. Nothing is output. The program waits. The second chunk arrives and is appended. The buffer now holds all 33 bytes. The first newline is found, the first 18 bytes are taken out as a line, and the line decodes to the event `{"delta": "你好"}`.

The delta `"你好"` is appended to the output. The second newline is found, the next 13 bytes are taken out as a line, and the line decodes to the event `{"done": true}`. The done flag is set. The buffer is empty, the done flag is set, and the function returns `"你好"`.

Three things in this trace deserve attention.

First, **the split point does not matter**. The same 33 bytes, split after any number of bytes from 0 to 33, assemble to the same result. That is 34 different two-way splits, and the reference implementation returns `"你好"` for every one of them. It also returns `"你好"` when the stream arrives as a single chunk, and when it arrives one byte at a time. That property has a name — chunk-invariance — and Section 8 proves it.

Second, **the first chunk produces no output at all**. Twelve bytes arrived, and the correct response was silence. A program that tries to show progress from a partial line has nothing to show, because a partial line is not an event.

Third, **the boundary numbers are exact, and they matter**. The first line is 18 bytes, not 17 and not 19. The test checks that a line limit of 3 rejects the stream, and the hand check adds that a limit of 18 accepts it while a limit of 17 rejects it.

Those two numbers bracket the boundary exactly: a line is accepted when its length is at most the limit, and rejected when it is longer. If your implementation rejects a line of exactly the limit, or accepts a line one byte over it, the boundary is wrong.

> **Key idea.** The bytes decide; the chunks do not. If two deliveries carry the same bytes, they must produce the same events. If you remember one test from this chapter, remember that one.

<a name="chapter-section-4"></a>

## 4. Building the assembler

Here is the complete teaching implementation. It is sixteen lines long, and you should read every one of them, because there is nothing else hiding behind it — no network, no model, no hidden state.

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

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`buf=b''; out=[]; done=False` creates the three pieces of state. The buffer `buf` holds bytes that have arrived but do not yet form a complete line. The list `out` collects the delta strings in order. The flag `done` records whether the terminal marker has been seen. Everything the function knows lives in these three variables, and nothing else does.

`for chunk in chunks` processes one delivery at a time, in order. Order matters: the chunks are a sequence, and swapping two of them would produce a different byte stream. The loop never assumes anything about chunk sizes. A chunk can be empty, a chunk can hold several lines, and a chunk can hold half a character.

`buf+=chunk` appends the new bytes to the buffer. This is the only place bytes enter the system, and it is deliberately dumb: append everything, decide later. The decisions happen in the loop that follows.

`while b'\n' in buf` drains every complete line currently in the buffer. The condition is the heart of the design: a line is processed only when its terminating newline has arrived. A buffer with no newline is left alone, however many bytes it holds. That is why the first 12-byte chunk in Section 3 produced no output.

`line,buf=buf.split(b'\n',1)` takes the first complete line out of the buffer and keeps the rest. The `1` in the split means "split only at the first newline", so the remainder stays intact for the next iteration. The line itself does not include the newline byte, which is why its length is 18 bytes for the first line of the worked example, not 19.

`if len(line)>max_line or done: raise ValueError('invalid frame')` enforces two rules at once. The first rule is the line limit: a line longer than `max_line`, which defaults to 4096 bytes, is rejected. The check is strictly greater than, so a line of exactly `max_line` bytes is accepted and a line of one byte more is rejected.

The second rule is ordering: any line that arrives after the done marker is rejected, because the terminal marker means no more events will follow. The test checks the second rule: after the complete stream, one more delta line raises `ValueError`.

`event=json.loads(line.decode('utf8'))` decodes the line in two steps. First the bytes are decoded as UTF-8, which is why a line split inside a character is safe: decoding happens only after the whole line is present, so all three bytes of "你" are there together. Then the text is parsed as JSON. Invalid UTF-8 raises `UnicodeDecodeError` and invalid JSON raises `json.JSONDecodeError`. Both are subclasses of `ValueError`, so the function's error contract is a single exception type even though the failures have different causes.

`if not isinstance(event,dict): raise ValueError('event')` rejects any JSON value that is not an object. A JSON array, a bare string, or a bare number cannot be an event in this protocol, whatever its contents. The check is structural, and it comes before any inspection of the keys.

`if set(event)=={'delta'} and isinstance(event['delta'],str): out.append(event['delta'])` accepts the only valid delta shape: an object with exactly one key, `delta`, whose value is a string. The key set must be exactly `{'delta'}` — an object with both `delta` and `done` is rejected, and an object with `delta` and anything else is rejected too. The value must be a string: a delta of `1`, which the hand check confirms is rejected, is not text and cannot be appended to the output.

`elif set(event)=={'done'} and event['done'] is True: done=True` accepts the only valid terminal shape: an object with exactly one key, `done`, whose value is the boolean `true`. The check uses `is True`, not truthiness, so `{"done": 1}` is rejected: the number `1` is truthy, but it is not the boolean `true`, and the hand check confirms the function rejects it.

The same holds for `{"done": false}`, which is a well-formed object with the wrong value. Precision here is the point: the terminal marker must be exactly what the protocol says, not merely something that looks similar.

`else: raise ValueError('event')` rejects everything else. An object with an unknown key, an object with no keys, and an object with the right keys but the wrong value types all land here. There is no fallback, no guessing, and no partial acceptance.

`if len(buf)>max_line: raise ValueError('line limit')` bounds the buffer after each chunk. Without this line, a sender that never sends a newline could make the buffer grow forever. With it, the buffer is never longer than `max_line` bytes at a chunk boundary. The check runs after the line-draining loop, so it only ever sees a partial line, and a partial line longer than the limit is rejected as soon as it is detected.

`if buf or not done: raise ValueError('incomplete')` is the final gate. It rejects two different failures with one line. If `buf` is non-empty, the stream ended in the middle of a line: bytes arrived that never became an event. If `done` is false, the stream ended without a terminal marker: events arrived, but the sender never said it had finished. The test checks the second case directly: a single delta line with no done event raises `ValueError`. Both cases are incompleteness, and neither is a partial success.

`return ''.join(out)` joins the collected deltas in order and returns the assembled text. For the worked example it returns `"你好"`. For a stream with only a done event and no deltas, it returns the empty string `""`, which the hand check confirms: a done-only stream is complete, and its text is empty.

### Trying it with the worked cases

Run the cases from Section 3 through the function and check that the answers match your hand computation:

```python
raw = '{"delta":"你好"}\n{"done":true}\n'.encode()
assert assemble([raw[:12], raw[12:]]) == '你好'
assert assemble([raw]) == '你好'
assert assemble([bytes([b]) for b in raw]) == '你好'
```

Trace the third assertion: 33 one-byte chunks, each appended to the buffer in turn. Nothing is decoded until a newline arrives, which happens at the 19th byte and again at the 33rd byte. The result is the same `"你好"`. These assertions are the contract, written as checks. Run them with `python scripts/check.py 19-streaming --exercise`.

### What this code is not

This is not a network client. It takes a list of chunks that someone else delivered, and it never touches a socket. It is not a renderer, and it never shows partial text to a user. It is not a tool executor, and it never acts on a delta. It is a byte-to-text assembler with a completion contract: assembly decides what the text is, and something else decides what to do with it.

The extension in [DEEP_DIVE.md](DEEP_DIVE.md) asks you to build the next layer — a tool-call accumulator keyed by call ID — and that layer sits on top of this one, not inside it.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

An assembler that only works when the stream is clean is a demo. The interesting part of the design is the failure modes, because a production stream meets far more broken inputs than clean ones. There are seven failure modes in this chapter, and one silent danger outside the code.

**Missing done.** A stream that ends after its deltas, without a terminal marker, is incomplete. The function raises `ValueError('incomplete')`. The test checks exactly this: `assemble([b'{"delta":"a"}\n'])` raises `ValueError`. The deltas were fine. The JSON was fine. The stream is still rejected, because "the sender stopped talking" is not the same as "the sender finished".

**Trailing events after done.** A delta that arrives after the terminal marker is a protocol violation, and the function raises `ValueError('invalid frame')`. The test checks this too: the complete stream followed by one more delta line raises `ValueError`. The done marker is a promise that nothing follows. Breaking that promise is an error, not extra data to be quietly appended.

**Oversize lines.** A line longer than `max_line` is rejected, and a partial line longer than `max_line` is rejected as soon as the excess is detected. The test checks the coarse case: the 33-byte stream with `max_line=3` raises `ValueError`. The hand check refines the boundary: the first line is 18 bytes, so `max_line=18` accepts the stream and `max_line=17` rejects it. The boundary is exact, and it is worth testing exactly, because an off-by-one here is a limit that either blocks legitimate lines or admits oversized ones.

**Leftover bytes.** A stream that ends in the middle of a line leaves bytes in the buffer, and the final gate rejects it. The hand check confirms that `assemble([b'{"delta":"a"}'])` — a complete JSON object with no terminating newline — raises `ValueError('incomplete')`. The bytes are well-formed JSON. They are still not an event, because an event in this protocol is a line, and a line ends with a newline.

**Invalid JSON.** A line that is not JSON at all raises `json.JSONDecodeError`, which is a subclass of `ValueError`. The hand check confirms that `b'not json\n'` raises it. The function does not catch it, and it does not need to: the exception type already matches the function's error contract, and the caller sees one exception type for all malformed input.

**Wrong event shape.** An object with the wrong keys, the wrong value types, or extra keys is rejected with `ValueError('event')`. The hand check confirms four of these: `{"delta": 1}` is rejected because the delta is not a string, `{"delta": "a", "done": true}` is rejected because it has two keys, `{"done": false}` is rejected because the value is not `true`, and `{"done": 1}` is rejected because the number `1` is not the boolean `true`.

A JSON array such as `[1]` is rejected even earlier, by the not-a-dictionary check. Strictness is the point: an assembler that guesses what a malformed event meant is an assembler that executes things nobody authorized.

**Invalid UTF-8.** Bytes that are not valid UTF-8 raise `UnicodeDecodeError`, which is also a subclass of `ValueError`. The hand check confirms that a line containing the byte `0xFF` raises it. This failure can only happen on a complete line, because decoding happens only after the newline arrives — but a complete line can still contain bytes that are not valid UTF-8, and the function rejects it rather than replacing the bad bytes with a placeholder character.

> **Common mistake.** Decoding each chunk as soon as it arrives. The first chunk in Section 3 ends with the bytes `E4 BD`, which are two thirds of the character "你". Decoding them on their own raises `UnicodeDecodeError`, and replacing the error with a placeholder corrupts the text. The fix is the buffer: decode only complete lines, when all the bytes are present. If your implementation fails on the 12-byte split but passes on the single-chunk delivery, the decoding is happening in the wrong place.

**The silent danger: executing partial tool arguments.** Nothing in this code executes anything, and that is a deliberate boundary. But the next layer up — the tool-call accumulator in the extension — faces a danger this layer does not: a tool's JSON arguments can arrive in pieces, and a piece of an argument is not an argument.

A tool's JSON arrives in two pieces, `{"sku":` and `"A1"}`. Neither piece may invoke the tool. The pieces must be accumulated by call ID, parsed once complete, and validated for schema and authority before anything executes. A partial connection close is an incomplete response, not a success marker.

<a name="chapter-section-6"></a>

## 6. The hard question: is a closed connection a finished response?

So far the terminal marker has looked like a formality: the sender finishes, it sends `done`, the receiver returns the text. Now ask the uncomfortable question. The connection closes. No error, no warning, just silence. The deltas received so far form a perfectly readable sentence. Is the response finished?

No. A closed connection is not a completion signal. It is the absence of a signal. The sender may have finished and closed cleanly, or it may have crashed halfway, or the network may have dropped, or a proxy may have timed out. The receiver cannot tell these apart from silence alone, and that is exactly why the protocol has an explicit marker. The `done` event is the sender saying, in the protocol, "I finished". Silence is the sender saying nothing at all.

The same confusion appears in a subtler form. Suppose the deltas form a complete-looking answer: a sentence with a full stop, a JSON object with all its braces closed. Surely that is finished? It is not. Completeness is a property of the protocol, not of the text. A sentence can look finished and still be missing its final clause. Only the terminal marker settles the question, because only the terminal marker comes from the sender's knowledge of its own state.

There is a second, practical version of the same question. If streaming shows the first token sooner, does it make the whole response faster? The honest answer is that it makes the first token sooner, and that is all it promises. The total time — from request to done marker — can be the same, and it can be slightly longer, because each chunk must be framed, buffered, decoded, and parsed.

Streaming is a latency optimization for the first token, not a throughput optimization for the whole response. Measure the first event and the completion separately, and report both numbers. A system that reports only the total time cannot tell whether streaming helped at all.

Cancellation is the third member of this family, and it is the one people confuse with completion most often. A caller that cancels a stream is not saying the response finished. It is saying the response is no longer wanted. The correct handling is cleanup: stop reading, release the buffer, and record the stream as cancelled, not as completed. A cancelled stream recorded as a success is a lie in the logs, and lies in the logs become wrong decisions later.

> **Key idea.** Only the sender can say it finished, and only the protocol can carry that statement. Silence is not a statement. If you remember one warning from this chapter, remember that one.

<a name="chapter-section-7"></a>

## 7. From code to a state machine

Up to now we have talked about the assembler as code. It is useful to step back and describe it as a state machine, because the state machine makes the design's promises explicit — and explicit promises can be tested.

The assembler has four states, and every event in the code maps to exactly one transition:

| Event | Transition | Invariant |
|---|---|---|
| Chunk with no newline | BUFFERING → BUFFERING | Buffer holds a partial line, at most `max_line` bytes |
| Complete delta line | BUFFERING → BUFFERING | Delta appended in order; no event is decoded twice |
| Complete done line | BUFFERING → DONE | No further event is accepted after this one |
| Line after done | DONE → REJECTED | Terminal marker is final |
| Oversize line or buffer | BUFFERING → REJECTED | Bounded memory, no matter what the sender does |
| End of chunks, buffer non-empty or not done | BUFFERING → REJECTED | Incomplete is an error, never a partial success |
| End of chunks, buffer empty and done | BUFFERING → DONE | Return the joined text |

Read the invariant column as a list of promises. Each one is a property you can write a test for. "Buffer holds a partial line, at most `max_line` bytes" is a test: feed a sender that never sends a newline and check that the function rejects it instead of growing forever. "No event is decoded twice" is a test: feed a stream with two identical delta lines and check that both appear in the output, each exactly once. "No further event is accepted after done" is a test the lab already contains. "Incomplete is an error, never a partial success" is a test the lab already contains too. The state machine turns good intentions into checkable facts.

![A conveyor belt carrying puzzle pieces labelled with bytes, a worker picking up whole lines, and a green DONE flag](../../docs/diagrams/textbook/19-conveyor-lines.svg)
**Figure 19.3.** The worker picks up a piece only when it is a whole line; a half-piece stays on the belt, and a piece arriving after DONE is rejected. A delta is not done — DONE is done.

A second property of the machine deserves a second look: it is deterministic in the bytes, not in the chunks. The same byte sequence always produces the same output, whatever the chunking. That is chunk-invariance, and it is the property Section 8 proves. It matters because the network is allowed to re-chunk a stream at any time: a proxy can split a chunk, a buffer can merge two, and the receiver must not care. If your implementation's output depends on where the chunk boundaries fell, the implementation is wrong.

Production needs a few more states than this chapter's assembler. A stream can be CANCELED by its caller, and the assembler must stop promptly rather than draining one more chunk first. A tool call can be ACCUMULATING, where partial arguments are held by call ID until the protocol says they are complete — and that state must never transition to EXECUTING on a partial argument.

A long stream needs BACKPRESSURE, where the receiver tells the sender to slow down instead of letting its buffer grow. Exercise Q4 asks you to build the next step.

> **Common mistake.** Treating the text of a delta as proof that the response is complete. A delta that looks like a finished sentence is still a delta. The response is complete only when the done event arrives. Text about completion is not completion, and neither is a tidy-looking partial result.

<a name="chapter-section-8"></a>

## 8. The mathematics of framing

Everything so far has been about 33 bytes. Now step back and derive the mechanism from the beginning, because the derivation shows where each piece comes from — and where the guarantees stop.

Start with the byte sequence. Call the whole stream $B$, a sequence of $n$ bytes, where $n$ is the total length. In the worked example, $n = 33$. Call a chunking a partition of $B$ into consecutive pieces: the first chunk holds bytes $0$ to $k_1 - 1$, the second holds bytes $k_1$ to $k_2 - 1$, and so on.

Here $k_1, k_2, \ldots$ are the split points. A chunking is a choice of split points, and the network is free to choose any of them. There are $n + 1$ two-way splits of a stream of $n$ bytes — 34 for the worked example — and far more multi-way splits. The assembler's job is to return the same answer for all of them.

The proof of chunk-invariance is short. The buffer after processing any prefix of the chunks is exactly the suffix of $B$ after the last newline seen so far, because the buffer is only appended to and only drained at newlines, and the newlines in $B$ are fixed positions that do not depend on the chunking.

The lines taken out are therefore the same lines, in the same order, whatever the chunking. The events are a function of the lines, the output is a function of the events, and so the output is a function of $B$ alone. The chunking never appears in the argument.

Now the bounds, because they are what make the assembler safe to run. The buffer holds a partial line, checked after every chunk: if its length exceeds `max_line`, the function rejects the stream. So the buffer is at most `max_line` bytes long at every chunk boundary. With the default `max_line = 4096`, the buffer never holds more than 4096 bytes of unparsed input.

The output list holds the assembled text, which grows with the response itself. The total memory is therefore $O(\text{max\_line} + m)$, where $m$ is the length of the assembled text. Here $O$ is the usual asymptotic notation, `max_line` is the line limit in bytes, and $m$ is the output length in characters.

The time cost is linear too. Each byte is appended to the buffer once and taken out once, when its line is drained. The work per byte is constant, so the total work is $O(n)$, where $n$ is the total number of bytes in the stream. Here $O(n)$ means the cost grows linearly with the number of bytes $n$. There is no quadratic trap here: a naive implementation that re-scanned the whole buffer after every chunk would be quadratic in the number of chunks.

Finally, the boundary arithmetic, because it is the third piece and it is the one the tests check most directly. A line is accepted when its length is at most `max_line`, and rejected when its length is greater than `max_line`. The first line of the worked example is 18 bytes, so the boundary is between 17 and 18: `max_line = 18` accepts the stream, and `max_line = 17` rejects it.

The test checks a coarser version of the same boundary with `max_line = 3`. The two checks together pin the comparison down: it is a strict greater-than, not a greater-than-or-equal. If your implementation uses the wrong comparison, one of the two checks fails, and the failure tells you exactly which direction the boundary is off in.

![A ruler of 33 bytes with a split mark between byte 17 and byte 18, one side labelled max_line = 18 accepts and the other max_line = 17 rejects, with a strict greater-than sign on the boundary](../../docs/diagrams/textbook/19-line-limit.svg)
**Figure 19.4.** A ruler of 33 bytes, split between byte 17 and byte 18: max_line = 18 accepts, max_line = 17 rejects — the check is a strict >, not ≥. Section 8.

The honest summary of the mathematics is one paragraph: the output is a function of the byte sequence alone, because the buffer drains at fixed newline positions; the buffer is bounded by `max_line` and the output grows only with the answer; the work is linear in the bytes; and a line is accepted when its length is at most the limit. Everything else — SSE framing, tool-call accumulation, backpressure — is engineering built on these four facts.

<a name="chapter-section-9"></a>

## 9. The cost of showing the first word

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what streaming costs when the response is long.

Look again at the code. The output list grows by one entry per delta, and the final join copies every character once. But a real streaming interface does not wait until the end: it renders each delta as it arrives, so the user sees the text grow. Rendering per delta means the interface does work proportional to the number of deltas, not just to the number of characters.

A response delivered as a thousand tiny deltas costs a thousand render passes. A response delivered as ten large deltas costs ten. The chunking the sender chooses is therefore a performance decision, not just a transport accident.

There is a second cost, and it is the one people forget. Streaming adds framing overhead: the JSON braces, the newline bytes, the parse step per line. For the worked example the framing is $33 - 6 = 27$ bytes against 6 bytes of content, more than four times the text itself.

For a long response the framing is a small fraction, but for a short response streaming can cost more bytes than it saves in perceived latency. Measure both numbers — time to first token and total bytes — instead of assuming sooner is always cheaper.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-piece cost, repeated across a stream, becomes a structural problem. The response is also the same in both cases: do not just try harder. Change the structure — bound the buffer, decode only complete lines, batch the rendering, and measure the first event and the completion separately. That is what streaming engineering is.

<a name="chapter-section-10"></a>

## 10. NDJSON, SSE, and waiting for the whole thing

Three ways to deliver a response sit on the same spectrum, and choosing between them is easier once you have seen the assembler working. They differ in one thing: how much framing they add, and what that framing can express.

**Waiting for the whole response** sends nothing until the answer is complete, and then sends it all at once. It uses no framing at all, and it is the simplest design possible. Its weakness is latency: the user sees nothing until the last token is ready, and a slow generation looks like a dead program. Use it when the response is short, when the caller needs the whole answer before acting, or when the interface has nowhere to show partial text.

**NDJSON streaming**, the lab protocol, sends one JSON object per line, each terminated by a newline. It uses minimal framing, and it is easy to parse: split on newlines, decode, parse. Its weakness is expressiveness: it has no standard way to carry event types, IDs, or retry hints, and a consumer that wants those must invent its own conventions. The lab's two event shapes, delta and done, are exactly such a convention. Use it when you control both ends of the stream and the protocol is small.

**SSE streaming** is the standard format from the WHATWG HTML specification, and it is the primary reading for this chapter. It frames events with lines starting with `data:`, separates events with blank lines, and supports event types, IDs, and reconnection. Its weakness is complexity: the framing rules are longer, the parser must handle multi-line data fields and comment lines, and a naive line-splitter is not enough.

The advanced assignment asks you to compare SSE framing with the lab protocol from the specification itself: read the framing rules, do not guess them.

These three compose in practice: a non-streaming call is a stream with one event, and an SSE stream can carry NDJSON payloads inside its data fields. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start non-streaming when the caller needs the whole answer. Add NDJSON streaming when the user needs to see the first token soon and you control both ends. Move to SSE when the stream needs types, IDs, or reconnection across a boundary you do not control. Change one thing at a time, and measure the first event and the completion separately.

The common failure is the reverse: streaming everything by default, and then discovering that the framing overhead, the rendering cost, and the partial-state bugs cost more than the perceived latency ever saved. A short answer does not need a stream. Section 12, Q5, gives the experiment that replaces assuming with measuring.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real responses.

> **Misunderstanding 1 — "One chunk is one event."** No. A chunk is a transport delivery, and an event is a complete line. One chunk can hold half an event, a whole event, several events, or the tail of one event and the head of the next. The worked example proves it: the first 12-byte chunk holds no complete event at all, and the second 21-byte chunk holds two.

> **Misunderstanding 2 — "A closed connection means the response finished."** No. A closed connection means the sender stopped talking. It may have finished, crashed, or been cut off, and silence cannot distinguish those. Only the explicit done event says the response is complete. Section 6 is the full version of this warning.

> **Misunderstanding 3 — "Streaming makes the model faster."** No. Streaming makes the first token visible sooner. The total time can be the same or slightly longer, because framing and parsing add overhead. Measure the first event and the completion separately, and report both numbers.

> **Misunderstanding 4 — "Each chunk can be decoded on its own."** No. A chunk can end in the middle of a UTF-8 character, as the 12-byte split does: the bytes `E4 BD` are two thirds of "你" and are not decodable alone. Decode only complete lines, when all the bytes are present.

> **Misunderstanding 5 — "A partial tool argument is enough to act on."** No. A tool's JSON arguments can arrive in pieces, and a piece of an argument is not an argument. Accumulate by call ID, wait for protocol completion, parse once complete, and validate schema and authority before executing. A partial argument that triggers a tool call is a bug that spends real money or changes real state.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing bytes by hand before trusting code.

### Q1 · Beginner: trace the split

**Question.** The stream is `{"delta":"你好"}\n{"done":true}\n`, 33 bytes, split after 12 bytes. What does the first chunk contain, what does the buffer hold after it, and what is the final result? Here the first chunk is `raw[:12]` and the second is `raw[12:]`.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The first 10 bytes are `{"delta":"`. Bytes 10 and 11 are `E4 BD`, the first two bytes of "你". The third byte, `A0`, is byte 12, in the second chunk. The first chunk contains no newline, so nothing is decoded and the buffer holds all 12 bytes.

The second chunk arrives, the buffer holds all 33 bytes, and the draining loop takes out the first line of 18 bytes, decodes the delta `"你好"`, then takes out the second line of 13 bytes and sets the done flag. The buffer is empty, done is set, and the function returns the joined text.

**Answer.** The first chunk holds `{"delta":"` plus two thirds of "你", the buffer holds 12 undecodable bytes after it, and the final result is `"你好"`.

**What this teaches.** A chunk with no newline is not a failed delivery. It is a normal delivery, and the correct response is to wait. If your implementation tries to decode it, it fails on real traffic, not on an edge case.

</details>

### Q2 · Calculation: the line limit boundary

**Question.** The first line of the worked stream is 18 bytes long. For which values of `max_line` does the stream assemble successfully, and what does the test check with `max_line=3`? Here `max_line` is the line limit in bytes.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** A line is accepted when its length is at most `max_line`, and rejected when it is greater than `max_line`. The first line is 18 bytes, so `max_line=18` accepts the stream and `max_line=17` rejects it. The second line is 13 bytes, so it is accepted whenever the first line is.

The test uses `max_line=3`, which is far below both line lengths, so the very first line is rejected with `ValueError('invalid frame')`. The two checks together pin the comparison down: it is a strict greater-than. A limit of 18 and a limit of 17 differ by one byte, and the outcome differs too.

**Answer.** The stream succeeds when `max_line` is at least 18, and fails when it is 17 or less. The test's `max_line=3` rejects the first line immediately.

**What this teaches.** Boundary conditions are worth testing exactly, not approximately. An off-by-one in a limit is a limit that either blocks legitimate traffic or admits oversized input, and the only way to catch it is to test both sides of the boundary.

</details>

### Q3 · Coding: implement and test the assembler

**Question.** Implement `assemble(chunks, max_line=4096)` and add tests for the happy path, one boundary case, and one failure case.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): append each chunk to a buffer, drain complete lines, decode and validate each event, enforce the line limit and the done ordering, and reject an incomplete stream at the end. The tests in [test_lab.py](test_lab.py) check the 12-byte split, the missing done case, the `max_line=3` case, and the trailing delta after done. Add a boundary test of your own: a done-only stream must return the empty string, because it is complete and its text is empty.

```python
def test_done_only(self):
    assert assemble([b'{"done":true}\n']) == ''
```

Trace it: the line is 13 bytes, under the limit, and it decodes to the done event. The done flag is set, the buffer is empty, and the final gate passes. The output list is empty, so the join returns `''`. A complete stream with no deltas is a legitimate result, not an error.

**What this teaches.** The final gate checks two things — an empty buffer and a set done flag — and they are independent. A test that only checks the happy path cannot catch an implementation that forgets either half. Negative tests — tests that something *must* fail — are how you prove each half works.

</details>

### Q4 · Intermediate: the split tool call

**Question.** A tool's JSON arrives in two pieces: `{"sku":` and `"A1"}`. Should either piece invoke the tool? Here the pieces are fragments of one JSON argument object, not complete events.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** No. Neither piece is a complete argument, and neither piece can be validated: the first piece is not even valid JSON, and the second piece is a fragment with no key. The correct handling is to accumulate by call ID — the identifier that says which tool call the fragments belong to — and wait for the protocol to say the arguments are complete.

Then decode the UTF-8 incrementally, parse once complete, and validate the schema and the caller's authority before executing. A partial connection close during accumulation is an incomplete response, not a success marker, and the accumulated fragments must be discarded, not executed.

**Answer.** No. Accumulate by call ID, wait for protocol completion, parse once complete, validate schema and authority, and only then execute.

**What this teaches.** The assembler's contract — complete frames only — extends to the next layer. A tool call is a frame of a larger kind, and the same rule applies: incomplete input is not input yet. The difference is the stakes: a partial delta corrupts text, and a partial tool call changes the world.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that a streaming assembler actually works, rather than merely working on one convenient split?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Replay the same byte stream split at every possible boundary: all 34 two-way splits of the 33-byte worked stream, the single-chunk delivery, and the byte-by-byte delivery. Assert the same events for every legal split, and assert the same assembled text. Then interleave two tool calls, duplicate the terminal event, and cancel mid-message.

Assert no partial execution, stable completed events, bounded buffers, and cleanup after cancellation. Measure the first event and the completion separately, not just the total latency: report time to first token and time to done as two numbers, so that a streaming change can be judged on what it actually improves.

**Limits.** Replaying a frozen byte stream establishes mechanism behavior, not live-network quality. A real network can delay, duplicate, or truncate, and a frozen replay cannot show how the assembler behaves under a proxy that merges chunks or a sender that stalls between lines. A replay that passes on frozen bytes is a necessary check, not a sufficient one. State these limits in the report, and do not present replay numbers as evidence about a live service.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A chunk is a transport delivery and an event is a complete line, and the two have nothing to do with each other: a chunk can hold half an event, and an event can span many chunks. Buffer bytes until a newline arrives, decode only complete lines, and trust only the explicit done event — a closed connection is silence, not completion.

The line limit bounds the buffer at `max_line` bytes, the output grows only with the answer, and the work is linear in the bytes. The result is a function of the byte sequence alone, which is why all 34 two-way splits of the worked stream, the single-chunk delivery, and the byte-by-byte delivery all return `"你好"`.

A partial tool argument must never execute, whatever it looks like. And streaming makes the first token sooner, not the whole response faster, so measure the first event and the completion as two separate numbers.

**Self-check.** Can you trace the 12-byte split by hand, and say which bytes of "你" fall on each side? Can you explain why a stream that ends without done is incomplete even when its deltas form a finished sentence? Can you write a new assertion, add it to the tests, and show it failing on an incorrect implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 19-streaming --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into tool-call accumulation, SSE framing, and a layered research experiment. Lesson 20 turns to what happens when the call itself fails — the point where the response never arrives at all, and the program must decide whether to try again.

[//]: # (Primary reading: WHATWG HTML Standard, Server-Sent Events, https://html.spec.whatwg.org/multipage/server-sent-events.html — recorded 2026-12-13; the lab uses NDJSON, and the SSE specification is the comparison point for the advanced assignment.)
