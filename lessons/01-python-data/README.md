<!-- landing-page -->
# 01. Python data and message contracts

[中文](README.zh-CN.md) · [Course home](../../README.md) · [Next: HTTP pagination](../02-http-pagination/README.md)

> **Read the full chapter:** [TEXTBOOK.md](TEXTBOOK.md) — the book-length version of this lesson, with the story, the definitions, the worked examples, the mathematics, and the exercises with full solutions. This page is only the landing page.

**Foundation · No prior agent experience · 60–90 minutes · Python 3.11+**

## Before you start

- Python 3.11 or later: check with `python --version`.
- Run all commands from the repository root, the directory that contains `scripts/check.py`.
- No API key, paid model, or GPU is needed for this lesson.

## What you will learn

- Treat a chat message as a data contract: a dictionary with exactly the fields `role` and `content`.
- Tell JSON syntax, message shape, and value validity apart — three gates, each with its own failure.
- See why a copied list can still share its contents, and when a fresh record or a deep copy is the fix.
- See why a caller cannot grant itself a `system` role by writing the word in a field.
- Count roles across a history in one pass, and state the time and space cost.
- Write a rejection test that names the exact input it rejects.

## Done when

- [ ] You can state the three gates — decode, shape, values — and which error each one produces.
- [ ] You can predict what happens when a shallow copy of a history is mutated, and say how to prevent it.
- [ ] You can explain why a `system` role from outside text is a claim, not an identity.
- [ ] Your implementation in [exercise.py](exercise.py) passes the lab tests.
- [ ] You have added one original rejection test of your own and watched it pass.

## Run the lab

Run the reference implementation's tests:

```bash
python scripts/check.py 01-python-data
```

Run the same tests against your own implementation in [exercise.py](exercise.py):

```bash
python scripts/check.py 01-python-data --exercise
```

Both commands run from the repository root. The first must pass before you start; the second must pass when your implementation is done.

## After the lab

- Read the [deep dive](DEEP_DIVE.md) for the advanced extension of this chapter.
- Continue to the next lesson when the lab tests pass.

## Files

| File | What it is |
|---|---|
| [TEXTBOOK.md](TEXTBOOK.md) | The full chapter: story, definitions, worked examples, mathematics, exercises with full solutions |
| [exercise.py](exercise.py) | Your implementation goes here — `parse_message` |
| [solution.py](solution.py) | The reference implementation the tests check against |
| [test_lab.py](test_lab.py) | The lab tests: one acceptance, five rejections |
| [DEEP_DIVE.md](DEEP_DIVE.md) | Advanced reading: identity, serialization, and the duplicate-key experiment |

[Next → HTTP and cursor pagination](../02-http-pagination/README.md)
