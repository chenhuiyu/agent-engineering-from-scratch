<!-- landing-page -->
# Tracing, metrics and debugging

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 06 and 14, especially the agent loop and evaluation

## What you will learn

- What a log, a metric, a trace, a span, and a percentile are, and how they fit together.
- How to summarize a set of spans — count, error count, and nearest-rank p95 — and what each number does and does not say.
- How to read a latency distribution: p50 for the typical case, p95 for the tail, and why a p95 on a tiny sample is just the maximum.
- Why the sum of span durations is work, not latency, and how the critical path decides what the customer feels.
- Why percentiles are not additive: never average p95s across hosts, and never add p95s across spans.
- How trace sampling can bias every rate it touches, and what must be recorded to correct it.
- Why sensitive prompts and tool arguments are never logged by default, and what redaction means in practice.
- What wall-clock time and monotonic time each answer, and why elapsed time is measured with the second.
- What this lesson does not cover: a distributed tracing backend, span collection, and production sampling — the textbook names those as the next steps.
- How to test a summary without any tracing system: the counting contract is checkable from the fixtures alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can compute a nearest-rank percentile by hand.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `summarize(spans)` in [exercise.py](exercise.py): it returns count, error count, and p95 in milliseconds using nearest rank `ceil(0.95 * n)`, returns `None` for p95 on the empty set, and raises `ValueError` for an invalid duration.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 15-observability

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 15-observability --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: add a structured trace to the agent loop, distinguish end-to-end latency from the sum of concurrent spans, and redact identifiers.
The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
