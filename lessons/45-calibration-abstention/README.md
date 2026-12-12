# Calibrated confidence and selective prediction

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../36-model-routing/README.md)

**L5 · 90–150 minutes · standard-library Python**

## 1. Why this matters and how it works

Confidence is not accuracy. For binary correctness labels y and predicted probabilities p, the Brier score is mean((p-y)^2). For an abstaining agent, coverage is accepted/N and selective risk is errors/accepted. Higher thresholds may reduce coverage but do not guarantee lower empirical risk if the confidence is poorly ranked. Fit or choose thresholds on validation data, then evaluate once on held-out cases; avoid tuning on the final test set. A confidence signal can come from an independent verifier, not necessarily the model's self-reported score.

Figure: Brier measures calibration; a threshold sets coverage and selective risk — fit it on validation, evaluate once on held-out data.

![Brier score, coverage and selective risk](../../docs/diagrams/mermaid/45-calibration-abstention-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Rows: (p, correct)"] --> B["Brier = mean((p - y)^2)"]
    B --> C["Calibration quality"]
    A --> D["Threshold tau"]
    D --> E["Coverage = accepted / N"]
    E --> F["Selective risk = errors / accepted"]
    F --> G["Fit threshold on validation"]
    G --> H["Evaluate once on held-out"]
```
</details>

## 2. Worked example

Scores [.9,.8,.6,.2], labels [1,0,1,0], threshold .8: coverage .5, risk .5; threshold .95: coverage 0, risk undefined rather than zero.

Figure: at 0.8 coverage is 0.5 and risk is 0.5; at 0.95 nothing is accepted, so risk is undefined — not zero.

![Worked example: threshold 0.8 vs 0.95](../../docs/diagrams/mermaid/45-calibration-abstention-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Scores .9, .8, .6, .2"] --> B["Labels 1, 0, 1, 0"]
    B --> C["Threshold 0.8: accept .9, .8"]
    C --> D["Coverage 0.5, risk 0.5"]
    B --> E["Threshold 0.95: accept none"]
    E --> F["Coverage 0, risk undefined, not zero"]
    F --> G["Empty accepted set: risk is None"]
```
</details>

## 3. Implementation lab

Implement metrics(rows, threshold) for (p, correct: bool) rows. Return (brier, coverage, risk), where risk is None if no rows are accepted. Reject invalid probabilities, threshold or empty data.

Read the [tests](test_lab.py) and implement [exercise.py](exercise.py) before inspecting [solution.py](solution.py).

```bash
python scripts/check.py 45-calibration-abstention --exercise
python scripts/check.py 45-calibration-abstention
```

## 4. Failure-driven advanced assignment

Plot a risk-coverage curve and choose a validation threshold subject to a minimum coverage constraint. Report group-level metrics, confidence intervals and calibration drift after a model or prompt change.

Figure: raising the threshold only lowers risk if confidence ranks correctness well; tuning on the test set overfits the threshold.

![Higher threshold, same risk: when confidence misranks](../../docs/diagrams/mermaid/45-calibration-abstention-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Raise threshold"] --> B["Coverage falls"]
    B --> C["Risk falls only if confidence ranks well"]
    C --> D["Poorly ranked confidence: risk stays high"]
    E["Tune threshold on test set"] --> F["Overfit threshold, optimistic risk"]
    F --> G["Fit on validation, test once"]
    D --> G
```
</details>

## 5. Mastery check

Submit the passing tests, at least one original counterexample, an experiment or failure trace, and a short design review explaining assumptions, trade-offs and limitations. Distinguish what the code proves from production guarantees it does not provide.

## 6. Primary reading

- https://scikit-learn.org/stable/modules/calibration.html

Read the primary source and compare its production contract with the teaching implementation; record the version or access date.

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Calibration means among cases predicted probability p, observed success is near p under the relevant distribution. Confidence and ranking quality differ; a model can rank well yet be overconfident. Abstention trades coverage for risk. Choose thresholds on validation and monitor distribution shift.

### Predict before revealing the answer

**Question:** Four predictions confidence [.9,.8,.6,.4], outcomes [1,0,1,0]. Threshold .8. Coverage and risk among accepted?

<details><summary>Worked answer</summary>

Accept first two, coverage2/4=.5, risk1/2=.5. High confidence did not guarantee correctness. If accept none, coverage0 and conditional risk undefined, not automatically safe utility. Use costs and mandatory escalation rules.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def metrics(rows, threshold):
    import math
    rows=list(rows)
    if not rows or not math.isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError("invalid data or threshold")
    squared, accepted, errors = 0.0,0,0
    for p,y in rows:
        if type(y) is not bool or not math.isfinite(p) or not 0 <= p <= 1:
            raise ValueError("invalid observation")
        squared += (p-int(y))**2
        if p >= threshold:
            accepted += 1
            errors += int(not y)
    return squared/len(rows), accepted/len(rows), errors/accepted if accepted else None
```

</details>

```bash
python scripts/check.py 45-calibration-abstention
python scripts/check.py 45-calibration-abstention --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Sweep threshold on validation, plot risk-coverage and calibration curves; compare raw and recalibrated probabilities on heldout. Report class/task strata and intervals, accept-all/abstain-all baselines, hard safety rules. Calibrate the specific correctness event, not generic model confidence.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
