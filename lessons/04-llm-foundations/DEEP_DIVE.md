# Autoregression and semantic correctness

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

A causal LM factorizes sequence probability into conditional token probabilities; log likelihood sums across positions and depends on length. Temperature rescales logits. Schema-constrained generation establishes syntax, not correctness or authorization. Separate parsing, semantic validation and effect policy; count tokens with the actual tokenizer and message serializer.

## 2. Worked counterexample

Logits [2,0] give first probability .881 at T=1 and .731 at T=2. A well-formed refund JSON may still exceed order value or actor permissions.

## 3. Layered experiment and research

Build schema and business-rule validators separately; measure parse rate, conditional semantic success and end-to-end success on malformed/valid/unauthorized examples. Compare equal-budget decoding variants on held-out cases.

Complete the original [exercise](exercise.py) with `python scripts/check.py 04-llm-foundations --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Logits [2,1] give what softmax probabilities? Does a valid JSON answer prove the returned order status?

<details><summary>Reference answer</summary>

Subtract 2: weights [1,e^-1]; probabilities approximately [.731,.269]. JSON only establishes that syntax parses; the value may be invented or unauthorized. Validate schema, fetch authoritative state and check evidence separately.

</details>

**Reference research design**

Construct fixtures for malformed JSON, valid shape but wrong value, duplicate keys and incomplete streaming arguments. Measure parsing, schema compliance and task correctness as separate denominators. A repair loop has a bounded budget; never execute partially generated JSON or use the model to grant permission.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
