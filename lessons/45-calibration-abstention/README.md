# Calibrated confidence and selective prediction

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../36-model-routing/README.md)

**L5 · 90–150 minutes · standard-library Python**

## 1. Why this matters and how it works

Confidence is not accuracy. For binary correctness labels y and predicted probabilities p, the Brier score is mean((p-y)^2). For an abstaining agent, coverage is accepted/N and selective risk is errors/accepted. Higher thresholds may reduce coverage but do not guarantee lower empirical risk if the confidence is poorly ranked. Fit or choose thresholds on validation data, then evaluate once on held-out cases; avoid tuning on the final test set. A confidence signal can come from an independent verifier, not necessarily the model's self-reported score.

## 2. Worked example

Scores [.9,.8,.6,.2], labels [1,0,1,0], threshold .8: coverage .5, risk .5; threshold .95: coverage 0, risk undefined rather than zero.

## 3. Implementation lab

Implement metrics(rows, threshold) for (p, correct: bool) rows. Return (brier, coverage, risk), where risk is None if no rows are accepted. Reject invalid probabilities, threshold or empty data.

Read the [tests](test_lab.py) and implement [exercise.py](exercise.py) before inspecting [solution.py](solution.py).

```bash
python scripts/check.py 45-calibration-abstention --exercise
python scripts/check.py 45-calibration-abstention
```

## 4. Failure-driven advanced assignment

Plot a risk-coverage curve and choose a validation threshold subject to a minimum coverage constraint. Report group-level metrics, confidence intervals and calibration drift after a model or prompt change.

## 5. Mastery check

Submit the passing tests, at least one original counterexample, an experiment or failure trace, and a short design review explaining assumptions, trade-offs and limitations. Distinguish what the code proves from production guarantees it does not provide.

## 6. Primary reading

- https://scikit-learn.org/stable/modules/calibration.html

Read the primary source and compare its production contract with the teaching implementation; record the version or access date.
