# Python foundations: from a request to a reliable function (Part 3 of 3)

[中文讲义](01-python-part-3.zh-CN.md)

Part 3 of 3. [← Part 2](01-python-part-2.md) · [Foundations index](README.md)

## Unit testing and injection

A deterministic test verifies a contract. Inject a dependency rather than making a live API request in every test:

```python
def order_status(fetch, order_id):
    return fetch(order_id)["status"]

assert order_status(lambda _: {"status": "shipped"}, "A100") == "shipped"
```

![dependency injection: inject a fake fetch, a fake clock and a seeded RNG, and the test runs in milliseconds with no live call.](../diagrams/mermaid/foundations-01-python-part-3-3.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["Unit test"] --> B["Inject fake fetch<br/>returns status shipped"]
    A --> C["Inject fake clock<br/>no real sleeping"]
    A --> D["Inject seeded RNG<br/>random.Random(42)"]
    B --> E["Function under test<br/>order_status(fetch, A100)"]
    C --> E
    D --> E
    E --> F["Deterministic, milliseconds<br/>no live API, no model call"]
```
</details>

*Figure 3: dependency injection: inject a fake fetch, a fake clock and a seeded RNG, and the test runs in milliseconds with no live call.*

Test happy paths, missing fields, wrong types, empty input and failures. Prefer assertions with informative expected and actual values. Standard-library `unittest` supports fixtures and exception assertions. Later distinguish pure unit tests, integration tests and end-to-end evals.

### How many tests is enough: a test matrix

Count the matrix before writing it. For a tool-argument validator with 3 argument shapes (valid, missing field, wrong type), 2 roles (owner, stranger) and 2 transports (well-formed JSON, malformed JSON), the full cross product is 3 × 2 × 2 = 12 cases — small enough to enumerate exhaustively, and the enumeration is the point: the case "stranger + valid shape" is the authorization test, and it is the one people forget. For a pagination collector with 4 page shapes (normal, empty page, repeated cursor, missing cursor) × 3 outcomes (success, 429, timeout), that is 12 cases; add a 5th page shape (expired cursor) and it becomes 15. When the matrix exceeds ~30 cases, stop enumerating by hand and switch to property-style checks (e.g. "the collector never returns a duplicate ID" over randomized page sequences) or table-driven tests with one row per case.
![the validator test matrix: 3 shapes x 2 roles x 2 transports = 12 cases, including the stranger-with-valid-shape authorization test.](../diagrams/mermaid/foundations-01-python-part-3-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Validator test matrix"] --> B["3 argument shapes<br/>valid, missing field, wrong type"]
    A --> C["2 roles<br/>owner, stranger"]
    A --> D["2 transports<br/>well-formed JSON, malformed JSON"]
    B --> E["3 x 2 x 2 = 12 cases<br/>small enough to enumerate"]
    C --> E
    D --> E
    E --> F["The case people forget:<br/>stranger + valid shape<br/>must raise PermissionError"]
    F --> G["Past about 30 cases:<br/>stop hand-enumerating,<br/>switch to property checks"]
```
</details>

*Figure 1: the validator test matrix: 3 shapes x 2 roles x 2 transports = 12 cases, including the stranger-with-valid-shape authorization test.*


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
![the cost of a growing loop: 50 turns x 10,000 tokens = 500,000 tokens, and s += chunk is O(n^2) while join is O(n).](../diagrams/mermaid/foundations-01-python-part-3-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["50-turn conversation<br/>10,000-token history"] --> B["No compaction:<br/>50 x 10,000 = 500,000 tokens<br/>of context processing"]
    B --> C["Double the history,<br/>double the tokens per turn"]
    D["Build a 1 MB transcript<br/>from 10,000 chunks"] --> E["s += chunk: O(n^2)<br/>about 5 GB of copying"]
    D --> F["join(chunks): O(n)<br/>each character copied once"]
    E --> G["Use join for transcripts,<br/>logs and prompts"]
    F --> G
```
</details>

*Figure 2: the cost of a growing loop: 50 turns x 10,000 tokens = 500,000 tokens, and s += chunk is O(n^2) while join is O(n).*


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

---

← [Previous: Part 2](01-python-part-2.md) · [Foundations index](README.md)
