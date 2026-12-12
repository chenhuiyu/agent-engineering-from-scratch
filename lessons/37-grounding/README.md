# Evidence grounding and citation validation

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L3 · 60–120 min**

## 1. Theory, mathematics and trade-offs

A citation should point to an accessible source and support a claim. Existence checks cannot establish entailment. Store evidence IDs and versions; separate source authorization from factual verification. The lab checks exact quoted spans, which is useful but insufficient for paraphrases or multi-hop claims.

Figure: every claim needs evidence — supported claims cite it, unsupported ones abstain instead of inventing a source.

![Evidence grounding and citation validation — diagram](../../docs/diagrams/mermaid/37-grounding.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Claim"] --> B["Find evidence"]
    B --> C["Evidence supports?"]
    C -->|"yes"| D["Answer with citation"]
    C -->|"no"| E["Abstain"]
    C -->|"unclear"| E
    B --> F["No evidence found"]
    F --> E
```
</details>

## 2. Worked engineering example

An answer cites document A with a quote that exists only in B. Reject rather than guess a replacement.

Figure: a claim citing doc A with a quote that exists only in B is rejected, not repaired by guessing.

![Worked example: a quote that lives only in doc B](../../docs/diagrams/mermaid/37-grounding-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant A as Agent
    participant V as verify(claims, evidence)
    A->>V: claim cites doc A, quote Q
    V->>V: Q in evidence[A]?
    Note over V: Q exists only in doc B
    V-->>A: false, reject
    Note over A: do not guess a replacement
    A->>V: claim cites doc B, quote Q
    V-->>A: true
```
</details>

## 3. Hands-on implementation contract

Implement verify(claims,evidence): claims list of (id,quote), evidence maps allowed ID to text; return bool for all nonempty exact quotes. Empty claims fail.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 37-grounding --exercise
```

## 4. Advanced assignment

Create an entailment rubric and assess hallucinated citations, conflicting versions and abstention; separate retrieval and generation errors.

Figure: an existing source may still not support the claim; paraphrases and multi-hop claims need more than exact-quote checks.

![Existence is not entailment](../../docs/diagrams/mermaid/37-grounding-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Evidence exists"] --> B["Does it entail the claim?"]
    B -->|no| C["Unsupported: abstain"]
    B -->|yes| D["Answer with citation"]
    E["Exact quote match"] --> F["Useful but insufficient"]
    F --> G["Paraphrases and multi-hop claims need more"]
    G --> C
    H["Empty claims"] --> I["Fail"]
```
</details>

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://arxiv.org/abs/2005.11401

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Grounding asks whether a claim is supported by the cited evidence, not whether it sounds plausible. Break an answer into atomic factual claims; retain source span, version and scope. A citation can be real but irrelevant, stale or contradictory. Retrieval score is not entailment.

### Predict before revealing the answer

**Question:** Source says return window30 days; answer says 30 days and free shipping. Is the entire answer grounded?

<details><summary>Worked answer</summary>

Only first claim supported. The second needs evidence or removal/uncertainty. A single citation cannot cover unrelated claims. Evaluate supported claims/checked claims and necessary fact completeness separately.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def verify(claims,evidence):
    return bool(claims) and all(i in evidence and isinstance(q,str) and bool(q.strip()) and q in evidence[i] for i,q in claims)
```

</details>

```bash
python scripts/check.py 37-grounding
python scripts/check.py 37-grounding --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Create claims with direct support, missing evidence, negation, conflicting versions and correct-but-unsupported guesses. Map each claim to authorized spans. Compare citation-presence baseline and claim-level verifier; calibrate on human annotations and measure abstention, precision and coverage. Handle conflicts by authoritative version not recency alone.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
