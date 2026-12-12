<!-- landing-page -->
# Guarded edits

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../60-file-windows/README.md)

> **Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)** — the complete textbook treatment, with the story, the definitions, worked examples, the code explained line by line, the failure modes, the derivations, and exercises Q1–Q5 with full solutions.

**L4 · 90–180 min · Python 3.11+ standard library**

## What you will learn

- How to prove a file is unchanged before editing it, with a SHA-256 content digest.
- Why the fragment to replace must occur exactly once, and what ambiguous and absent mean.
- Why the hash must cover the whole file, not just the line being edited.
- How the avalanche property turns a digest into a proof, and how small the collision probability is.
- What optimistic concurrency costs when conflicts are rare, and when a lock becomes the better design.
- Where the teaching guard ends: atomic publication and the check-then-write race.

## What you need

- Python 3.11 or newer, standard library only.
- No GPU, no API key, no account, no network access.
- A terminal and a text editor.
- About 90–180 minutes, including the exercises.

## Where this lesson sits

- Builds on: [Lesson 59, AST index](../59-ast-index/README.md), which finds the definition, and [Lesson 60, file windows](../60-file-windows/README.md), which reads the exact lines.
- Leads to: [Lesson 62, pass@k](../62-pass-at-k/README.md), which turns from editing code to measuring models.
- In the textbook arc, this is the third of three chapters on code as context: finding definitions in Lesson 59, reading bounded windows in Lesson 60, and editing under a guard here (61).

## Done means

- All lab tests pass (see below).
- You can trace the three checks in order and explain why the hash comes first.
- You can compute the collision probability for a million revisions and say why it is negligible.
- You can explain why a line-only hash misses the collaborator's change, and what closes the check-then-write race.
- You can state when a guarded edit, a blind replace, and a three-way merge is the right tool.

## Run the lab

1. Read [test_lab.py](test_lab.py): each test names the contract it protects.
2. Implement `edit(text, expected_sha, old, new)` in [exercise.py](exercise.py).
3. Run the tests against your implementation:

```bash
python scripts/check.py 61-guarded-edits --exercise
```

4. Compare with the reference implementation:

```bash
python scripts/check.py 61-guarded-edits
```

The second command runs the same tests against [solution.py](solution.py).

## After the lab

- Read [DEEP_DIVE.md](DEEP_DIVE.md) for the advanced companion to this chapter.
- Continue to [Lesson 62, pass@k](../62-pass-at-k/README.md).

## Files

- [TEXTBOOK.md](TEXTBOOK.md) — the full chapter. Start here.
- [exercise.py](exercise.py) — the lab: implement the guarded edit.
- [solution.py](solution.py) — the reference implementation.
- [test_lab.py](test_lab.py) — the tests your implementation must pass.
- [DEEP_DIVE.md](DEEP_DIVE.md) — advanced reading: atomic publication, three-way merge, and a simulated two-editor experiment.
