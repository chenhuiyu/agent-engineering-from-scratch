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
