# GRPO group-relative advantages

<!-- landing-page -->

[中文讲义](README.zh-CN.md) · [Previous lesson](../50-dpo-loss/) · [Course home](../../README.md) · [Next lesson](../52-reinforce-bandit/)

**Level:** L5 · **Suggested time:** 90–180 minutes · **Prerequisites:** Lessons 48–49, especially advantage estimation (Lesson 48) and the PPO objective (Lesson 49)

## Read the full chapter

Start here: **[Textbook: GRPO group-relative advantages](TEXTBOOK.md)** — the complete book-style chapter. It opens with four attempts at one math problem, shows how the group of answers becomes its own baseline so no separate critic is needed, works through the normalization step by step, runs a research experiment on how often a group teaches the policy nothing at all, and covers the failure modes, the reason for dividing by the spread, the cost of bigger groups, GRPO against PPO and RLOO, five common misunderstandings, and exercises Q1–Q5 with full solutions. ([中文完整教材](TEXTBOOK.zh-CN.md))

After this lesson you will be able to explain group-relative advantages, implement them, and judge when a group teaches the policy nothing — see Done when below.

## What you will learn

- The group as its own baseline: mean reward as expectation, spread as scale, no separate critic.
- The zero-signal group: when every answer is equally good, the policy learns nothing.
- The price of normalization: dividing by the spread, group-size cost, and GRPO against PPO and RLOO.

![Sample several responses to the same prompt, compute the group's mean and standard deviation, and normalize each reward into a relative advantage](../../docs/diagrams/textbook/51-concept.svg)
*Figure: the group, not a separate value model, supplies the baseline — each answer is compared against its own peers.*

## Hands-on lab

Implement `advantages(rewards, eps=1e-8)` in [exercise.py](exercise.py) for a nonempty group of finite rewards. Read [test_lab.py](test_lab.py) first, write down the inputs, outputs, invariants and error paths, and implement the contract without copying the reference solution. This lab computes advantages only — not the clipped policy objective, token masking or reference KL of full GRPO.

```bash
# From the repository root — run the reference checks
python scripts/check.py 51-grpo-advantages
# Check your implementation against the acceptance tests
python scripts/check.py 51-grpo-advantages --exercise
```

After finishing, compare with [solution.py](solution.py) and explain why each branch exists. Then run the research experiment in [research.py](research.py): it sweeps group size and success probability and measures how often a group carries zero signal.

**Stretch:** compare population and sample standard deviation, group sizes 2/8/32 and all-zero groups; separate prompt-level weighting from token-level weighting. Freeze seeds, inputs and budgets, and define the baseline and success metrics before comparing.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can hand-derive the worked example and write a reproducible experiment report.
- [ ] I can describe what is missing for production deployment.

## Links

- **Textbook:** [English](TEXTBOOK.md) · [中文](TEXTBOOK.zh-CN.md)
- **Lab:** [Exercise](exercise.py) · [Solution](solution.py) · [Tests](test_lab.py) · [Research code](research.py)
- **More:** [Deep dive](DEEP_DIVE.md) · [Research notebook](research.ipynb)
- **Further reading:** [GRPO paper](https://arxiv.org/abs/2402.03300)
