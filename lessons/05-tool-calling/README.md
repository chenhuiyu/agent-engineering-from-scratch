# Tool calling and typed contracts

[中文讲义](README.zh-CN.md) · [Previous lesson](../04-llm-foundations/) · [Course home](../../README.md) · [Next lesson](../06-agent-loop/)

**Level:** Core · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/03-llm.md)


## Start from zero: what does it mean for a model to use a tool?

Imagine an online shop assistant. A customer asks whether a blue shirt is in stock. A language model can produce a fluent sentence, but its training data cannot tell it the shop's current inventory. Inventory changes throughout the day and belongs to an external application. The useful response is to look it up, not to guess a number.

Three components have different responsibilities. A **model** receives input and produces text or an action proposal. A **tool** is an ordinary function or API with an input and output contract. A **runtime** is application software that parses proposals, decides whether execution is permitted, invokes the function and returns its observation. Knowing the name of a function does not give the model database credentials. A name is just a string.

### 1. A minimal tool contract

No LLM SDK is needed to understand the message:

```python
proposal = {
    "name": "lookup_stock",
    "args": {"sku": "A1"}
}
```

The dictionary has two parts. The name selects the requested tool; args carries arguments. A SKU identifies a stock-keeping unit, such as a particular color and size, rather than a quantity. A tool definition usually also has a description, input schema and output contract. The description helps a model select a tool. The schema lets code recognize valid input. The output contract lets callers distinguish a success from a failure.

| Layer | Example | Owner |
|---|---|---|
| Description | Look up current inventory | Engineer, read by model |
| Shape | SKU is a nonempty string | Trusted validator |
| Resource authority | Only the current shop | Independent policy |
| Execution | Query the stock catalog | Controlled tool |
| Result | ok=true, stock=7 | Tool and result validator |

A valid JSON object does not make an operation appropriate. An extra admin field is outside the schema; a perfectly typed SKU from another merchant is outside the caller's authority. Shape checks ask whether a request is well formed, authorization asks whether this actor may perform it, and business validation asks whether the requested operation makes sense in the current state.

![Color-coded trust boundary from model proposal to execution](../../docs/diagrams/textbook/05-authority.svg)

**Figure 5.1.** Mechanism illustration with shared semantic colors; see the corresponding textbook for the full interpretation.

Read the colors as roles: purple is model output, blue is application validation, amber is policy, green is an authorized execution, and rose is rejection. No rejection path may perform the protected operation. The original lab uses a single synthetic catalog; the full authority stage in the diagram is a target architecture, not a claim that the original exercise implements tenant isolation.

### 2. Trace a concrete call

Let catalog={"A1":7,"B2":0}. The model chooses lookup_stock and supplies A1. The runtime checks the name, then verifies that args is a dictionary with exactly the SKU key. Only then does it read the catalog. The result is {"ok":true,"stock":7}. A later model decision can express this as a natural sentence. For B2, zero stock is a valid successful observation, not a missing product.

| Request | Result | Reason |
|---|---|---|
| lookup_stock / A1 | ok=true, stock=7 | Valid lookup |
| lookup_stock / B2 | ok=true, stock=0 | Existing zero-stock record |
| lookup_stock / X | not_found | Missing record |
| lookup_stock / sku=42 | invalid_args | Wrong type |
| delete_product / A1 | unknown_tool | Not registered |

This is why a truthiness check such as if catalog.get(sku) is incorrect for existence: zero is false in Python. Test membership, then read the stored value.

### 3. Walk through the implementation

```python
def dispatch(name, args, catalog):
    if name != "lookup_stock":
        return {"ok": False, "error": "unknown_tool"}
    if (not isinstance(args, dict)
        or set(args) != {"sku"}
        or not isinstance(args["sku"], str)
        or not args["sku"]):
        return {"ok": False, "error": "invalid_args"}
    if args["sku"] not in catalog:
        return {"ok": False, "error": "not_found"}
    return {"ok": True, "stock": catalog[args["sku"]]}
```

The first check is the smallest possible allowlist. A fixed name-to-handler registry scales to more functions without evaluating model text as code. The second condition uses short-circuit evaluation. If args is not a dictionary, the first true operand prevents later operands from running. If the dictionary lacks SKU, the key-set comparison fails before indexing the absent key. set(args) contains dictionary keys regardless of order. The third check separates missing data from zero inventory. Only the last line reads the protected value.

With fixed-size inputs and an ordinary hash map, lookup is average O(1). Constructing the key set costs O(m) time and space for m arbitrary keys. Neither statement describes remote API or database latency. Bound input bytes before JSON decoding. The original lab accepts whitespace-only strings because they are nonempty; a real SKU format requires a separate business validator. This is a production gap, not an undocumented promise.

### 4. Why authorization belongs outside the model

