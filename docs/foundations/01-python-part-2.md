# Python foundations: from a request to a reliable function (Part 2 of 3)

[中文讲义](01-python-part-2.zh-CN.md)

Part 2 of 3. [← Part 1](01-python.md) · [Foundations index](README.md)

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
![the mutable-default trap: one shared list makes turn 2 inherit turn 1's history; the fix is history=None plus a copy inside.](../diagrams/mermaid/foundations-01-python-part-2-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["def run(history=[])<br/>one list shared by every call"] --> B["Call 1: fresh conversation<br/>history = [hi]"]
    B --> C["Call 2: a different conversation<br/>history already holds hi"]
    C --> D["Turn 2 inherits turn 1 history<br/>silently, no error raised"]
    A --> E["Same trap, second form:<br/>live history handed to a worker<br/>that appends or trims in place"]
    E --> D
    D --> F["Fix: history=None<br/>copy inside the function"]
    F --> G["h1 and h2 each have length 1<br/>no shared state"]
```
</details>

*Figure 2: the mutable-default trap: one shared list makes turn 2 inherit turn 1's history; the fix is history=None plus a copy inside.*


## Functions, contracts and exceptions

A function takes arguments and returns an outcome. Type hints improve readability and enable static analysis, but Python generally does not enforce them at runtime. Validate untrusted inputs at a boundary. Prefer small functions with explicit data dependencies so tests can inject fake services.

```python
def price(quantity: int, unit_price: int) -> int:
    if type(quantity) is not int or quantity < 0:
        raise ValueError("quantity must be a nonnegative integer")
    return quantity * unit_price
```

`bool` is a subclass of `int`, so strict JSON integer checks sometimes use `type(value) is int`. This is not pedantry: a model that emits `{"quantity": true}` has produced a JSON boolean, and `True * 100` silently evaluates to `100` in Python because `True == 1`. A validator that uses `isinstance(value, int)` accepts it; one that uses `type(value) is int` rejects it. At a trust boundary, reject it — the model meant a boolean, or the schema is wrong, and either way a price computed from `True` is a bug that passes every happy-path test.
![True is not an integer: isinstance(True, int) is True, so a strict type(value) is int check is needed at the boundary.](../diagrams/mermaid/foundations-01-python-part-2-3.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Model emits quantity: true<br/>a JSON boolean, not a number"] --> B["isinstance(True, int) is True<br/>bool subclasses int"]
    B --> C["True * 100 = 100<br/>a price computed from True"]
    C --> D["Bug passes every<br/>happy-path test"]
    A --> E["Strict check at the boundary:<br/>type(value) is int"]
    E --> F["True is rejected<br/>ValueError raised"]
    F --> G["price(True, 100) must fail<br/>price(3, 100) = 300"]
```
</details>

*Figure 3: True is not an integer: isinstance(True, int) is True, so a strict type(value) is int check is needed at the boundary.*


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

![a JSON message becomes a function call only after parsing, shape validation and authorization — in that order.](../diagrams/mermaid/foundations-01-python-part-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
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
</details>

*Figure 1: a JSON message becomes a function call only after parsing, shape validation and authorization — in that order.*

---

← [Previous: Part 1](01-python.md) · [Foundations index](README.md) · [Next: Part 3](01-python-part-3.md) →
