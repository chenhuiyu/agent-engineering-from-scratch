# Framing and partial-event safety

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Transport chunks are byte boundaries, not events. Use incremental UTF-8 decoding, bounded framing buffer and explicit end markers. Multiple tool calls need independent buffers keyed by call ID. EOF before done and cancellation are failures, not completed actions. Never execute partial arguments.

## 2. Worked counterexample

A Chinese UTF-8 character split 1+2 bytes fails independent decode. One chunk can contain two JSON lines; per-chunk JSON parse also fails.

## 3. Layered experiment and research

Enumerate all byte split points for multilingual fixture, add random chunking and incomplete EOF, oversize buffer and cancellation mid-arguments. Assert same events for all legal splits and zero partial tool invocations.

Complete the original [exercise](exercise.py) with `python scripts/check.py 19-streaming --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** A tool's JSON arrives in two pieces: {"sku": and "A1"}. Should either piece invoke the tool?

<details><summary>Reference answer</summary>

No. Accumulate by call ID and wait for protocol completion, decode UTF-8 incrementally, parse once complete, validate schema and authority. A partial connection close is an incomplete response, not a success marker.

</details>

**Reference research design**

Replay the same byte stream split at every possible boundary, interleave two tool calls, duplicate terminal events and cancel mid-message. Assert no partial execution, stable completed events, bounded buffers and cleanup. Measure first event and completion separately, not just total latency.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
