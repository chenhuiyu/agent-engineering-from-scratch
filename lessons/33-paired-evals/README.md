# Paired evaluation and bootstrap intervals

<!-- landing-page -->

[中文讲义](README.zh-CN.md) · [Previous lesson](../32-budget/) · [Course home](../../README.md) · [Next lesson](../34-trace-evals/)

**Level:** L5 · **Suggested time:** 60–120 minutes · **Prerequisites:** Lessons 06 (the agent loop) and 13 (harness engineering)

## Read the full chapter

Start here: **[Textbook: How to tell whether an agent actually improved](TEXTBOOK.md)** — the complete book-style chapter. It starts from a prompt change that moved accuracy from 80 to 82, defines paired evaluation, delta, discordant pairs, the bootstrap, confidence intervals and clusters, works one example all the way through by hand, and builds a bootstrap from scratch — then shows how to read the interval, why pairing works, what breaks a paired comparison, the exact test for paired binary data, and how to freeze before measuring, ending with five common misunderstandings and worked exercises with full solutions. ([中文完整教材](TEXTBOOK.zh-CN.md))

**How to read it:** first pass, Sections 1–4, then do the lab; second pass, Sections 5–9, then run the research experiment and change one variable at a time.

After this lesson you will be able to compare two versions on identical tasks, put an honest interval around the difference, and say when the evidence is not enough to ship — see Done when below.

![Paired evaluation and bootstrap intervals](../../docs/diagrams/textbook/33-concept.svg)
*Figure: freeze the task set, run both versions on the same tasks, pair the results per task, and resample the pairs. Each step protects the comparison from a different kind of self-deception.*

## Hands-on lab

Implement `bootstrap(base, candidate, draws=1000, seed=0)` in [exercise.py](exercise.py). Return the mean difference and the 2.5/97.5 percentile interval using a deterministic RNG and nearest-rank quantiles. Raise `ValueError` for empty or mismatched inputs, non-binary values, or `draws` below 1.

Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py) first, write down the inputs, outputs, invariants and error paths, and implement the contract without copying the reference solution.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it.

```bash
# From the repository root — run the reference checks
python scripts/check.py 33-paired-evals
# Check your implementation against the acceptance tests
python scripts/check.py 33-paired-evals --exercise
```

You can also run the tests directly with `python -m unittest discover -s lessons/33-paired-evals -p 'test_lab.py' -v`.

After finishing, compare with [solution.py](solution.py) and explain why each branch exists.

Then run the research experiment in [research.py](research.py): on 100 tasks with 5 wins and 3 losses (delta 0.02), the paired interval is [-0.03, 0.08] — exactly half the width of the independent interval [-0.09, 0.13] — and both contain zero.

**Stretch:** compare with the exact McNemar test for paired binary data; stratify by task family and pre-register launch gates.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Links

- **Textbook:** [English](TEXTBOOK.md) · [中文](TEXTBOOK.zh-CN.md)
- **Lab:** [Exercise](exercise.py) · [Solution](solution.py) · [Tests](test_lab.py) · [Research code](research.py)
- **More:** [Deep dive](DEEP_DIVE.md) · [Research notebook](research.ipynb)
- **Further reading:** [OpenAI agent evals guide](https://developers.openai.com/api/docs/guides/agent-evals)
