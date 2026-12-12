<!-- landing-page -->
# Direct preference optimization loss

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../49-ppo-objective/README.md)

> **Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)** — the complete textbook treatment, with the story, the definitions, worked examples, the code explained line by line, the failure modes, the derivations, and exercises Q1–Q5 with full solutions.

**L5 · 90–180 min · Python 3.11+ standard library**

## What you will learn

- Preference pairs: learning from "this one, not that one".
- The margin: how much more the policy prefers the chosen response than the reference did.
- The reference policy: the anchor that stops the policy from drifting.
- Beta: the temperature that sets how hard each pair pushes.
- The stable softplus: why the naive form overflows and the stable form does not.

## What you need

- Python 3.11 or newer, standard library only.
- No GPU, no API key, no account, no network access.
- A terminal and a text editor.
- About 90–180 minutes, including the exercises.

## Where this lesson sits

- Builds on: [Lesson 49, the PPO objective](../49-ppo-objective/README.md).
- Leads to: [Lesson 51, group-relative advantages](../51-grpo-advantages/README.md), which replaces the learned value baseline with a group of sampled answers.
- In the textbook arc, this chapter closes the RL-training mathematics sequence: returns (47), advantages (48), the PPO objective (49), and the DPO loss (50).

## Done means

- All lab tests pass (see below).
- You can compute the chapter's worked example by hand, without looking at the table.
- You can explain, in your own words, where the loss comes from — and where the reference fits in.
- You can state why a loss near zero does not mean the model is aligned, and what to measure instead.

## Run the lab

1. Read [test_lab.py](test_lab.py): each test names the contract it protects.
2. Implement `dpo_loss(chosen, rejected, ref_chosen, ref_rejected, beta)` in [exercise.py](exercise.py).
3. Run the tests against your implementation:

```bash
python scripts/check.py 50-dpo-loss --exercise
```

4. Compare with the reference implementation:

```bash
python scripts/check.py 50-dpo-loss
```

The second command runs the same tests against [solution.py](solution.py).

## After the lab

- Read [DEEP_DIVE.md](DEEP_DIVE.md) for the advanced companion to this chapter.
- Continue to [Lesson 51, group-relative advantages](../51-grpo-advantages/README.md).

## Files

- [TEXTBOOK.md](TEXTBOOK.md) — the full chapter. Start here.
- [exercise.py](exercise.py) — the lab: implement the DPO loss.
- [solution.py](solution.py) — the reference implementation.
- [test_lab.py](test_lab.py) — the tests your implementation must pass.
- [DEEP_DIVE.md](DEEP_DIVE.md) — advanced reading: the gradient verified by finite differences and a layered experiment sweeping beta on length-balanced pairs.

## Primary reading

- https://arxiv.org/abs/2305.18290
