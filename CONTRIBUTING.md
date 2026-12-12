# Contributing

Open an issue with the concept, target learner and concrete failure case. A lesson PR should include a concise conceptual explanation, primary sources, a runnable example, a starter exercise, reference implementation and deterministic acceptance tests. Do not include company-confidential content, credentials or private datasets. Keep core dependencies in the standard library where possible. Run `python scripts/check.py` before submitting. Live API exercises must be opt-in, explain possible charges and never print secrets. Avoid claiming unmeasured benchmark results.


## Textbook authoring standard (v0.8)

Audience: a reader may have **zero programming or agent experience**. Never assume a framework, math symbol or systems term is already understood. Preserve technical depth through a second pass rather than diluting it.

Every expanded chapter should have:

1. A concrete problem and plain-language definitions before notation; state prerequisites and link the zero-experience guide.
2. A small worked example the reader can predict on paper, including at least one failure or counterexample.
3. Runnable standard-library code with a line-by-line or block-by-block explanation; no credentials or GPU required for the core.
4. A second-pass mathematical derivation or engineering invariant with assumptions and complexity; distinguish simplified components from full algorithms.
5. Beginner, intermediate and expert exercises; the expert level requires baseline, controlled variables, metrics, reproducible results and production trade-offs.
6. Bilingual textbook pages, a self-contained research notebook, testable reference experiment, and clear links to the original lab and primary reading.

Do not claim research assignments are implemented before code and checks exist. Do not invent benchmark results or equate simulated ticks with real latency. Keep English and Chinese concepts equivalent rather than mechanically matching character counts. Preserve existing assets and user contributions. Run the original labs, depth checks and textbook runner in CI; optional plotting must not break offline execution.
