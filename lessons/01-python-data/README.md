# Python for agent engineers

[中文讲义](README.zh-CN.md)

[Start here](../../README.md) · [Course home](../../README.md) · [Next lesson](../02-http-pagination/)

**Level:** Foundation · **Suggested time:** 60–120 minutes · **Prerequisites:** none beyond installing Python

**Foundation reading:** [Extended notes](../../docs/foundations/01-python.md)

## 1. Learn the foundations

An agent exchanges structured messages, not arbitrary strings. Learn dictionaries (named fields), lists (ordered events), functions (reusable transformations), type hints (documentation, not runtime enforcement), exceptions (explicit failure), and immutability at boundaries. JSON is a portable serialization format; Python objects can contain things JSON cannot, such as sets or callables. A message has a role and content. Never trust a caller to set privileged roles.

Figure: a JSON message is parsed, validated, then becomes a trusted dict — untrusted input never sets a privileged role.

![Python for agent engineers — diagram](../../docs/diagrams/localized/01-python-data.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["JSON text"] --> B["Parse JSON"]
    B --> C["Validate schema"]
    C --> D["Check role"]
    D -->|"role valid"| E["Clean dict"]
    D -->|"privileged role"| F["Reject"]
    C -->|"invalid"| F
```
</details>

## 2. Walk through a concrete example

A support request comes in as a JSON string. Parse it, check its shape, then normalize whitespace. Keep system instructions outside this user-input parser. The result is a new dictionary, rather than a mutation of the input. A malformed request must fail explicitly instead of silently becoming an empty message.

Figure: parse_message validates in order — malformed JSON, an unknown role, an extra field or empty content all raise ValueError, and the input is never mutated.

![parse_message: parse, validate, return a new dict — diagram](../../docs/diagrams/localized/01-python-data-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["raw: JSON string"] --> B["json.loads"]
    B -->|"malformed"| C["ValueError"]
    B -->|"parsed"| D["Validate shape"]
    D -->|"extra field"| C
    D -->|"unknown role"| C
    D -->|"empty content"| C
    D -->|"role user, content nonempty"| E["Normalize whitespace"]
    E --> F["Return a NEW dict"]
    F --> G["Input never mutated"]
```
</details>

## 3. Read and run the example

The reference implementation is in [solution.py](solution.py). Read it line by line and predict the output for the examples in [test_lab.py](test_lab.py) before running them.

```bash
# From the repository root
python -m unittest discover -s lessons/01-python-data -p 'test_lab.py' -v
```

## 4. Hands-on lab

Implement parse_message(raw). Accept only user messages with nonempty string content, reject extra fields, malformed JSON and unknown roles with ValueError.

1. Open [exercise.py](exercise.py). Implement the contract without copying the reference solution.
2. Run the same acceptance tests against your work:

```bash
python scripts/check.py 01-python-data --exercise
```

3. Add at least two negative or boundary cases to the tests. Compare your approach with the reference only after attempting the lab.

## 5. Stretch assignment

Extend the parser with a maximum UTF-8 byte length. Explain why a type hint does not validate untrusted JSON.

Figure: untrusted input crosses a trust boundary only after validation; type hints document, they do not check at runtime.

![Trust boundary: validate first, type hints are not validation — diagram](../../docs/diagrams/localized/01-python-data-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Untrusted caller JSON"] --> B["Trust boundary"]
    B --> C["Validate first"]
    C --> D["role must be user"]
    C --> E["content nonempty string"]
    D --> F["Trusted dict"]
    E --> F
    G["Type hints"] --> H["Documentation only"]
    H --> I["No runtime check"]
    I --> J["Never rely on hints to validate"]
```
</details>

## 6. Check your understanding

- Explain the core mechanism without using a framework name. Draw the input, state, output and failure path.
- Which assumption does this toy implementation make that would break at production scale?
- How would you measure correctness, latency and failure recovery? Give one concrete test case for each.

## 7. Further study (primary references where possible)

- [Python tutorial](https://docs.python.org/3/tutorial/)
- [JSON module](https://docs.python.org/3/library/json.html)
- [Type hints](https://docs.python.org/3/library/typing.html)

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Advanced engineering analysis

A message is a trust-boundary object: validate before using it. JSON decoding is O(n) in input size; cap bytes before decoding to avoid resource exhaustion. Duplicate JSON keys need an explicit rejection policy if messages are signed or audited.

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Messages are data contracts. A message is a dictionary with a role and content, while a history is an ordered list; copying the list does not copy nested dictionaries. Trusted role and identity cannot be selected by untrusted text. Validate types, required keys and size before accepting input. Count roles with a dictionary rather than repeated scans; one pass is O(n) for n messages, plus storage for distinct roles.

### Predict before revealing the answer

**Question:** Why can changing a copied message change the original history? Given h=[{"role":"user","content":"a"}], h2=h[:], h2[0]["content"]="b", predict both.

<details><summary>Worked answer</summary>

Both now contain b because the nested dictionary is shared. A fresh validated record or deepcopy removes that alias, but copying alone is not a trust boundary. Test missing roles, unexpected keys, wrong types and a forged system role separately.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
import json

def parse_message(raw: str) -> dict:
    try:
        obj = json.loads(raw)
    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError("invalid JSON") from exc
    if not isinstance(obj, dict) or set(obj) != {"role", "content"}:
        raise ValueError("invalid fields")
    if obj["role"] != "user" or not isinstance(obj["content"], str) or not obj["content"].strip():
        raise ValueError("invalid message")
    return {"role": "user", "content": obj["content"].strip()}
```

</details>

```bash
python scripts/check.py 01-python-data
python scripts/check.py 01-python-data --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Implement an immutable normalized message at ingress: validate the exact allowed role and content before constructing a new record, cap input bytes before decoding JSON, and keep external identity out of the record supplied by the model. Compare malformed-input rejection and valid-message round trips; reject the entire invalid record rather than silently turning it into policy.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
