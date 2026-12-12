# PPO clipped surrogate

<!-- landing-page -->

[中文讲义](README.zh-CN.md) · [Previous lesson](../48-gae/) · [Course home](../../README.md) · [Next lesson](../50-dpo-loss/)

**Level:** Core · **Suggested time:** 90–180 minutes · **Prerequisites:** Lessons 47–48, especially advantage estimation (Lesson 48)

## Read the full chapter

Start here: **[Textbook: PPO — why clipping depends on whether an action was good](TEXTBOOK.md)** — the complete book-style chapter. It starts from a training update that breaks a working chatbot, defines the five ideas the chapter rests on (policy, old policy, advantage, importance ratio, clip range), builds the clipped objective one case at a time, explains why the min flips with the sign of the advantage, works through the geometry and the mathematics, compares PPO with TRPO and the vanilla policy gradient, and ends with exercises and full solutions. ([中文完整教材](TEXTBOOK.zh-CN.md))

After this lesson you will be able to compute the clipped objective by hand and in code, and say exactly which sign combination trips people up — see Done when below. One warning up front: clipping is not a guarantee of bounded KL or monotonic improvement.

First pass: Sections 1–4, then the lab; second pass: Sections 5–9, then the research experiment — the mathematics in Sections 6 and 8 is the reason the code in Section 4 looks the way it does.

![Three-step pipeline from old action probability to clipped surrogate](../../docs/diagrams/textbook/49-concept.svg)
*Figure: old and new action probabilities become a ratio, the ratio meets the signed advantage, and the clipped surrogate comes out — the sign of the advantage decides which end of the clip matters.*

## Hands-on lab

Implement `objective(ratio, advantage, epsilon)` in [exercise.py](exercise.py), returning the scalar objective to maximize, with input validation. Read [test_lab.py](test_lab.py) first, implement the contract without copying the reference solution, then compare with [solution.py](solution.py). Python 3.11+ standard library only.

```bash
# From the repository root — run the reference checks
python scripts/check.py 49-ppo-objective
# Check your implementation against the acceptance tests
python scripts/check.py 49-ppo-objective --exercise
```

Then run the research experiment in [research.py](research.py): it plots the objective against the ratio for positive and negative advantage and measures the slopes, not just the values — the slopes show where the clip has switched the incentive off. Freeze seeds, inputs and budgets; define baseline and success metrics before comparison, and record failures and all versions.

The objective is something to maximize; most optimizer code minimizes a loss instead, so the loss is the negative of the objective — forget the sign and you train the policy to do the exact opposite of what you intended.

**Stretch:** plot the objective vs. ratio for A = ±1 and explain why value loss, entropy and KL monitoring are separate parts of training.

## Done when

- [ ] I can explain why the clip binds at the top for a good action and at the bottom for a bad one.
- [ ] My exercise passes the provided tests.
- [ ] I added one original counterexample and a hand derivation with a reproducible experiment report.
- [ ] I can describe what is missing for production deployment.

## Links

- **Textbook:** [English](TEXTBOOK.md) · [中文](TEXTBOOK.zh-CN.md)
- **Lab:** [Exercise](exercise.py) · [Solution](solution.py) · [Tests](test_lab.py) · [Research code](research.py)
- **More:** [Deep dive](DEEP_DIVE.md) · [Research notebook](research.ipynb)
- **Further reading:** [Proximal Policy Optimization Algorithms](https://arxiv.org/abs/1707.06347)
