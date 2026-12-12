# Python foundations: from a request to a reliable function

[中文讲义](01-python.zh-CN.md)

This reading accompanies lessons 1–3. It assumes you can install Python but not that you have written backend services.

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

## Functions, contracts and exceptions

A function takes arguments and returns an outcome. Type hints improve readability and enable static analysis, but Python generally does not enforce them at runtime. Validate untrusted inputs at a boundary. Prefer small functions with explicit data dependencies so tests can inject fake services.

```python
def price(quantity: int, unit_price: int) -> int:
    if type(quantity) is not int or quantity < 0:
        raise ValueError("quantity must be a nonnegative integer")
    return quantity * unit_price
```

`bool` is a subclass of `int`, so strict JSON integer checks sometimes use `type(value) is int`. Catch errors narrowly: invalid input should not be confused with a network outage or programming bug. `finally` is useful for cleanup even when exceptions occur. A `with` block manages resource lifetime, e.g. opening a file.

## JSON is a boundary

JSON values are objects, arrays, strings, numbers, booleans and null. Python uses `True`, `False`, `None`; JSON uses `true`, `false`, `null`. `json.loads` parses, `json.dumps` serializes. Parsing does not validate business rules. A correctly formed JSON object may still request an unauthorized action.

```python
import json
request = json.loads('{"order_id":"A100"}')
assert request == {"order_id": "A100"}
assert json.loads(json.dumps(request)) == request
```

## Unit testing and injection

A deterministic test verifies a contract. Inject a dependency rather than making a live API request in every test:

```python
def order_status(fetch, order_id):
    return fetch(order_id)["status"]

assert order_status(lambda _: {"status": "shipped"}, "A100") == "shipped"
```

Test happy paths, missing fields, wrong types, empty input and failures. Prefer assertions with informative expected and actual values. Standard-library `unittest` supports fixtures and exception assertions. Later distinguish pure unit tests, integration tests and end-to-end evals.

## Complexity

Scanning a list of n records costs O(n); a dictionary lookup has average O(1) complexity under ordinary hash-table assumptions. Sorting n candidates costs O(n log n). A cursor collector uses O(n) output memory and O(p) cursor memory for p pages. Stream results if the complete collection need not be in memory. Explain the difference between asymptotic complexity and wall-clock latency (network often dominates).

## Practice

1. Parse a JSON array of messages; reject any non-user role at the external boundary.
2. Deduplicate record IDs while preserving order.
3. Write tests for missing fields, malformed JSON, nested mutation and duplicated IDs.
4. Explain why dependency injection makes an agent testable without paying for model calls.

Resources: [Python tutorial](https://docs.python.org/3/tutorial/), [unittest](https://docs.python.org/3/library/unittest.html), [JSON](https://docs.python.org/3/library/json.html).
