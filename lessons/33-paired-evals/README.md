# Paired evaluation and bootstrap intervals

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L5 · 60–120 min**

## 1. Theory, mathematics and trade-offs

Compare candidates on identical task IDs to remove between-task variation. For paired binary outcomes, estimate Δ=mean(candidate-baseline). Bootstrap task pairs with replacement; percentile intervals approximate uncertainty under independent representative tasks. Correlated tasks require cluster resampling. Small samples and repeated tuning invalidate naive certainty.

Figure: both variants run on the same tasks, so the comparison is paired — differences are counted per task, not averaged away.

![Paired evaluation and bootstrap intervals — diagram](../../docs/diagrams/mermaid/33-paired-evals.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Same task set"] --> B["Run variant A"]
    A --> C["Run variant B"]
    B --> D["Pair results"]
    C --> D
    D --> E["Count wins and losses"]
    E --> F["Paired comparison"]
```
</details>

## 2. Worked engineering example

Baseline [0,1,0], candidate [1,1,0] gives Δ=1/3; this does not establish a statistically reliable lift.

Figure: resampling task pairs with replacement builds the distribution of Delta; the 2.5 and 97.5 percentiles form the interval.

![Bootstrap flow: resample pairs, read the interval](../../docs/diagrams/mermaid/33-paired-evals-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Paired results per task"] --> B["Resample task pairs with replacement"]
    B --> C["Compute Delta per resample"]
    C --> D["Repeat 1000 draws, seed 0"]
    D --> E["2.5 and 97.5 percentiles"]
    E --> F["Interval for Delta"]
    F --> G["Small sample: wide interval, no certainty"]
```
</details>

## 3. Hands-on implementation contract

Implement bootstrap(base,candidate,draws=1000,seed=0): return mean difference and 2.5/97.5 percentile interval using deterministic RNG and nearest-rank quantiles.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 33-paired-evals --exercise
```

## 4. Advanced assignment

Compare with exact McNemar test for paired binary data; stratify by task family and pre-register launch gates.

Figure: unpaired comparisons, correlated tasks and repeated tuning all invalidate naive certainty.

![What breaks a paired comparison](../../docs/diagrams/mermaid/33-paired-evals-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Unpaired comparison"] --> B["Between-task variation swamps Delta"]
    C["Correlated tasks"] --> D["Need cluster resampling"]
    E["Repeated tuning on same set"] --> F["Naive certainty is invalid"]
    B --> G["Compare on identical task IDs"]
    D --> G
    F --> G
```
</details>

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://developers.openai.com/api/docs/guides/agent-evals
