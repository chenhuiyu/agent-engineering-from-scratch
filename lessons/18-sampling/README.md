# Numerical stability and sampling

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L1 · 60–120 min**

## 1. Theory, mathematics and trade-offs

Softmax converts logits to a categorical distribution. Subtract max(logits) before exponentiation: p_i=exp((z_i-max(z))/T)/sum_j exp((z_j-max(z))/T). This is mathematically equivalent and avoids overflow. Temperature must be positive; logits must be finite. Entropy H=-sum p log p measures distribution uncertainty, not truth. Greedy decoding and nucleus sampling trade diversity against reproducibility.

Figure: temperature reshapes the distribution after a numerically stable softmax — greedy is reproducible, sampling is diverse.

```mermaid
graph TD
    A["Logits"] --> B["Subtract max"]
    B --> C["Stable softmax"]
    C --> D["Temperature"]
    D --> E["Low T, near greedy"]
    D --> F["High T, diverse"]
    E --> G["Sample token"]
    F --> G
```

## 2. Worked engineering example

For logits [1000,1001], direct exp overflows; stable softmax yields roughly [.269,.731]. O(V) time and space for vocabulary size V.

## 3. Hands-on implementation contract

Implement distribution(logits, temperature=1): return normalized probabilities, reject invalid inputs.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 18-sampling --exercise
```

## 4. Advanced assignment

Implement top-p using sorted probabilities and test deterministic seeded draws; compare entropy versus temperature.

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://stanford-cs336.github.io/spring2025/
