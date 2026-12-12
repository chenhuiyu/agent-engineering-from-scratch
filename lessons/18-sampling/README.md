# Numerical stability and sampling

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L1 · 60–120 min**

## 1. Theory, mathematics and trade-offs

Softmax converts logits to a categorical distribution. Subtract max(logits) before exponentiation: p_i=exp((z_i-max(z))/T)/sum_j exp((z_j-max(z))/T). This is mathematically equivalent and avoids overflow. Temperature must be positive; logits must be finite. Entropy H=-sum p log p measures distribution uncertainty, not truth. Greedy decoding and nucleus sampling trade diversity against reproducibility.

Figure: temperature reshapes the distribution after a numerically stable softmax — greedy is reproducible, sampling is diverse.

![Numerical stability and sampling — diagram](../../docs/diagrams/mermaid/18-sampling.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Logits"] --> B["Subtract max"]
    B --> C["Stable softmax"]
    C --> D["Temperature"]
    D --> E["Low T, near greedy"]
    D --> F["High T, diverse"]
    E --> G["Sample token"]
    F --> G
```
</details>

## 2. Worked engineering example

For logits [1000,1001], direct exp overflows; stable softmax yields roughly [.269,.731]. O(V) time and space for vocabulary size V.

Figure: direct exp overflows to inf; subtracting the max first gives the same math with exp(0) and exp(1), about 0.269 and 0.731.

![Naive vs stable softmax on logits 1000, 1001 — diagram](../../docs/diagrams/mermaid/18-sampling-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Logits 1000, 1001"] --> B["Naive exp"]
    B --> C["Overflow: inf"]
    A --> D["Subtract max first"]
    D --> E["exp 0, exp 1"]
    E --> F["Stable softmax"]
    F --> G["About 0.269, 0.731"]
    H["Same math"] --> I["No overflow"]
    J["Rules"] --> K["Temperature positive, logits finite"]
```
</details>

## 3. Hands-on implementation contract

Implement distribution(logits, temperature=1): return normalized probabilities, reject invalid inputs.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 18-sampling --exercise
```

## 4. Advanced assignment

Implement top-p using sorted probabilities and test deterministic seeded draws; compare entropy versus temperature.

Figure: greedy decoding takes the most likely token each step and is reproducible; nucleus sampling draws from the smallest set over p for diversity; entropy measures uncertainty, not truth.

![Greedy vs nucleus sampling — diagram](../../docs/diagrams/mermaid/18-sampling-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Greedy decoding"] --> B["Most likely token each step"]
    A --> C["Reproducible"]
    D["Nucleus top-p sampling"] --> E["Sample from smallest set over p"]
    D --> F["Diverse, less reproducible"]
    G["Temperature"] --> H["Low: sharper, near greedy"]
    G --> I["High: flatter, more diverse"]
    J["Entropy H"] --> K["Measures uncertainty, not truth"]
```
</details>

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://stanford-cs336.github.io/spring2025/

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Logits are unnormalized log scores. Softmax subtracts the maximum for numerical stability; temperature rescales logit differences. Greedy selects max, top-k restricts candidate count, nucleus keeps a minimum prefix whose probability mass reaches p. These change the distribution, not model knowledge or correctness.

### Predict before revealing the answer

**Question:** Probabilities [.6,.3,.1], top-p=.8. Which tokens remain and how are weights normalized?

<details><summary>Worked answer</summary>

Keep first two since .6<.8 and .9≥.8. Divide by .9 to get [2/3,1/3]. Threshold ties require a deterministic order; invalid temperature or all masked mass needs explicit handling.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
import math
def distribution(logits, temperature=1):
    if not logits or not math.isfinite(temperature) or temperature <= 0 or not all(map(math.isfinite, logits)):
        raise ValueError('invalid distribution')
    m=max(logits); w=[math.exp((x-m)/temperature) for x in logits]; s=sum(w)
    return [x/s for x in w]
```

</details>

```bash
python scripts/check.py 18-sampling
python scripts/check.py 18-sampling --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Sweep temperature, k and p on frozen logits, compare analytic distribution, empirical frequencies and entropy. Use stable softmax and a fixed seed, test huge logits, invalid ranges, ties and empty candidate set. To measure task quality run a separate held-out generation evaluation.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
