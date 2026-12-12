# Online matching across stream boundaries

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

A stop matcher processes a sequence incrementally; a suffix that is also a prefix of any stop pattern must remain buffered until resolved. Longest proper prefix/suffix failure links (KMP) avoid rescanning for a single pattern; Aho-Corasick handles many patterns. Define earliest completed match and overlap semantics, and distinguish token stop IDs from UTF-8 text sequences. Flush pending data only at legitimate EOF.

## 2. Worked counterexample

Stop 'abc', chunks 'xxa','b','czz': emit xx only; a naive per-chunk search misses stop. Stop 'abab' with input 'abaX' must eventually emit abaX if no match.

## 3. Layered experiment and research

Enumerate all chunk partitions of short strings; compare online output to reference whole-stream earliest-match slicing. Test overlapping patterns, partial EOF, Unicode bytes and cancellation. Measure buffered characters and worst-case comparisons on repeated-prefix workloads.

Complete the original [exercise](exercise.py) with `python scripts/check.py 69-stop-sequences --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Stop="END", chunks ["abE","N","Dtail"]. What should user see?

<details><summary>Reference answer</summary>

Only "ab". Buffer E then EN rather than emitting them; complete END triggers stop and tail is discarded. On normal EOF without match flush buffered safe suffix; on incomplete transport failure expose incomplete state per protocol.

</details>

**Reference research design**

Test every split position, multiple overlapping delimiters, UTF-8 boundaries and empty/invalid stop strings. Compare full concatenation oracle to incremental output, assert no delimiter leakage and bounded buffer. Test cancellation and EOS separately; matching text is not a tool authorization rule.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
