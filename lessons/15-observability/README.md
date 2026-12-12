# Tracing, metrics and debugging

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/15-observability/notebook.ipynb)

[中文讲义](README.zh-CN.md) · [Previous lesson](../14-evaluation/) · [Course home](../../README.md) · [Next lesson](../16-security/)

**Level:** Advanced · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/05-production.md)

## 1. Learn the foundations

Logs are events, metrics aggregate numeric measurements and traces connect spans within a request. Record trace ID, parent span ID, tool name, duration, status and token usage where available. Wall-clock timestamps identify when; monotonic clocks measure elapsed time. Sensitive prompts and tool arguments should not be logged by default. A slow agent may have many sequential tool calls, a slow provider, retries or oversized context.

Figure: spans join into a trace, and latency is read from the distribution — p50 for typical, p95 for the tail.

![Tracing, metrics and debugging — diagram](../../docs/diagrams/mermaid/15-observability.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Request"] --> B["Span model call"]
    A --> C["Span tool call"]
    B --> D["Trace"]
    C --> D
    D --> E["Collect durations"]
    E --> F["p50 typical"]
    E --> G["p95 tail"]
```
</details>

## 2. Walk through a concrete example

Summarize completed spans in milliseconds: count, error count, nearest-rank p95. This is not a distributed tracing backend; the exercise shows how to read a trace summary and avoids storing content. Percentile estimates on very small samples are unstable.

Figure: a trace id joins spans that carry a parent span id, tool name, duration, status and token usage; wall clocks say when, monotonic clocks measure elapsed time, and sensitive args are never logged by default.

![Trace anatomy: spans, ids, clocks — diagram](../../docs/diagrams/mermaid/15-observability-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["One request"] --> B["Trace id"]
    B --> C["Span: tool name"]
    C --> D["Span: parent span id"]
    C --> E["Span: duration"]
    C --> F["Span: status"]
    C --> G["Span: token usage"]
    D --> H["Spans join into a trace"]
    I["Clocks"] --> J["Wall clock: when"]
    I --> K["Monotonic clock: elapsed time"]
    L["Never log by default"] --> M["Sensitive prompts and tool args"]
```
</details>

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

Figure: p95 uses nearest rank ceil(0.95*n); p50 is typical, p95 is the tail; a slow agent may mean sequential tool calls, a slow provider, retries or oversized context.

![Reading latency: p50, p95, and slow-agent causes — diagram](../../docs/diagrams/mermaid/15-observability-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["summarize spans"] --> B["count, errors"]
    B --> C["p95 nearest rank: ceil 0.95 n"]
    C --> D["p50 typical, p95 tail"]
    D --> E["Slow agent? Check:"]
    E --> F["Many sequential tool calls"]
    E --> G["Slow provider"]
    E --> H["Retries"]
    E --> I["Oversized context"]
    J["Small samples"] --> K["Percentile estimates unstable"]
```
</details>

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

## Run it

Two ways to run this lesson: locally with `python scripts/check.py 15-observability` from the repository root, or click the **Open in Colab** badge at the top to run the interactive notebook in your browser — no setup needed. The notebook shows the latency distribution with p50/p95 marked and a trace span waterfall for one request.

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Logs are events, metrics aggregate measurements, traces connect causally related spans. Each model/tool invocation should carry trace ID, parent span, duration and outcome. Avoid logging sensitive raw prompts or secrets by default. Trace sampling can bias observed error rates unless inclusion probabilities are known.

### Predict before revealing the answer

**Question:** An end-to-end request takes 1s and two parallel spans each take .8s. Why can their durations sum to 1.6s?

<details><summary>Worked answer</summary>

They overlap in wall time; sum is work, not critical-path latency. Measure start/end with a monotonic clock in one domain; across processes trace timing needs synchronization or causal interpretation. Distinguish queue and execution time.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
import math

def summarize(spans):
    spans = list(spans)
    durations = sorted(s["duration_ms"] for s in spans)
    if any(not math.isfinite(d) or d < 0 for d in durations): raise ValueError("invalid duration")
    n = len(durations)
    return {"count":n,"errors":sum(not s["ok"] for s in spans),"p95_ms":durations[math.ceil(.95*n)-1] if n else None}
```

</details>

```bash
python scripts/check.py 15-observability
python scripts/check.py 15-observability --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Emit nested spans for model, retrieval and tool with stable IDs and error class. Test parent linkage, terminal span on exception, privacy redaction and cancellation. Compare tail latency by task and tool; sample failures at known rates, not by comparing raw sampled fractions.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
