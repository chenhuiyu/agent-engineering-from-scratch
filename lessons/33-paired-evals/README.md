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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Compare versions on identical tasks. Define per-task difference d=new−old; the mean is the marginal improvement. Pairing preserves shared difficulty. Resample whole pairs with replacement to estimate uncertainty; if tasks share a user or source, resample independent clusters. A confidence interval is not proof of equivalence.

### Predict before revealing the answer

**Question:** 100 tasks: both correct77, only old3, only new5, both fail15. Compute delta and explain significance.

<details><summary>Worked answer</summary>

Old=.80,new=.82, delta=.02; three regressions and five wins. McNemar exact two-sided for 8 discordances and minority3 is 2*(1+8+28+56)/256≈.727. This small paired effect is uncertain; do not call it significant or equivalent.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
import math,random
def bootstrap(base,candidate,draws=1000,seed=0):
    if not base or len(base)!=len(candidate) or draws<1 or any(v not in (0,1) for v in [*base,*candidate]): raise ValueError('samples')
    d=[b-a for a,b in zip(base,candidate)]; n=len(d); rng=random.Random(seed)
    samples=sorted(sum(rng.choice(d) for _ in range(n))/n for _ in range(draws))
    q=lambda p:samples[max(0,math.ceil(p*draws)-1)]
    return sum(d)/n,(q(.025),q(.975))
```

</details>

```bash
python scripts/check.py 33-paired-evals
python scripts/check.py 33-paired-evals --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Use per-pair d for bootstrap, compare independent resampling only as a deliberately mismatched baseline. Freeze minimum practical effect, use clustered resampling if needed; compare CI and exact binary test, report wins/losses and safety regressions, not just p-value. Keep test holdout untouched during tuning.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
