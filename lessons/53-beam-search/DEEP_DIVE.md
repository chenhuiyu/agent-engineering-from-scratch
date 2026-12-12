# Search width, pruning and admissible bounds

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Beam search retains B partial hypotheses per depth by heuristic score. For branching b and depth H, it expands at most O(HBb) nodes, unlike exhaustive O(b^H); sorting candidates costs O(HBb log(Bb)). It is not guaranteed optimal: locally low-scoring prefixes may lead to best terminal reward. Score length normalization changes rankings, not just efficiency. Distinguish model log-probability from independent verifier reward.

## 2. Worked counterexample

Prefix A=.9,B=.8; their best next conditional probabilities .1,.9. Greedy A yields .09; width2 finds B=.72. If pruning B at depth1, no later rerank can recover it.

## 3. Layered experiment and research

Build a seeded tree with terminal reward decoupled from prefix score. Compare greedy, beam widths and exhaustive oracle at fixed expansions; report success, oracle gap and memory. Add deterministic tie-break and duplicate-state detection. Evaluate token cost separately from number of nodes.

Complete the original [exercise](exercise.py) with `python scripts/check.py 53-beam-search --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** First token A=.6,B=.4. Best next completion under A=.5, under B=1. Which whole sequence is best? What does greedy choose?

<details><summary>Reference answer</summary>

A path probability .3, B path .4. Greedy discards B at first token, misses global optimum. Width2 preserves both in this tiny example. Log scores add instead of multiplying; EOS sequences must not be extended.

</details>

**Reference research design**

Generate finite probability trees with exact exhaustive oracle; sweep beam width and length penalty. Track complete-sequence probability, oracle gap, nodes expanded and memory, including EOS early and ties. Model decoding quality must be evaluated independently from sequence probability; beam search is not generally a sampler.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
