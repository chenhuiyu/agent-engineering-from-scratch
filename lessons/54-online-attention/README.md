# Online softmax and tiled attention

<!-- landing-page -->

[中文讲义](README.zh-CN.md) · [Previous lesson](../53-beam-search/) · [Course home](../../README.md) · [Next lesson](../55-kv-memory/)

**Level:** L5 (Advanced) · **Suggested time:** 90–180 minutes · **Prerequisites:** Lessons 01–05, [18 (sampling)](../18-sampling/) and basic linear algebra · **Stack:** Python 3.11+ standard library

**Foundation reading:** [Extended notes](../../docs/foundations/03-llm.md)

## Read the full chapter

Start here: **[Textbook: Online attention](TEXTBOOK.md)** — the complete book-style chapter. It starts from a weighted average that explodes, shows why subtracting the maximum changes nothing, works one complete example by hand, then builds the online recurrence — repair, don't restart — and the block merge that real GPU attention kernels are built on. It closes with the block-size experiment, everything that can go wrong, why GPUs care about the memory wall, five misunderstandings, and exercises Q1–Q5 with full solutions. ([中文完整教材](TEXTBOOK.zh-CN.md))

After this lesson you will be able to explain why naive softmax overflows, implement a streaming attention routine that never materializes the score matrix, and judge when the CPU recurrence stops standing in for a real GPU kernel — see Done when below.

![Online softmax and tiled attention](../../docs/diagrams/mermaid/54-online-attention-1.svg)
*Figure: the online update — a new score and value arrive, the running max updates, old sums are rescaled, and the result is numerator / z.*

## Hands-on lab

Implement `attention(pairs)` in [exercise.py](exercise.py): it consumes (score, vector) items one at a time and returns the weighted average, without ever materializing a probability vector. Reject empty input, nonfinite values, and dimension mismatch with `ValueError`. Read [test_lab.py](test_lab.py) first, implement the contract independently, then review [solution.py](solution.py). This is a CPU teaching recurrence, not a CUDA FlashAttention kernel.

```bash
# From the repository root — run the reference checks
python scripts/check.py 54-online-attention
# Check your implementation against the acceptance tests
python scripts/check.py 54-online-attention --exercise
```

After finishing, compare with [solution.py](solution.py) and explain why each branch exists. The lab runs entirely in the standard library — no GPU needed. Keep this teaching component distinct from production and from a full-paper replication.

**Stretch:** add a `merge` operation for two independently accumulated blocks; verify associativity up to floating point and explain GPU IO vs FLOPs.

Then run the experiment in [research.py](research.py): freeze seeds, inputs and budgets, define a baseline and success metrics before comparing, and record failures and all versions.

## Done when

- [ ] I can explain why subtracting the maximum preserves the weights and why the rescale repairs old state.
- [ ] My `attention(pairs)` passes the provided tests.
- [ ] I added one original counterexample, plus a hand derivation and a reproducible experiment report.
- [ ] I can explain the time/space complexity, assumptions, and production gaps.

## Links

- **Textbook:** [English](TEXTBOOK.md) · [中文](TEXTBOOK.zh-CN.md)
- **Lab:** [Exercise](exercise.py) · [Solution](solution.py) · [Tests](test_lab.py) · [Research code](research.py)
- **More:** [Deep dive](DEEP_DIVE.md) · [Research notebook](research.ipynb) · [Foundation reading](../../docs/foundations/03-llm.md)
- **Further reading:** [FlashAttention paper](https://arxiv.org/abs/2205.14135)
