# Leases versus downstream fencing

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

A lease is time-bounded permission from a coordinator; a paused worker may continue after expiration. Fencing issues monotonically increasing tokens, and the protected resource atomically rejects any token older than its highest accepted token. This stops stale writes after the newer token arrives, not all writes immediately at lease expiry. Idempotency still handles retries of the same token.

## 2. Worked counterexample

A token1 expires, B obtains token2 and writes. A resumes and writes token1: reject. If A writes before B's first downstream write, fencing alone cannot detect expiration.

## 3. Layered experiment and research

Use virtual time and interleavings around expiry, pauses and retries. Compare lease-only, atomic fenced sink and fenced+idempotent sink; count stale and duplicate effects. Explain coordinator monotonic counter persistence and external API limitations.

Complete the original [exercise](exercise.py) with `python scripts/check.py 41-fencing-tokens --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
