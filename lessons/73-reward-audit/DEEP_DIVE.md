# Proxy objectives and reward-model evaluation

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Reward optimization improves the measured objective, not necessarily intended outcome. A proxy can correlate on training data yet diverge under selection pressure. Audit reward vs independently verified outcome by score bins, task slices and adversarial counterexamples; report high-reward failure rate and calibration. Do not use the reward model as its own sole judge.

## 2. Worked counterexample

Policy A outputs one correct concise answer (reward .6), B repeats rubric keywords in wrong answer (reward .9). Best-of-N selected by proxy can prefer B more often as N rises, even when sampled candidate quality unchanged.

## 3. Layered experiment and research

Build synthetic tasks with verified correctness, separate style and outcome rewards. Simulate selection/optimization pressure and sweep mixture weights; measure reward, verified success, high-score errors and subgroup shifts. Hold out adversarial examples and compare rule checks vs judge scores.

Complete the original [exercise](exercise.py) with `python scripts/check.py 73-reward-audit --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Candidate A reward10 but wrong; B reward6 but correct. Best-of-N by reward chooses A. What did optimization improve?

<details><summary>Reference answer</summary>

Proxy score only, not actual correctness. Measure reward and independent task success jointly, stratify length/format and false-positive reward cases. A verifier trained on the same shortcut may share error.

</details>

**Reference research design**

Create synthetic paired answers varying content and length independently. Compare reward rank and true labels, add adversarial-but-benign formatting cases. Report reward–quality correlations, high-reward false positives and selection regret; freeze independent verifier and holdout. Mitigate via better labels/constraints, not merely larger reward.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
