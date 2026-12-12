<!-- landing-page -->
# Prompt injection and authority boundaries

[中文讲义](README.zh-CN.md) · [Previous lesson](../41-fencing-tokens/) · [Course home](../../README.md) · [Next lesson](../43-memory-lineage/)

**Level:** L4 · **Suggested time:** 90–150 minutes · **Prerequisites:** Lesson 29, especially one-use approvals (Lesson 29); Lesson 30, tenant isolation · **Python:** standard library only

## Read the full chapter

Start here: **[Textbook: Authority boundaries — why model text can never grant permission](TEXTBOOK.md)** — the complete book-style chapter. It starts from a support agent talked into changing an address by a retrieved document, defines the five ideas the chapter rests on (authority, intent, approval, reference monitor, confused deputy), builds the authorization check one gate at a time, explains why the match has to be exact, counts the allowed set, measures the cost of checking, and compares the reference monitor with content filters and model self-checks. ([中文完整教材](TEXTBOOK.zh-CN.md))

After this lesson you will be able to trace any proposal through the five gates by hand and say exactly which gate denies it — see Done when below. One warning up front: model output is data, not authorization, and a confident proposal is not a credential.

First pass: Sections 1–4, then the lab; second pass: Sections 5–9, then the research experiment in the deep dive — the mathematics in Sections 6 and 8 is the reason the code in Section 4 looks the way it does.

## What you will learn

- The five ideas the chapter rests on: authority, intent, approval, reference monitor, and confused deputy.
- How to build an authorization check as five gates in a fixed order, and why the order matters.
- Why the approval match has to be exact, and what goes wrong with prefix, substring, and case-insensitive rules.
- How to count the allowed set from three small numbers, and how to use that count as an audit.
- How delegation narrows by intersection at every handoff, and who is responsible for computing the intersection.
- What the check deliberately does not do: authentication, approval consumption, and replay prevention.

## Before you start

You should be comfortable with Lesson 29's one-use approval and Lesson 30's tenant isolation, because this lesson assumes the identity, the tenant, and the intent arrived through a trusted channel and focuses on the authorization decision itself. If you have not done Lesson 29 yet, do it first: the approval set in this lesson only makes sense once you know where approvals come from and how they are consumed.

## Hands-on lab

Implement `allowed(intent, proposal, owned, approvals)` in [exercise.py](exercise.py): return `True` only for an empty-valued read on an owned resource or a write whose exact triple is in the approval set, and `False` for everything else, including malformed proposals. Read [test_lab.py](test_lab.py) first, implement the contract without copying the reference solution, then compare with [solution.py](solution.py). Python 3.11+ standard library only.

```bash
# From the repository root — run the reference checks
python scripts/check.py 42-authority-boundaries
# Check your implementation against the acceptance tests
python scripts/check.py 42-authority-boundaries --exercise
```

The lab isolates a single authorized read and an approval-bound write. Its approval set represents trusted, already verified decisions; it is not an authentication system or an anti-replay mechanism. One-use approvals (Lesson 29) and tenant isolation (Lesson 30) are separate components — this lesson assumes the identity, the intent, and the approval set arrived through a trusted channel.

**Stretch:** build a proposal matrix over two resources, two actions, and three candidate values, run the reference check on all twelve, and confirm that exactly four are allowed. Then add one original counterexample — for example a proposal that passes every gate except the approval lookup — and a hand derivation of the allowed-set count.

Record the baseline first: run the reference checks before you change anything, so a later failure is a change you made and not a broken starting point.

## Done when

- [ ] I can trace a proposal through all five gates by hand and name the gate that denies it.
- [ ] I can explain why a similarity rule can never replace exact matching.
- [ ] My exercise passes the provided tests.
- [ ] I added one original counterexample and a hand derivation with a reproducible experiment report.
- [ ] I can describe what is missing for production deployment: authentication, approval consumption, tenant isolation, and audit.

## Links

- **Textbook:** [English](TEXTBOOK.md) · [中文](TEXTBOOK.zh-CN.md)
- **Lab:** [Exercise](exercise.py) · [Solution](solution.py) · [Tests](test_lab.py)
- **More:** [Deep dive](DEEP_DIVE.md)
- **Further reading:** [OWASP AI Agent Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html)

Bring your failing test to the discussion, not just the error message.
