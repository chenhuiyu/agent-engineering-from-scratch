# Prefix validity, grammars and semantic checks

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Constrained decoding maintains parser state and masks tokens that cannot extend a valid sequence. For finite language use a trie; for JSON or recursive grammar a parser stack may be required. A tokenizer token can contain multiple characters, so character grammar must consume full token bytes. Renormalization changes probability distribution over allowed tokens; local grammar sampling differs from global conditional sampling. Authorization remains external.

## 2. Worked counterexample

Allowed words ab and ac; after prefix a allowed next b/c, after ab EOS only. If a token contains 'b}' but grammar permits b only at current state, token must be rejected unless full suffix valid.

## 3. Layered experiment and research

Compare enumerate/filter, trie and simple grammar state machines at equal prefix workload; test empty valid language, premature EOS, invalid suffix and multi-character tokens. Measure allowed-set correctness, lookup work and parse rate; separately validate business values and permissions.

Complete the original [exercise](exercise.py) with `python scripts/check.py 64-constrained-decoding --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Probabilities [.6,.3,.1], first token illegal. What is constrained distribution?

<details><summary>Reference answer</summary>

Remaining mass .4 gives [0,.75,.25]. If every candidate is invalid, report explicit dead end, not silently unmask. EOS allowed only at accepting state. A generated valid JSON object can still have wrong values.

</details>

**Reference research design**

Build a tiny grammar for fixed enumerations and strings, compare unconstrained generation plus parser repair vs masking. Test prefix-spanning tokens, dead ends, escapes and premature EOS. Report validity, rejection, latency and task correctness independently. Validate actual structured object and authority afterward.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
