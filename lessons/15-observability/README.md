# Tracing, metrics and debugging

[中文讲义](README.zh-CN.md) · [Previous lesson](../14-evaluation/) · [Course home](../../README.md) · [Next lesson](../16-security/)

**Level:** Advanced · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/05-production.md)

## 1. Learn the foundations

Logs are events, metrics aggregate numeric measurements and traces connect spans within a request. Record trace ID, parent span ID, tool name, duration, status and token usage where available. Wall-clock timestamps identify when; monotonic clocks measure elapsed time. Sensitive prompts and tool arguments should not be logged by default. A slow agent may have many sequential tool calls, a slow provider, retries or oversized context.

## 2. Walk through a concrete example

Summarize completed spans in milliseconds: count, error count, nearest-rank p95. This is not a distributed tracing backend; the exercise shows how to read a trace summary and avoids storing content. Percentile estimates on very small samples are unstable.

## 3. Read and run the example

The reference implementation is in [solution.py](solution.py). Read it line by line and predict the output for the examples in [test_lab.py](test_lab.py) before running them.

```bash
# From the repository root
python -m unittest discover -s lessons/15-observability -p 'test_lab.py' -v
```

## 4. Hands-on lab

Implement summarize(spans), spans contain duration_ms (nonnegative) and ok (boolean). Return count, errors, p95_ms (None if empty), using nearest rank ceil(.95*n).

1. Open [exercise.py](exercise.py). Implement the contract without copying the reference solution.
2. Run the same acceptance tests against your work:

```bash
python scripts/check.py 15-observability --exercise
```

3. Add at least two negative or boundary cases to the tests. Compare your approach with the reference only after attempting the lab.

## 5. Stretch assignment

Add a structured trace to the agent loop, distinguish end-to-end latency from sum of concurrent spans, and redact identifiers.

## 6. Check your understanding

- Explain the core mechanism without using a framework name. Draw the input, state, output and failure path.
- Which assumption does this toy implementation make that would break at production scale?
- How would you measure correctness, latency and failure recovery? Give one concrete test case for each.

## 7. Further study (primary references where possible)

- [OpenTelemetry GenAI semantic conventions](https://github.com/open-telemetry/semantic-conventions-genai)
- [OpenTelemetry Python](https://opentelemetry.io/docs/languages/python/)

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Advanced engineering analysis

Percentiles are not additive: p95(A+B) generally differs from p95(A)+p95(B). Measure end-to-end latency and critical paths. Small sample quantiles are unstable; record sample count and distinguish request versus span latency.
