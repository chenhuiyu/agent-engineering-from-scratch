<!-- landing-page -->
# Tenant isolation and retrieval ACLs

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L4 · **Suggested time:** 60–120 min with the exercises · **Prerequisites:** Lessons 09 and 16, especially retrieval (Lesson 09) and security boundaries (Lesson 16)

## What you will learn

- Why authorization is a data-plane invariant, not a display rule, and why the filter must run before ranking, never after it.
- How to decide the candidate set from the stored owner field and an explicit public flag, against an actor from trusted authentication.
- Why a document scoring 99 that belongs to another tenant is invisible, and why relevance never overrides ownership.
- How a postfilter underfills results — measured, a recall of 0 against 1 for the prefilter on the same store and query — and how it leaks through scores, counts, and traces.
- What the isolation invariant is — returned documents are a subset of authorized ones, leak count zero — and how to test it on every query path.
- Why only the explicit boolean `True` makes a document public, and why a `public` flag of `1` is not public.
- How much prefiltering costs, why it saves ranking work instead of costing it, and why a shared cache entry is a leak with a hit rate.
- When a prefilter beats a postfilter, a generation filter, and a separate index per tenant — and when each of the others is the right tool.
- What this lesson does not cover: a production index, tenant-scoped caching, revocation propagation, or cross-system isolation — the textbook names those as the next steps.
- How to test isolation without any index: the contract is checkable from the returned IDs alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can trace two queries by hand, and say which documents each tenant sees and why.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `retrieve(actor, documents, k)` in [exercise.py](exercise.py): return the top-`k` IDs among the actor's own documents or explicitly public ones, sorted by score descending, then ID ascending.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 30-tenant-isolation

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 30-tenant-isolation --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: design a multi-tenant cache and test identity confusion, deleted documents, revocation, and audit visibility.
The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