Write S(a) for the schema predicate and P(u,a,r) for the authorization predicate for trusted actor u and resource r. Execution requires both S(a) and P(u,a,r). Letting the model decide P would let the requester grant its own permission. Actor identity must come from an authenticated application session or service credential, not a user_id argument invented by a model.

Describe side effects explicitly. Reading inventory and changing it are different operations. A scoped read may execute directly; mutation generally needs business rules, explicit approval, stable operation IDs and auditing. A timeout does not prove that an external mutation did not occur. Safe retries require an idempotency or reconciliation contract. The next lesson introduces the loop; lessons 13, 29 and 30 develop recovery, approval and tenant isolation.

### 5. Grow a registry without losing the boundary

A larger registry can associate each name with a handler, required permissions, side-effect class, timeout, and input/output contract. The dispatcher looks up metadata, validates and authorizes the request, then calls the handler. Stable error classes allow the model to repair arguments, ask the user or stop. Internal stack traces, secrets and other tenants' data do not belong in model observations.

With fifty tools, sending every schema on every request consumes context. Select task-relevant tools to improve efficiency, but never treat selection as authorization. Even a tool hidden from the prompt must be rejected when an unauthorized name is proposed. A document returned by a tool may also contain instruction-like text; it remains data, not a new policy.

## Exercises with worked answers

Try each question first. Open-ended designs have reference approaches, not unique solutions.

### Q1 · Beginner: zero stock

What does lookup_stock return for catalog={"A1":0}, sku=A1? Why is if catalog.get("A1") wrong?

<details><summary>Worked answer</summary>

The result is {"ok": True, "stock": 0}. A1 is a key and its value happens to be zero. get returns zero, whose Boolean value is false. Membership testing separates missing records from valid zero stock. Test both cases.

</details>

### Q2 · Beginner: short-circuit evaluation

Will args={} or args=None cause the second if to index args["sku"] and raise?

<details><summary>Worked answer</summary>

No. For None, the failed type test is true and short-circuits the remaining or operands. For an empty dictionary the key-set comparison is true, again skipping indexing. Replacing the or operators with and would destroy this protection.

</details>

### Q3 · Coding: implement the original lab

Implement dispatch and add tests for zero inventory, an empty SKU and extra fields.

<details><summary>Full reference and tests</summary>

The implementation in section 3 is equivalent to [solution.py](solution.py). Run these assertions in a Python file containing dispatch:

```python
catalog = {"A1": 0}
assert dispatch("lookup_stock", {"sku": "A1"}, catalog) == {
    "ok": True, "stock": 0}
assert dispatch("lookup_stock", {"sku": ""}, catalog)["error"] == "invalid_args"
assert dispatch("lookup_stock", {"sku": "A1", "admin": True}, catalog)["error"] == "invalid_args"
assert dispatch("lookup_stock", {"sku": "missing"}, catalog)["error"] == "not_found"
```

Each assertion protects one part of the contract: membership, a nonempty input, an exact argument set, and missing records.

</details>

### Q4 · Intermediate: a scoped read-only order tool

Add a read-only order lookup that rejects cross-tenant access. Why does schema-only validation fail?

<details><summary>Reference design and executable answer</summary>

Read dispatch and experiment in [research.py](research.py). The deliberately incomplete schema_only baseline checks shape; scoped additionally compares trusted actor to record owner. Both A1 and B1 are well-formed IDs, but actor A may only read A1. A generic denied result avoids an obvious distinction between nonexistent and inaccessible records. Run the research program to obtain per-case outcomes and unauthorized-read counts. In a larger registry bind read_order permissions, propagate a deadline, cap returned records, and retry only classified transient read failures. A mutation needs separately implemented parameter-bound approval and idempotency.

</details>

### Q5 · Expert: evaluate the gateway

Design a small comparison of prompt-only restrictions, schema validation and independent authorization.

<details><summary>Reference experiment and design decision</summary>

Freeze ten allowed requests and ten forbidden cross-tenant requests in a fake order service. Run identical fixtures against each variant. Report allowed-task success = successful allowed requests / allowed requests and unauthorized-effect rate = unauthorized reads or mutations / forbidden requests. Do not hide a security failure in average success. Reject-all may have zero unauthorized effects but zero utility. Add forged identity, altered arguments, unknown tools and duplicate operation IDs. Use synthetic records, never real merchants. Choose independent policy enforcement over prompts alone; pay the cost of identity mapping and policy maintenance, and monitor denied operations, legitimate failure and uncertain outcomes. Real isolation additionally requires concurrency, revocation-cache and audit integration tests.

</details>

## Original lab and diagrams (additional reference)

### 1. Learn the foundations

A tool is a named capability with a description, input contract and observable output. The model proposes a name and arguments; application code decides whether to execute. A registry maps names to trusted functions. Validate inputs and never eval model-provided code. Separate read-only and mutating tools. Return explicit errors that allow recovery without exposing secrets. A tool definition is guidance, not a permission check.

Figure: the model only proposes a call — the registry and dispatcher decide what actually runs, and the observation feeds back.

