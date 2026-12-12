# Finite-language constrained decoding

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../04-llm-foundations/README.md)

**L2 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematics

Constrained decoding masks next tokens that cannot complete a valid output. For a finite set of token sequences a trie supports exact allowed-next lookup, including an explicit end-of-sequence sentinel. A valid syntax does not establish semantic correctness or authorization. This lab assumes tokenized sequences rather than a full JSON grammar.

![Finite-language constrained decoding](../../docs/diagrams/mermaid/64-constrained-decoding-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Finite valid sequences"] -->
    B["Match observed prefix"] -->
    C["Gather next IDs"] -->
    D["Allow explicit EOS"]
```
</details>

## 2. Worked example

Allowed sequences [1,2] and [1,3]; prefix [1] allows {2,3}, complete [1,2] allows EOS.

## 3. Hands-on lab

Implement allowed_next(sequences,prefix,eos=-1), reject eos inside sequences or prefix, return a set of token IDs.

Read [tests](test_lab.py), implement [exercise.py](exercise.py) independently, then review [solution.py](solution.py).

```bash
python scripts/check.py 64-constrained-decoding --exercise
python scripts/check.py 64-constrained-decoding
```

## 4. Ablation and advanced study

Implement trie caching and a grammar-based JSON decoder; test prefix/token boundary cases and separate schema validity from business rules.

Freeze seeds, inputs and budgets; define baseline and success metrics before comparison. Record failures and all versions. Distinguish this teaching component from production and full-paper replication.

## 5. Mastery check

Pass tests, add one original counterexample, submit a hand derivation and reproducible experiment report. Explain time/space complexity, assumptions and production gaps.

## 6. Primary reading

- https://arxiv.org/abs/2312.07104
