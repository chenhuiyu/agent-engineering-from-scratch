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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Constrained decoding masks tokens that would violate a grammar or finite-state language before sampling. Valid next tokens depend on current parser state; token boundaries may span several grammar characters. Renormalize remaining probability mass. Syntax constraints cannot ensure factual correctness or authority.

### Predict before revealing the answer

**Question:** Probabilities [.6,.3,.1], first token illegal. What is constrained distribution?

<details><summary>Worked answer</summary>

Remaining mass .4 gives [0,.75,.25]. If every candidate is invalid, report explicit dead end, not silently unmask. EOS allowed only at accepting state. A generated valid JSON object can still have wrong values.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def allowed_next(sequences,prefix,eos=-1):
    prefix=tuple(prefix)
    if eos in prefix:raise ValueError("prefix includes EOS")
    out=set()
    for seq in sequences:
        seq=tuple(seq)
        if eos in seq:raise ValueError("sequence includes EOS")
        if seq[:len(prefix)]==prefix:
            out.add(seq[len(prefix)] if len(seq)>len(prefix) else eos)
    return out
```

</details>

```bash
python scripts/check.py 64-constrained-decoding
python scripts/check.py 64-constrained-decoding --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Build a tiny grammar for fixed enumerations and strings, compare unconstrained generation plus parser repair vs masking. Test prefix-spanning tokens, dead ends, escapes and premature EOS. Report validity, rejection, latency and task correctness independently. Validate actual structured object and authority afterward.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
