# Message correlation and protocol lifecycle

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

JSON-RPC defines method, params, ID, result/error and ID-less notifications; MCP adds initialization and negotiated capabilities. Advertised tools are interfaces, not permissions. Concurrent out-of-order responses require ID correlation, deadlines and pending-request cleanup; transport does not establish trust by itself.

## 2. Worked counterexample

Requests 1 and 2 return 2 then 1; matching by arrival order swaps their results. A notification cannot complete either request.

## 3. Layered experiment and research

Build fake JSON-RPC transport with concurrent replies, handshake, unknown/duplicate IDs, timeouts and cancellation. Add fake tool listing and permission checks independent of advertised capabilities; validate against the official protocol version before real integration.

Complete the original [exercise](exercise.py) with `python scripts/check.py 11-mcp --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Two requests have IDs 10 and 11; response 11 arrives first. Can the client complete request 10 using it?

<details><summary>Reference answer</summary>

No. Correlate response ID to pending request, not arrival order. A notification has no response ID by contract; unknown or duplicate IDs must not be applied to another request. Timeouts and cancellation require cleanup of pending state.

</details>

**Reference research design**

Use a fake transport to reorder, duplicate and delay replies; validate exactly one result/error branch, version and ID. Add initialization/capability state to prevent tool calls before negotiation. Evaluate timeout cleanup and unknown response IDs. A real MCP integration needs the specified transport and auth, not just this fixture.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