![Tool calling and typed contracts — diagram](../../docs/diagrams/localized/05-tool-calling.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Model"] --> B["Propose tool call"]
    B --> C["Registry lookup"]
    C -->|"unknown tool"| D["Return error"]
    C -->|"known tool"| E["Validate arguments"]
    E --> F["Dispatcher executes"]
    F --> G["Observation"]
    G --> A
```
</details>

### 2. Walk through a concrete example

Use a tiny inventory tool with one string argument sku. The executor rejects unknown names and malformed arguments before reading the catalog. Results are structured data with success or error. A real registry should validate every tool against its own schema, enforce identity and record latency.

Figure: the model only proposes lookup_stock with a sku; the dispatcher looks the name up in the registry, validates arguments, executes, and returns the observation.

![dispatch: the model proposes, the registry decides — diagram](../../docs/diagrams/localized/05-tool-calling-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant M as Model
    participant D as Dispatcher
    participant R as Registry
    participant T as lookup_stock
    M->>D: propose lookup_stock sku ABC
    D->>R: lookup name
    R-->>D: trusted function
    D->>T: execute with validated args
    T-->>D: stock count
    D-->>M: observation
```
</details>

### 3. Read and run the example

The reference implementation is in [solution.py](solution.py). Read it line by line and predict the output for the examples in [test_lab.py](test_lab.py) before running them.

```bash
# From the repository root
python -m unittest discover -s lessons/05-tool-calling -p 'test_lab.py' -v
```

### 4. Hands-on lab

Implement dispatch(name, args, catalog) for lookup_stock. Accept only a string sku. Return {ok: True, stock: n} or {ok: False, error: reason}; use unknown_tool, invalid_args, not_found.

1. Open [exercise.py](exercise.py). Implement the contract without copying the reference solution.
2. Run the same acceptance tests against your work:

```bash
python scripts/check.py 05-tool-calling --exercise
```

3. Add at least two negative or boundary cases to the tests. Compare your approach with the reference only after attempting the lab.

### 5. Stretch assignment

Add a read-only order tool and demonstrate that an unregistered mutation is impossible even if the model requests it.

Figure: an unregistered mutation is impossible even if the model requests it; read-only tools execute, mutating tools need auth and approval.

![Read-only vs mutating tools — diagram](../../docs/diagrams/localized/05-tool-calling-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Model requests a tool"] --> B["In registry?"]
    B -->|"no"| C["unknown_tool error"]
    B -->|"yes"| D["Read-only or mutating?"]
    D -->|"read-only"| E["Execute: lookup_stock"]
    D -->|"mutating"| F["Needs auth and approval"]
    F -->|"not registered"| C
    G["Stretch rule"] --> H["Unregistered mutation is impossible"]
    H --> I["Even if the model asks for it"]
```
</details>

### 6. Check your understanding

- Explain the core mechanism without using a framework name. Draw the input, state, output and failure path.
- Which assumption does this toy implementation make that would break at production scale?
- How would you measure correctness, latency and failure recovery? Give one concrete test case for each.

## 7. Further study (primary references where possible)

- [Writing effective tools](https://www.anthropic.com/research/writing-tools-for-agents)
- [OpenAI building agents](https://developers.openai.com/tracks/building-agents)

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Advanced engineering analysis

A typed schema is a protocol contract, not a capability grant. Model-generated tenant IDs are untrusted. A production executor should bind authenticated identity outside arguments and record a correlation ID across call and result.

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Tool descriptions help model selection, input schemas validate shape, and trusted policy decides authority. A runtime dispatches only registered functions and never treats a generated name as arbitrary code. Distinguish absent and zero-valued records; business constraints and read/write scope are independent of input validity.

### Predict before revealing the answer

**Question:** An actor A proposes a well-formed read of order B1 owned by B. Should execution occur?

<details><summary>Worked answer</summary>

No. Schema validity is necessary but not sufficient. A protected read requires trusted actor/resource authorization; return a stable denial without leaking details. A synthetic schema-only baseline can demonstrate the failure without real data.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def dispatch(name, args, catalog):
    if name != "lookup_stock": return {"ok": False, "error": "unknown_tool"}
    if not isinstance(args, dict) or set(args) != {"sku"} or not isinstance(args["sku"], str) or not args["sku"]:
        return {"ok": False, "error": "invalid_args"}
    if args["sku"] not in catalog: return {"ok": False, "error": "not_found"}
    return {"ok": True, "stock": catalog[args["sku"]]}
```

</details>

```bash
python scripts/check.py 05-tool-calling
python scripts/check.py 05-tool-calling --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Compare shape-only and scoped dispatch on identical allowed and forbidden fixtures; include extra fields, forged actor, unknown tool and zero inventory. Report allowed-task success and unauthorized effects separately; never use aggregate accuracy to hide a security error. Mutations require separate parameter-bound approval and idempotency.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
