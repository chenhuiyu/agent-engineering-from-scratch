<!-- landing-page -->
# Repository path containment and symlinks

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 42, especially authority boundaries

## What you will learn

- What a root, a relative path, a canonical path, containment, and a symlink are, and how they fit together.
- Why a path must be resolved before it is compared, and what resolution does to dots and symlinks.
- Why a string-prefix check fails in three different ways: sibling names, dot components, and symlinks.
- How many leading dot components escape a root of a given depth.
- What the containment check costs, and how that cost grows with path depth.
- What the check does not do: it is not a sandbox, not a permission system, and not race-proof.
- How to open the path the check returned, rather than the path that was requested.
- How the canonical check compares with a lexical check and with real sandboxing.
- How to test a boundary check, including the sibling case most implementations miss.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can trace a climb-out, a sibling escape, and a symlink escape by hand.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `resolve_inside(root, relative)` in [exercise.py](exercise.py): resolve the root strictly, reject absolute paths, join and resolve the candidate, test component ancestry, and return the canonical target.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 92-path-boundary

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 92-path-boundary --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: build a toy file-reading tool that checks a path and then opens the returned canonical target, and add a test where a symlink is swapped between the check and the open. The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
