# Paired evaluation and bootstrap intervals

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L5 · 60–120 min**

## 1. Theory, mathematics and trade-offs

Compare candidates on identical task IDs to remove between-task variation. For paired binary outcomes, estimate Δ=mean(candidate-baseline). Bootstrap task pairs with replacement; percentile intervals approximate uncertainty under independent representative tasks. Correlated tasks require cluster resampling. Small samples and repeated tuning invalidate naive certainty.

Figure: both variants run on the same tasks, so the comparison is paired — differences are counted per task, not averaged away.

```mermaid
graph LR
    A["Same task set"] --> B["Run variant A"]
    A --> C["Run variant B"]
    B --> D["Pair results"]
    C --> D
    D --> E["Count wins and losses"]
    E --> F["Paired comparison"]
```

## 2. Worked engineering example

Baseline [0,1,0], candidate [1,1,0] gives Δ=1/3; this does not establish a statistically reliable lift.

## 3. Hands-on implementation contract

Implement bootstrap(base,candidate,draws=1000,seed=0): return mean difference and 2.5/97.5 percentile interval using deterministic RNG and nearest-rank quantiles.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 33-paired-evals --exercise
```

## 4. Advanced assignment

Compare with exact McNemar test for paired binary data; stratify by task family and pre-register launch gates.

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://developers.openai.com/api/docs/guides/agent-evals
