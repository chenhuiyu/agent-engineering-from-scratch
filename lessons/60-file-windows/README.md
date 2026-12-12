<!-- landing-page -->
# File windows

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../59-ast-index/README.md)

> **Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)** — the complete textbook treatment, with the story, the definitions, worked examples, the code explained line by line, the failure modes, the derivations, and exercises Q1–Q5 with full solutions.

**L3 · 90–180 min · Python 3.11+ standard library**

## What you will learn

- How to read an exact line range from a file, with a cap on how many lines one read may return.
- Why the range $(10, 20)$ contains 11 lines, and where the off-by-one error lives.
- Why a bounded read must return a truncation flag, and what happens when the caller ignores it.
- How to merge overlapping windows into fewer unique lines.
- How to page through a long range without reading any line twice.
- Why a window is only as good as the range it is given, and what a stale read costs.

## What you need

- Python 3.11 or newer, standard library only.
- No GPU, no API key, no account, no network access.
- A terminal and a text editor.
- About 90–180 minutes, including the exercises.

## Where this lesson sits

- Builds on: [Lesson 59, AST index](../59-ast-index/README.md), which finds the definition and its line span.
- Leads to: [Lesson 61, guarded edits](../61-guarded-edits/README.md), which turns the read into an edit under a revision guard.
- In the textbook arc, this is the second of three chapters on code as context: finding definitions in Lesson 59, reading bounded windows here (60), and editing under a guard in Lesson 61.

## Done means

- All lab tests pass (see below).
- You can compute the returned lines and the flag for a range and a cap without looking at the table.
- You can merge three overlapping windows by hand and say how many lines were saved.
- You can explain why a silent cap is worse than a flag, and why a raising cap is unusable.
- You can state when a whole-file read is right and when a window is right, and what each one costs.

## Run the lab

1. Read [test_lab.py](test_lab.py): each test names the contract it protects.
2. Implement `window(text, start, end, max_lines)` in [exercise.py](exercise.py).
3. Run the tests against your implementation:

```bash
python scripts/check.py 60-file-windows --exercise
```

4. Compare with the reference implementation:

```bash
python scripts/check.py 60-file-windows
```

The second command runs the same tests against [solution.py](solution.py).

## After the lab

- Read [DEEP_DIVE.md](DEEP_DIVE.md) for the advanced companion to this chapter.
- Continue to [Lesson 61, guarded edits](../61-guarded-edits/README.md).

## Files

- [TEXTBOOK.md](TEXTBOOK.md) — the full chapter. Start here.
- [exercise.py](exercise.py) — the lab: implement the bounded file window.
- [solution.py](solution.py) — the reference implementation.
- [test_lab.py](test_lab.py) — the tests your implementation must pass.
- [DEEP_DIVE.md](DEEP_DIVE.md) — advanced reading: revision-bound reads and comparative window strategies.
