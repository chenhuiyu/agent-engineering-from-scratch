<!-- landing-page -->
# Reward hacking and proxy auditing

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L5 · **Suggested time:** 90–180 min with the exercises · **Prerequisites:** Lessons 45, 51, and 62, especially calibration and pass-at-k

## What you will learn

- What a proxy, a reward, a correctness label, a high-reward failure rate, and an audit are, and how they fit together.
- How to audit ten answers by hand: reward mean 0.747, accuracy 0.5, high-reward failure rate 0.6 at a threshold of 0.9.
- Why the mean reward hides the problem, and why all three audit numbers must be reported together.
- How best-of-N selection amplifies a small proxy disagreement: at a per-sample hacker probability of 0.1, best-of-8 has a 0.5695 chance of containing a high-reward wrong answer.
- How to read the failure rate as a conditional probability, and which of its three causes is moving under optimisation pressure.
- Why a failure rate from 5 rows has a standard error of about 0.219, and why an audit needs roughly 100 high-reward rows before you act on it.
- What the audit refuses to do: empty input, a threshold nobody clears, and a label that is not a boolean.
- Why a verifier that shares the proxy's shortcut turns the audit into a ceremony, and how to test independence with adversarial cases.
- How the audit compares with calibration, human review, and held-out verifiers.
- How to test the audit's exits without a database: the contract is checkable from the code alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can compute the reward mean, the accuracy, and the high-reward failure rate from a table by hand.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `audit(rows, threshold)` in [exercise.py](exercise.py): it returns the reward mean, the accuracy, and the high-reward failure rate, or `None` for the failure rate when no row clears the threshold; empty input and non-boolean labels raise `ValueError`.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 73-reward-audit

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 73-reward-audit --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: build a held-out audit that reports the failure rate at three thresholds after every training step, with a frozen verifier and slice sizes of at least 100 rows.
The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
