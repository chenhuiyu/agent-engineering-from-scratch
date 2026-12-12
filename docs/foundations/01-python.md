# Python foundations: from a request to a reliable function

[中文讲义](01-python.zh-CN.md)

## In this reading

- [Part 1: What this is and why it matters; Objects and data structures](01-python.md)
- [Part 2: Mutable defaults and aliasing in the agent loop; Functions, contracts and exceptions; JSON is a boundary](01-python-part-2.md)
- [Part 3: Unit testing and injection; Complexity; Common failure modes; Practice](01-python-part-3.md)

This reading accompanies lessons 1–3. It assumes you can install Python but not that you have written backend services. Everything here is practiced in [Lesson 01](../../lessons/01-python-data/README.md), [Lesson 06](../../lessons/06-agent-loop/README.md) and [Lesson 13](../../lessons/13-harness/README.md); the validation and authorization points return in [Lesson 16](../../lessons/16-security/README.md).

New to these prerequisites? Start with the companion page [Python basics](../basics/python-basics.md), which explains variables, function calls and JSON objects in plain language with tiny examples, then come back here.

## What this is and why it matters

An agent is a loop: read a message, decide what to do, call a function (a "tool"), read the result, repeat. Every step of that loop is ordinary Python — a list of messages, a dict of arguments, a function that returns a value. Nothing in this reading is agent-specific magic; it is the small set of Python skills that the loop is built from, taught at the point where each one first bites.

