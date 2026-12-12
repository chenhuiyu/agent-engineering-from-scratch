# Unbiased finite-sample pass@k

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../46-grouped-eval-splits/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematics

If n sampled completions contain c correct solutions, the HumanEval estimator is 1−C(n−c,k)/C(n,k), assuming exchangeable independent generation across completions and n≥k. Compute the no-success probability as a product rather than huge binomial coefficients. Aggregate per-problem estimates, not pooled completions. Correlated samples or test leakage change interpretation.

![Unbiased finite-sample pass@k](../../docs/diagrams/mermaid/62-pass-at-k-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Sample n completions"] -->
    B["Count c correct"] -->
    C["No-success probability"] -->
    D["One minus product"]
```
</details>

## 2. Worked example

n=5,c=2,k=2: 1−3/5×2/4=.7.

## 3. Hands-on lab

Implement pass_at_k(n,c,k) validating integer constraints and using a stable product.

Read [tests](test_lab.py), implement [exercise.py](exercise.py) independently, then review [solution.py](solution.py).

```bash
python scripts/check.py 62-pass-at-k --exercise
python scripts/check.py 62-pass-at-k
```

## 4. Ablation and advanced study

Compare pass@1, pass@5 and token cost with fixed n and task sets; bootstrap over problems, not individual completions.

Freeze seeds, inputs and budgets; define baseline and success metrics before comparison. Record failures and all versions. Distinguish this teaching component from production and full-paper replication.

## 5. Mastery check

Pass tests, add one original counterexample, submit a hand derivation and reproducible experiment report. Explain time/space complexity, assumptions and production gaps.

## 6. Primary reading

- https://arxiv.org/abs/2107.03374

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

pass@k estimates probability that at least one of k samples is correct. With n generated samples and c successes, unbiased estimator under uniform subset sampling is 1−C(n−c,k)/C(n,k), with zero numerator if k exceeds failures. It measures candidate availability, not verifier selection or deployment success.

### Predict before revealing the answer

**Question:** n=5,c=2,k=2. Compute estimate. Compare selecting one uniformly.

<details><summary>Worked answer</summary>

1−C(3,2)/C(5,2)=1−3/10=.7; random one success2/5=.4. Oracle best-of-two does not guarantee a learned verifier achieves .7. Avoid naive 1−(1−c/n)^k when computing finite-sample estimator.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def pass_at_k(n,c,k):
    if any(type(x) is not int for x in (n,c,k)) or not 0<=c<=n or not 1<=k<=n:
        raise ValueError("invalid sample counts")
    if n-c<k:return 1.
    import math
    # log1p retains accuracy when c is small compared to n
    return -math.expm1(sum(math.log1p(-c/(n-i)) for i in range(k)))
```

</details>

```bash
python scripts/check.py 62-pass-at-k
python scripts/check.py 62-pass-at-k --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Enumerate all k-subsets for small n and compare formula, test c=0,c=n,k=n and invalid k>n. Evaluate fixed candidate pools with actual verifier, report oracle availability, selected correctness and generation budget. Group uncertainty by task, not treating all completions as independent tasks.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
