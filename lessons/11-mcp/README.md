# MCP and interoperability

[中文讲义](README.zh-CN.md) · [Previous lesson](../10-memory/) · [Course home](../../README.md) · [Next lesson](../12-multi-agent/)

**Level:** Advanced · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/05-production.md)

## 1. Learn the foundations

Model Context Protocol (MCP) standardizes how a host interacts with servers exposing tools, resources and prompts. JSON-RPC messages have methods, parameters and request IDs; responses match IDs. MCP also specifies lifecycle, capability negotiation and transports. A discovered tool is not automatically trusted or authorized. This lab is a JSON-RPC envelope exercise, not an MCP-compliant client or server.

Figure: the host speaks JSON-RPC to the server — requests carry an ID, responses match it, and a discovered tool is not yet trusted.

![MCP and interoperability — diagram](../../docs/diagrams/mermaid/11-mcp.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant H as Host
    participant S as MCP Server
    participant T as Tool
    H->>S: initialize
    S-->>H: capabilities
    H->>S: tools/list
    S-->>H: tool list
    H->>S: tools/call id 42
    S->>T: execute
    T-->>S: result
    S-->>H: result id 42
```
</details>

## 2. Walk through a concrete example

Construct a tools/list request and parse a response whose ID matches the request. Reject mismatches and errors; the next step in a real client is initialization and capability negotiation according to the official specification. Treat descriptions and outputs from servers as untrusted data.

Figure: a 2.0 request carries an id, a method and optional params; the response id must match, it holds result or error but never both, and a wrong id, version or missing result raises ValueError.

![JSON-RPC request and response envelopes — diagram](../../docs/diagrams/mermaid/11-mcp-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["JSON-RPC 2.0 request"] --> B["jsonrpc: 2.0"]
    A --> C["id: request id"]
    A --> D["method: tools/list"]
    A --> E["params: optional"]
    F["Response"] --> G["id must match request id"]
    F --> H["result OR error, never both"]
    G --> I["Wrong id or version?"]
    I -->|"yes"| J["ValueError"]
    H --> K["Missing result? ValueError"]
```
</details>

## 3. Read and run the example

The reference implementation is in [solution.py](solution.py). Read it line by line and predict the output for the examples in [test_lab.py](test_lab.py) before running them.

```bash
# From the repository root
python -m unittest discover -s lessons/11-mcp -p 'test_lab.py' -v
```

## 4. Hands-on lab

Implement request(req_id,method,params=None) and result(response,req_id). Return a JSON-RPC 2.0 request dictionary and result; reject malformed version, wrong ID, errors, or missing result with ValueError.

1. Open [exercise.py](exercise.py). Implement the contract without copying the reference solution.
2. Run the same acceptance tests against your work:

```bash
python scripts/check.py 11-mcp --exercise
```

3. Add at least two negative or boundary cases to the tests. Compare your approach with the reference only after attempting the lab.

## 5. Stretch assignment

Use the official MCP SDK to implement a local read-only server; inspect initialization, discovery and a tool call. Do not expose arbitrary shell execution.

Figure: initialize negotiates capabilities, tools/list discovers tools, tools/call executes one; a discovered tool is not automatically trusted or authorized, and server output is untrusted data.

![MCP lifecycle: initialize, negotiate, discover, call — diagram](../../docs/diagrams/mermaid/11-mcp-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["initialize"] --> B["Capability negotiation"]
    B --> C["tools/list"]
    C --> D["tools/call"]
    D --> E["Result matched by id"]
    F["Discovered tool"] --> G["Not automatically trusted"]
    G --> H["Not automatically authorized"]
    I["Server descriptions and outputs"] --> J["Untrusted data"]
```
</details>

## 6. Check your understanding

- Explain the core mechanism without using a framework name. Draw the input, state, output and failure path.
- Which assumption does this toy implementation make that would break at production scale?
- How would you measure correctness, latency and failure recovery? Give one concrete test case for each.

## 7. Further study (primary references where possible)

- [MCP specification](https://modelcontextprotocol.io/specification)
- [JSON-RPC 2.0](https://www.jsonrpc.org/specification)

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Advanced engineering analysis

JSON-RPC correlation permits out-of-order responses, so a concurrent client needs a pending-request map. Authentication, consent and tool-level authorization are separate from successful protocol negotiation.

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

A protocol standardizes interactions between a client and a server. JSON-RPC messages distinguish requests, responses, errors and notifications. MCP additionally defines initialization, capability negotiation, tools/resources and transports; a toy JSON-RPC envelope is not a complete MCP client. Treat tool output as data and verify server authority separately.

### Predict before revealing the answer

**Question:** Two requests have IDs 10 and 11; response 11 arrives first. Can the client complete request 10 using it?

<details><summary>Worked answer</summary>

No. Correlate response ID to pending request, not arrival order. A notification has no response ID by contract; unknown or duplicate IDs must not be applied to another request. Timeouts and cancellation require cleanup of pending state.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def request(req_id,method,params=None):
    out = {"jsonrpc":"2.0","id":req_id,"method":method}
    if params is not None: out["params"] = params
    return out

def result(response,req_id):
    if not isinstance(response,dict) or response.get("jsonrpc") != "2.0" or "id" not in response or type(response["id"]) != type(req_id) or response["id"] != req_id or "error" in response or "result" not in response:
        raise ValueError("invalid RPC response")
    return response["result"]
```

</details>

```bash
python scripts/check.py 11-mcp
python scripts/check.py 11-mcp --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Use a fake transport to reorder, duplicate and delay replies; validate exactly one result/error branch, version and ID. Add initialization/capability state to prevent tool calls before negotiation. Evaluate timeout cleanup and unknown response IDs. A real MCP integration needs the specified transport and auth, not just this fixture.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
