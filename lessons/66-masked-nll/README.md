<!-- landing-page -->
# Masked sequence negative log-likelihood

[中文讲义](README.zh-CN.md) · [Previous lesson](../65-bpe/) · [Course home](../../README.md) · [Next lesson](../67-information-theory/)

**Level:** Core · **Suggested time:** 90–180 minutes · **Prerequisites:** Lessons 18 and 65, especially sampling (Lesson 18) and tokenization (Lesson 65)

## Read the full chapter

Start here: **[Textbook: Masked negative log-likelihood — pay only for the tokens you teach](TEXTBOOK.md)** — the complete book-style chapter. It starts from a chatbot trained on prompts it should never generate, defines the five ideas the chapter rests on (logits, softmax, negative log-likelihood, mask, reduction), computes a masked mean loss by hand, builds the max-shifted logsumexp line by line, derives the gradient, compares token-mean and sequence-mean reductions, and ends with exercises and full solutions. ([中文完整教材](TEXTBOOK.zh-CN.md))

After this lesson you will be able to compute a masked mean loss by hand and in code, and say exactly which positions the mean counts — see Done when below. One warning up front: the mask decides what the model is taught, not what it sees.

First pass: Sections 1–4, then the lab; second pass: Sections 5–9, then the deep dive — the mathematics in Sections 6 and 8 is the reason the code in Section 4 looks the way it does.

## What you will learn

- Which positions a masked mean loss counts, and which it ignores.
- How the max-shifted logsumexp stays exact while the naive formula overflows.
- What the gradient looks like, and where it flows at a masked position.
- How token-mean and sequence-mean reductions weigh long and short responses differently.
- Why a batch with no supervised positions must raise an error instead of returning zero.
- What the loss costs at full vocabulary size, and what to do about it.
- How to read a training loss and ask which mean it is.

## Chapter map

Sections 1–4 build the loss from one batch; Sections 5–6 cover failure modes and the gradient; Sections 7–9 cover reductions, the logsumexp mathematics, and the cost of a full vocabulary; Sections 10–13 compare reductions, list misunderstandings, work the exercises, and summarize.

The chapter is self-contained: every number in it is computed by hand first, then checked against the code.

## Hands-on lab

Implement `nll(logits, labels, mask)` in [exercise.py](exercise.py), returning the mean loss over supervised positions only, with input validation. Read [test_lab.py](test_lab.py) first, implement the contract without copying the reference solution, then compare with [solution.py](solution.py). Python 3.11+ standard library only.

```bash
# From the repository root — run the reference checks
python scripts/check.py 66-masked-nll
# Check your implementation against the acceptance tests
python scripts/check.py 66-masked-nll --exercise
```

The masked row is skipped before any validation, so a masked label of -100 is never examined — and a batch with no supervised positions must raise an error rather than return 0.

**Stretch:** add a length-mismatch test, then compare the token mean with the sequence mean on responses of unequal length and explain which one your data needs.

## Done when

- [ ] I can explain why the denominator is the supervised count, not the batch length.
- [ ] My exercise passes the provided tests.
- [ ] I added one original counterexample and a hand derivation with a reproducible experiment report.
- [ ] I can describe what is missing for production deployment.
- [ ] I can trace a three-row batch by hand before running the code.

## Links

- **Textbook:** [English](TEXTBOOK.md) · [中文](TEXTBOOK.zh-CN.md)
- **Lab:** [Exercise](exercise.py) · [Solution](solution.py) · [Tests](test_lab.py)
- **More:** [Deep dive](DEEP_DIVE.md)
- **Further reading:** [CrossEntropyLoss (PyTorch docs)](https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html)
- **Further reading:** [Attention Is All You Need](https://arxiv.org/abs/1706.03762)
