# Python foundations: from a request to a reliable function

[中文讲义](01-python.zh-CN.md)

This reading accompanies lessons 1–3. It assumes you can install Python but not that you have written backend services. Everything here is practiced in [Lesson 01](../../lessons/01-python-data/README.md), [Lesson 06](../../lessons/06-agent-loop/README.md) and [Lesson 13](../../lessons/13-harness/README.md); the validation and authorization points return in [Lesson 16](../../lessons/16-security/README.md).

New to these prerequisites? Start with the companion page [Python basics](../basics/python-basics.md), which explains variables, function calls and JSON objects in plain language with tiny examples, then come back here.

## What this is and why it matters

An agent is a loop: read a message, decide what to do, call a function (a "tool"), read the result, repeat. Every step of that loop is ordinary Python — a list of messages, a dict of arguments, a function that returns a value. Nothing in this reading is agent-specific magic; it is the small set of Python skills that the loop is built from, taught at the point where each one first bites.

Why it matters: the loop runs unattended. A human reading a wrong number can stop and ask; an agent that computes a price from `True` instead of `3` will happily act on it, and the error will be buried ten turns deep in a history list before anyone notices. So this reading is not about writing more Python — it is about writing Python whose failures are loud, whose data cannot be silently mutated by the next function in the chain, and whose tests can run without paying for a model call. If you can do that, the rest of the course is about what to put in the loop, not how to keep it from falling over.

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

## Mutable defaults and aliasing in the agent loop

Two aliasing traps recur in agent code. The first is the mutable default argument: `def run(history=[])` shares one list across every call, so turn 2 of a fresh conversation silently inherits turn 1's history. The second is handing the loop's live history list to a component that appends to it — a "summary" step that appends its own summary message, or a worker that trims old messages in place. Both produce the same symptom: history that grows or changes when nobody asked it to.

```python
def run_turn(history=None, new_message=None):
    history = list(history) if history is not None else []
    history.append(new_message)
    return history

h1 = run_turn(None, {"role": "user", "content": "hi"})
h2 = run_turn(None, {"role": "user", "content": "hi"})
assert len(h1) == 1 and len(h2) == 1  # no shared state
```

The fix is the same in both cases: never use a mutable object as a default argument, and copy at the boundary where ownership changes hands. If a function receives a history it does not own, it copies before mutating; if it returns a history, the caller owns the returned list. Write the ownership rule in a one-line comment wherever a history crosses a function boundary.

## Functions, contracts and exceptions

A function takes arguments and returns an outcome. Type hints improve readability and enable static analysis, but Python generally does not enforce them at runtime. Validate untrusted inputs at a boundary. Prefer small functions with explicit data dependencies so tests can inject fake services.

```python
def price(quantity: int, unit_price: int) -> int:
    if type(quantity) is not int or quantity < 0:
        raise ValueError("quantity must be a nonnegative integer")
    return quantity * unit_price
```

`bool` is a subclass of `int`, so strict JSON integer checks sometimes use `type(value) is int`. This is not pedantry: a model that emits `{"quantity": true}` has produced a JSON boolean, and `True * 100` silently evaluates to `100` in Python because `True == 1`. A validator that uses `isinstance(value, int)` accepts it; one that uses `type(value) is int` rejects it. At a trust boundary, reject it — the model meant a boolean, or the schema is wrong, and either way a price computed from `True` is a bug that passes every happy-path test.

Catch errors narrowly: invalid input should not be confused with a network outage or programming bug. `finally` is useful for cleanup even when exceptions occur. A `with` block manages resource lifetime, e.g. opening a file. The exception hierarchy is the contract: raise `ValueError` for bad input, let `KeyError`/`TypeError` surface programming mistakes, and never catch bare `Exception` and return a success value — that is how a failed tool call becomes a fabricated tool result in the agent's history. [Lesson 16](../../lessons/16-security/README.md) builds on this: a swallowed exception at the authorization boundary is a security hole, not a robustness win.

```python
def read_first_line(path):
    with open(path, encoding="utf-8") as f:
        return f.readline().strip()
```

## JSON is a boundary

JSON values are objects, arrays, strings, numbers, booleans and null. Python uses `True`, `False`, `None`; JSON uses `true`, `false`, `null`. `json.loads` parses, `json.dumps` serializes. Parsing does not validate business rules. A correctly formed JSON object may still request an unauthorized action.

```python
import json
request = json.loads('{"order_id":"A100"}')
assert request == {"order_id": "A100"}
assert json.loads(json.dumps(request)) == request
```

