# Tool calling and typed contracts

[中文讲义](README.zh-CN.md) · [Previous lesson](../04-llm-foundations/) · [Course home](../../README.md) · [Next lesson](../06-agent-loop/)

**Level:** Core · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/03-llm.md)

## 1. Learn the foundations

A tool is a named capability with a description, input contract and observable output. The model proposes a name and arguments; application code decides whether to execute. A registry maps names to trusted functions. Validate inputs and never eval model-provided code. Separate read-only and mutating tools. Return explicit errors that allow recovery without exposing secrets. A tool definition is guidance, not a permission check.

Figure: the model only proposes a call — the registry and dispatcher decide what actually runs, and the observation feeds back.

![Tool calling and typed contracts — diagram](../../docs/diagrams/mermaid/05-tool-calling.svg)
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

## 2. Walk through a concrete example

Use a tiny inventory tool with one string argument sku. The executor rejects unknown names and malformed arguments before reading the catalog. Results are structured data with success or error. A real registry should validate every tool against its own schema, enforce identity and record latency.

Figure: the model only proposes lookup_stock with a sku; the dispatcher looks the name up in the registry, validates arguments, executes, and returns the observation.

![dispatch: the model proposes, the registry decides — diagram](../../docs/diagrams/mermaid/05-tool-calling-2.svg)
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

## 3. Read and run the example

The reference implementation is in [solution.py](solution.py). Read it line by line and predict the output for the examples in [test_lab.py](test_lab.py) before running them.

```bash
# From the repository root
python -m unittest discover -s lessons/05-tool-calling -p 'test_lab.py' -v
```

## 4. Hands-on lab

Implement dispatch(name, args, catalog) for lookup_stock. Accept only a string sku. Return {ok: True, stock: n} or {ok: False, error: reason}; use unknown_tool, invalid_args, not_found.

1. Open [exercise.py](exercise.py). Implement the contract without copying the reference solution.
2. Run the same acceptance tests against your work:

```bash
python scripts/check.py 05-tool-calling --exercise
```

3. Add at least two negative or boundary cases to the tests. Compare your approach with the reference only after attempting the lab.

## 5. Stretch assignment

Add a read-only order tool and demonstrate that an unregistered mutation is impossible even if the model requests it.

Figure: an unregistered mutation is impossible even if the model requests it; read-only tools execute, mutating tools need auth and approval.

![Read-only vs mutating tools — diagram](../../docs/diagrams/mermaid/05-tool-calling-3.svg)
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

## 6. Check your understanding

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
