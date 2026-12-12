# Concurrency, cancellation and resource bounds

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

An event loop switches coroutines at yield points, not CPU instructions. A semaphore bounds active work but not the number of waiting tasks; a queue with fixed workers bounds both. Cancellation must release resources in finally and propagate to children. Little's law L=λW assumes stable averages, not an overloaded queue.

## 2. Worked counterexample

Ten 100ms independent IO tasks take ideally 1s serially or .4s with three slots. A million waiting tasks still consumes memory with a semaphore.

## 3. Layered experiment and research

Compare serial, semaphore and bounded-worker implementations with a fake IO service. Measure peak active/pending work, cancellation cleanup and latency; inject one failure among 100 jobs. A single deadline must cap all retries.

Complete the original [exercise](exercise.py) with `python scripts/check.py 03-async-resilience --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