Parsing is only step one. A boundary validator checks, in order: (1) the text parses as JSON; (2) the top-level value has the expected shape (object, not list); (3) every required field is present; (4) every field has the expected type, with `bool` excluded from integers; (5) string lengths and numeric ranges are within limits; (6) the requested action is authorized for the authenticated actor. Step 6 is not a schema question — no JSON schema can express "may this user read that order" — and conflating the two is the most common authorization bug in tool-calling agents. Schema validation answers "is this well-formed"; authorization answers "may this actor do this", and it needs the actor's identity from authentication, never from a model-generated argument.

```python
def validate_order_request(raw, actor):
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"malformed JSON: {exc}") from exc
    if not isinstance(data, dict) or type(data.get("order_id")) is not str:
        raise ValueError("order_id must be a string")
    if not data["order_id"].startswith(actor + ":"):
        raise PermissionError("order belongs to another user")
    return data["order_id"]
```

Two JSON details that bite in practice: `json.dumps` of a `float` like `0.1` round-trips, but very large integers lose precision if a downstream consumer parses them as IEEE-754 doubles (JavaScript's `Number` is exact only up to 2^53 ≈ 9.0 × 10^15), so IDs should be strings; and `json.loads` accepts `NaN` and `Infinity` by default even though they are not valid JSON — pass `parse_constant` to reject them if a strict parser matters.

The whole flow looks like this:

```mermaid
flowchart LR
    A["JSON text from model or user"] --> B["json.loads: parse"]
    B --> C{"Shape and types valid?"}
    C -- No --> D["Reject with ValueError"]
    C -- Yes --> E{"Actor authorized?"}
    E -- No --> F["Reject with PermissionError"]
    E -- Yes --> G["dict of validated arguments"]
    G --> H["Function call: price(3, 100)"]
    H --> I["Return value recorded in history"]
```

*Figure 1: a JSON message becomes a function call only after parsing, shape validation and authorization — in that order.*

## Unit testing and injection

A deterministic test verifies a contract. Inject a dependency rather than making a live API request in every test:

```python
def order_status(fetch, order_id):
    return fetch(order_id)["status"]

assert order_status(lambda _: {"status": "shipped"}, "A100") == "shipped"
```

Test happy paths, missing fields, wrong types, empty input and failures. Prefer assertions with informative expected and actual values. Standard-library `unittest` supports fixtures and exception assertions. Later distinguish pure unit tests, integration tests and end-to-end evals.

### How many tests is enough: a test matrix

Count the matrix before writing it. For a tool-argument validator with 3 argument shapes (valid, missing field, wrong type), 2 roles (owner, stranger) and 2 transports (well-formed JSON, malformed JSON), the full cross product is 3 × 2 × 2 = 12 cases — small enough to enumerate exhaustively, and the enumeration is the point: the case "stranger + valid shape" is the authorization test, and it is the one people forget. For a pagination collector with 4 page shapes (normal, empty page, repeated cursor, missing cursor) × 3 outcomes (success, 429, timeout), that is 12 cases; add a 5th page shape (expired cursor) and it becomes 15. When the matrix exceeds ~30 cases, stop enumerating by hand and switch to property-style checks (e.g. "the collector never returns a duplicate ID" over randomized page sequences) or table-driven tests with one row per case.

Inject more than the network: inject the clock and the random-number generator too. A retry test that sleeps for real takes seconds and flakes under load; a test that injects a fake clock and a seeded `random.Random(42)` runs in milliseconds and is deterministic. [Lesson 03](../../lessons/03-async-resilience/README.md) and [Lesson 13](../../lessons/13-harness/README.md) both depend on this: the harness replays recorded tool results instead of calling live services, which is dependency injection at the level of the whole agent run.

```python
import unittest

class TestPrice(unittest.TestCase):
    def test_bool_is_not_an_int(self):
        with self.assertRaises(ValueError):
            price(True, 100)

    def test_negative_rejected(self):
        with self.assertRaises(ValueError):
            price(-1, 100)

    def test_zero_is_free(self):
        self.assertEqual(price(0, 100), 0)

if __name__ == "__main__":
    unittest.main()
```

## Complexity

Scanning a list of n records costs O(n); a dictionary lookup has average O(1) complexity under ordinary hash-table assumptions. Sorting n candidates costs O(n log n). A cursor collector uses O(n) output memory and O(p) cursor memory for p pages. Stream results if the complete collection need not be in memory. Explain the difference between asymptotic complexity and wall-clock latency (network often dominates).

Two more complexity facts that matter for agents. First, the cost of an agent turn is dominated by the model call, which itself grows with context length: doubling the history roughly doubles the tokens processed per turn, so a 50-turn conversation with a 10,000-token history costs the model about 50 × 10,000 = 500,000 tokens of context processing if nothing is ever summarized — the argument for the compaction work in [Lesson 26](../../lessons/26-compaction/README.md) in one line of arithmetic. Second, string concatenation in a loop is O(n²) in total copied characters: building a 1 MB transcript by `s += chunk` over 10,000 chunks copies on average 500 KB per append, ~5 GB of copying in total; `"".join(chunks)` copies each character once. Use `join` for transcripts, logs and prompts.

## Common failure modes

Each entry follows the same shape: symptom → root cause → how to detect → how to fix or prevent.

1. **Mutable-history aliasing in the agent loop.**
   Symptom: a conversation's history contains messages from a different conversation, or grows by one entry every time a read-only component runs. Root cause: a shared mutable list (a default argument, or a list handed to a worker that appends in place). Detect: assert `len(history)` before and after calling each component in a test; the length must not change for a read-only call. Fix: `history=None` plus a copy inside the function, and copy at every ownership boundary; use frozen dataclasses for events.

2. **JSON schema accepted, authorization skipped.**
   Symptom: a user reads or refunds another user's order; every test passes because tests only use the owner's data. Root cause: treating "valid JSON" as "permitted action" — validation checked shape, nothing checked the actor. Detect: add a "stranger + valid request" case to the test matrix; it must raise `PermissionError`. Fix: validate shape first, then authorize against the authenticated actor's identity, in that order, at the boundary — see [Lesson 16](../../lessons/16-security/README.md).

3. **Boolean accepted as an integer.**
   Symptom: `quantity: true` computes a price of one unit, or a limit of `true` fetches one page, with no error anywhere. Root cause: `isinstance(True, int)` is `True` because `bool` subclasses `int`. Detect: a test case passing `True` where an `int` is expected; it must be rejected. Fix: use `type(value) is int` at trust boundaries.

4. **Test doubles that hide real failures.**
   Symptom: the suite is green, the agent fails on the first real call — the fake returned a dict, the real service returns a list, or the fake never raised a timeout. Root cause: the fake drifted from the real contract, or the fake is so permissive it cannot fail. Detect: run at least one integration test per boundary against the real (or recorded) service; diff the fake's outputs against a recorded real response. Fix: generate fakes from recorded real responses, keep the fake's contract in one place, and test the fake itself against the real service in a nightly job. This is the harness discipline of [Lesson 13](../../lessons/13-harness/README.md).

5. **Bare `except` turning failures into fabricated successes.**
   Symptom: the agent's history shows a tool result that never happened, and the model proceeds on invented data. Root cause: `except Exception: return {"status": "ok"}` — or worse, a bare `except:` — at a tool boundary. Detect: search the codebase for `except Exception` and bare `except`; every hit must justify itself in a comment. Fix: catch narrowly (`ValueError` for input, `TimeoutError` for network), record failures as failures in the history, and let programming errors propagate.

6. **Quadratic string building in prompt assembly.**
   Symptom: prompt assembly takes seconds for long conversations while the model call itself is fast. Root cause: `prompt += chunk` in a loop over thousands of messages — O(n²) copying. Detect: profile a 10,000-message assembly; `join` is ~100× faster at that size. Fix: collect chunks in a list and `"".join()` once.

7. **Shallow copy that is not a copy.**
   Symptom: "fixing" the aliasing bug with `history.copy()` changes nothing — a worker still mutates your message dicts. Root cause: a shallow copy shares the nested dicts. Detect: mutate a nested field through the copy in a test and assert the original is unchanged. Fix: `deepcopy` where nested mutation is possible, or — better — make the events immutable so sharing is safe by construction.

## Practice

1. Parse a JSON array of messages; reject any non-user role at the external boundary.
2. Deduplicate record IDs while preserving order.
3. Write tests for missing fields, malformed JSON, nested mutation and duplicated IDs.
4. Explain why dependency injection makes an agent testable without paying for model calls.
5. Write a validator that rejects `{"quantity": true}` but accepts `{"quantity": 3}`; add the full 12-case test matrix (3 shapes × 2 roles × 2 transports) and make every case pass.
6. Measure shallow vs deep copy time on a 10,000-message history on your machine and record the ratio; then replace the message dicts with frozen dataclasses and show the aliasing test passing without any copy.
7. Build a transcript of 10,000 chunks with `+=` and with `"".join()`; time both and explain the difference in one paragraph.
8. Write a fake clock and a seeded RNG, then write a retry-delay test that runs in under 10 ms without sleeping — the same technique [Lesson 03](../../lessons/03-async-resilience/README.md) uses for backoff.

Resources: [Python tutorial](https://docs.python.org/3/tutorial/), [unittest](https://docs.python.org/3/library/unittest.html), [JSON](https://docs.python.org/3/library/json.html).
