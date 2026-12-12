<!-- landing-page -->
# Apply a patch at exactly the lines it names

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L4 · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 61, especially guarded edits (Lesson 61)

## What you will learn

- What a line, a hunk, a span, a stale hunk, and the base are, and how they fit together.
- How to validate every hunk against the original file before applying anything.
- Why hunks are validated in ascending order but applied in descending order.
- How the overlap cursor catches hunks that claim the same line.
- What ascending application without adjustment does to a file, and how the shift explains it.
- How to compute a hunk's shift and a line's new index after the hunks above it.
- How the cost of validation stays linear in the size of the patch.
- How a two-phase design compares with a single-pass assembler.
- How exact matching, fuzzy matching, and diff parsing compare.
- How to test a patcher without any diff parser or file system: the contract is checkable from the code alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can apply a two-hunk patch by hand, in descending order, and say why.
- [ ] I can compute the shift of a hunk and the new index of a line below it.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `apply(lines, hunks)` in [exercise.py](exercise.py): validate all hunks against the original lines, reject stale or overlapping hunks with `ValueError`, and apply them in descending order.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 91-line-hunks

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 91-line-hunks --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: add insertion-only hunks with explicit anchors and compare exact matching versus fuzzy patch recovery; reject ambiguous matches.
The reference design is in the textbook, §12, Q5.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
