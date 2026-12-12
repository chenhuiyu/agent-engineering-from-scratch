# MCP and interoperability

[中文讲义](README.zh-CN.md) · [Previous lesson](../10-memory/) · [Course home](../../README.md) · [Next lesson](../12-multi-agent/)

**Level:** Advanced · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/05-production.md)

## 1. Learn the foundations

Model Context Protocol (MCP) standardizes how a host interacts with servers exposing tools, resources and prompts. JSON-RPC messages have methods, parameters and request IDs; responses match IDs. MCP also specifies lifecycle, capability negotiation and transports. A discovered tool is not automatically trusted or authorized. This lab is a JSON-RPC envelope exercise, not an MCP-compliant client or server.

Figure: the host speaks JSON-RPC to the server — requests carry an ID, responses match it, and a discovered tool is not yet trusted.

```mermaid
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

## 2. Walk through a concrete example

Construct a tools/list request and parse a response whose ID matches the request. Reject mismatches and errors; the next step in a real client is initialization and capability negotiation according to the official specification. Treat descriptions and outputs from servers as untrusted data.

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
