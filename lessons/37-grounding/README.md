# Evidence grounding and citation validation

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L3 · 60–120 min**

## 1. Theory, mathematics and trade-offs

A citation should point to an accessible source and support a claim. Existence checks cannot establish entailment. Store evidence IDs and versions; separate source authorization from factual verification. The lab checks exact quoted spans, which is useful but insufficient for paraphrases or multi-hop claims.

Figure: every claim needs evidence — supported claims cite it, unsupported ones abstain instead of inventing a source.

```mermaid
graph TD
    A["Claim"] --> B["Find evidence"]
    B --> C["Evidence supports?"]
    C -->|"yes"| D["Answer with citation"]
    C -->|"no"| E["Abstain"]
    C -->|"unclear"| E
    B --> F["No evidence found"]
    F --> E
```

## 2. Worked engineering example

An answer cites document A with a quote that exists only in B. Reject rather than guess a replacement.

## 3. Hands-on implementation contract

Implement verify(claims,evidence): claims list of (id,quote), evidence maps allowed ID to text; return bool for all nonempty exact quotes. Empty claims fail.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 37-grounding --exercise
```

## 4. Advanced assignment

Create an entailment rubric and assess hallucinated citations, conflicting versions and abstention; separate retrieval and generation errors.

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://arxiv.org/abs/2005.11401
