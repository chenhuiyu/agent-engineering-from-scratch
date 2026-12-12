# Cache key semantics and eviction policy

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

A reused prefix is valid only when token IDs and relevant computation state match, including model revision, adapter, position/attention configuration and permitted scope. A radix tree compactly indexes shared prefixes; exact prompt hashes miss partial hits. Retain block reference counts and evict only unpinned entries. Hit rate by request differs from saved prefill-token fraction.

## 2. Worked counterexample

Requests lengths 1000 and 10, only short request saves 10 tokens: request hit rate .5 but saved-token fraction≈.0099. Same text with another tokenizer or adapter may have invalid cached state.

## 3. Layered experiment and research

Generate Zipf-like prefix traces and compare exact-key, longest-prefix and bounded LRU caches. Report saved prefill tokens, evicted bytes and pinned-block failures. Test cross-tenant and version mismatch; use synthetic requests only. Model cache-hit timing separately if actual inference available.

Complete the original [exercise](exercise.py) with `python scripts/check.py 56-prefix-cache --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
