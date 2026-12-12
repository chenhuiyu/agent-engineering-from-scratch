<!-- landing-page -->
# Grounding and citation validation

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L3 · **Suggested time:** 60–120 minutes · **Prerequisites:** Lessons 06 and 09, especially the agent loop and retrieval

## What you will learn

- What a claim, evidence, a span, support, and abstention are, and how they fit together.
- How to check one claim against the evidence it cites, with four guards in a deliberate order.
- Why a citation is a pointer, not a proof, and why counting citations is not grounding.
- How to tell supported, contradicted, and insufficient claims apart, and what to do with each.
- Why exact matching passes truncated substrings and negated quotes, and fails true paraphrases.
- How to measure a checker honestly: precision, recall, and grounding coverage.
- How the checker scales with claims and document length, and why spans beat whole documents.
- When exact matching is enough, and when an entailment judge is worth its cost.
- What production adds on top of the teaching checker: versions, entailment, and abstention tracking.
- What this lesson does not cover: building an entailment judge, or a production grounding service — the textbook names those as the next steps.
- How to test a checker without any model: the verification contract is checkable from the text alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can compute precision and recall from a fixture by hand.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `verify(claims, evidence)` in [exercise.py](exercise.py): claims are (evidence id, quote) pairs, evidence maps allowed ids to text; return true only when every claim is non-empty and its exact quote appears in the cited document, and false for an empty claim list.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 37-grounding

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 37-grounding --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: create an entailment rubric and assess hallucinated citations, conflicting versions and abstention; separate retrieval and generation errors.
The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