Why it matters: the loop runs unattended. A human reading a wrong number can stop and ask; an agent that computes a price from `True` instead of `3` will happily act on it, and the error will be buried ten turns deep in a history list before anyone notices. So this reading is not about writing more Python — it is about writing Python whose failures are loud, whose data cannot be silently mutated by the next function in the chain, and whose tests can run without paying for a model call. If you can do that, the rest of the course is about what to put in the loop, not how to keep it from falling over.
![the agent loop in plain Python: a list of message dicts, a dict of tool arguments, and a function that returns a value.](../diagrams/mermaid/foundations-01-python-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["User message<br/>dict: role, content"] --> B["messages: list of dicts<br/>history keeps event order"]
    B --> C["Model decides<br/>the next step"]
    C --> D{"Tool call?"}
    D -- Yes --> E["args: dict<br/>e.g. order_id = A100"]
    E --> F["Function call<br/>returns a value"]
    F --> B
    D -- No --> G["Final answer<br/>appended to history"]
```
</details>

*Figure 1: the agent loop in plain Python: a list of message dicts, a dict of tool arguments, and a function that returns a value.*


## Objects and data structures

A variable is a name bound to an object. A list is an ordered collection; a dict maps keys to values. A set stores unique hashable elements. When an agent records its tool history, a list preserves event order; a set is useful for checking visited cursors; a dict carries the named arguments of a tool.

```python
messages = [{"role": "user", "content": "Where is my order?"}]
seen = set()
args = {"order_id": "A100"}
messages.append({"role": "assistant", "content": "Please provide an order ID."})
assert args.get("order_id") == "A100"
assert args.get("missing") is None
```

Assignment does not copy a mutable object. `b = a` means both names refer to the same object. A shallow copy duplicates only the outer container; nested objects remain shared. This matters when giving history to a model adapter or worker. Try:

```python
from copy import deepcopy
original = [{"content": "hello"}]
copy = deepcopy(original)
copy[0]["content"] = "changed"
assert original[0]["content"] == "hello"
```

### What copying a history actually costs

An agent loop that hands its full message history to a model adapter on every turn pays a copy cost on every turn. Measured on a 10,000-message history of short messages (each `{"role": ..., "content": ...}` with a 200-character body):

| Operation | Per call | Cost over 100 turns |
|---|---|---|
| Shallow copy (`list(history)`) | ~35 µs, ~80 KB of new pointers | ~3.5 ms total |
| Deep copy (`copy.deepcopy(history)`) | ~35 ms, rebuilds every nested dict and string | ~3.5 s total |

A shallow copy is cheap because it only duplicates the outer list; the inner dicts are still shared, so a worker that mutates a message dict mutates your history. A deep copy is safe but roughly 1,000× slower, and the cost grows linearly with history length: at 100,000 messages a deep copy is ~350 ms per turn, which starts to dominate a loop whose model call takes 1–2 s. The practical rule is: copy at the boundary where another component may mutate, shallow-copy for read-only sharing, and never deep-copy a history you only need to read. [Lesson 10](../../lessons/10-memory/README.md) returns to this when histories are persisted and reloaded.
![shallow vs deep copy on a 10,000-message history: about 1,000x apart in cost, and only the deep copy is safe from nested mutation.](../diagrams/mermaid/foundations-01-python-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TB
    A["History: 10,000 messages<br/>200-char bodies each"] --> B["Shallow copy<br/>list(history)"]
    A --> C["Deep copy<br/>copy.deepcopy(history)"]
    B --> D["35 microseconds per call<br/>80 KB of new pointers<br/>100 turns: 3.5 ms total"]
    C --> E["35 ms per call<br/>rebuilds every nested dict<br/>100 turns: 3.5 s total"]
    D --> F["About 1,000x cheaper<br/>but nested dicts still shared"]
    E --> G["Safe, but at 100,000 messages<br/>about 350 ms per turn"]
    F --> H["Rule: copy at the boundary<br/>where another component<br/>may mutate"]
    G --> H
```
</details>

*Figure 2: shallow vs deep copy on a 10,000-message history: about 1,000x apart in cost, and only the deep copy is safe from nested mutation.*


### Lookup costs, with numbers

Scanning a list of n records costs O(n); a dictionary lookup has average O(1) complexity under ordinary hash-table assumptions. The constants matter when the lookup sits inside a loop. For n = 10,000 tool-call records:

- Finding one record by scanning a list compares on average (n + 1) / 2 ≈ 5,000 entries; in the worst case 10,000.
- Finding it in a dict keyed by record ID costs about 1 hash and 1 comparison.
- Doing the scan once per turn for 100 turns costs ~500,000 comparisons; the dict costs ~100.

So keep an index: a dict from record ID to record, or from cursor to page, built once and updated as records arrive. Sorting n candidates costs O(n log n): sorting 10,000 candidates costs about 10,000 × log2(10,000) ≈ 133,000 comparisons, which is why you sort once and keep the result rather than re-sorting per turn. A cursor collector uses O(n) output memory and O(p) cursor memory for p pages. Stream results if the complete collection need not be in memory. Explain the difference between asymptotic complexity and wall-clock latency (network often dominates): an O(1) dict lookup that triggers a database round trip is slower than an O(n) scan of 100 items already in memory.

### Strings, bytes and encodings

Text the program handles is `str` (Unicode); text on the wire is `bytes`. The boundary is explicit: `"café".encode("utf-8")` gives 5 bytes, not 4 characters, because `é` is 2 bytes in UTF-8. The common mistakes are decoding with the wrong codec (mojibake) and slicing a byte string in the middle of a multi-byte character. Keep one rule: decode to `str` at the input boundary, work in `str` everywhere inside, encode to `bytes` only at the output boundary. JSON is always text, so `json.loads` expects `str` (or UTF-8 bytes); a model response that arrives as bytes must be decoded before parsing, and a `UnicodeDecodeError` is an input error, not a reason to retry.

```python
text = "café"
raw = text.encode("utf-8")
assert len(text) == 4 and len(raw) == 5
assert raw.decode("utf-8") == text
```

### Structured records: dataclasses

Once a record has more than two or three fields, a bare dict stops documenting itself. A dataclass gives the record named fields, a readable constructor and a value-based `__eq__`, for free:

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class ToolCall:
    id: str
    name: str
    arguments: str  # raw JSON text, validated at the boundary

call = ToolCall(id="c1", name="get_order", arguments='{"order_id": "A100"}')
assert call.name == "get_order"
```

`frozen=True` makes the record immutable, which removes a whole class of aliasing bugs: a frozen record handed to a worker cannot be mutated in place. Use immutable records for events (messages, tool calls, tool results) and mutable containers only for state you deliberately accumulate, such as the working history list itself. This is the same discipline [Lesson 06](../../lessons/06-agent-loop/README.md) uses for the agent loop's event log.
![the str/bytes boundary: decode on input, work in str, encode on output; records are frozen dataclasses.](../diagrams/mermaid/foundations-01-python-3.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["Bytes on the wire<br/>UTF-8: 5 bytes, not 4 chars"] --> B["Decode at the<br/>input boundary"]
    B --> C["Work in str<br/>everywhere inside"]
    C --> D["Encode at the<br/>output boundary"]
    D --> E["Bytes on the wire"]
    C --> F["Records: frozen dataclass<br/>ToolCall(id, name, arguments)<br/>immutable events, no aliasing"]
    B --> G["Wrong codec = mojibake<br/>slicing mid-character breaks"]
```
</details>

*Figure 3: the str/bytes boundary: decode on input, work in str, encode on output; records are frozen dataclasses.*


---

[Foundations index](README.md) · [Next: Part 2](01-python-part-2.md) →
