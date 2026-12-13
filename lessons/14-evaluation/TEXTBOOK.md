# Evaluation: measure the task, not the eloquence

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 06 and 13, especially the agent loop and the harness

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have run a real evaluator on real fixtures and seen a high aggregate score hide a total failure on one label. Second pass: Sections 5–9, then design the paired comparison in Section 12, Q4, and change one variable at a time.

The mathematics in Sections 6 and 8 is the reason the engineering in Sections 5 and 7 exists. Read them in that order and the confidence interval will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A fluent answer that changed nothing](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the evaluator](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: how many cases before a difference means anything?](#chapter-section-6)
- [7. From code to a measurement instrument](#chapter-section-7)
- [8. The mathematics of sample size](#chapter-section-8)
- [9. The cost of measuring](#chapter-section-9)
- [10. Outcome, process, and rubric: three evaluators, three jobs](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A fluent answer that changed nothing

A test set has nine lookups and one refund. The model passes nine cases. What does 90% conceal?

![Three-panel example: All lookups correct — 9 / 9 — The majority class dominates. / Refund is wrong — 0 / 1 — The aggregate hides this failure. / Report both levels — Overall 90%; refunds 0 / 1 — One refund is too few; add cases.](../../docs/diagrams/textbook/14-mobile-example.svg)
**Figure 14.1.** One refund is too few; add cases.

Imagine you run a small online shop. A customer writes in: "Please cancel order A100." Your agent replies, in perfect English: "Of course! Your order A100 has been cancelled, and a refund of S\$42.90 is on its way. Is there anything else I can help you with?"

The customer is delighted. The reply is polite, complete, and confident. There is only one problem: the agent never called the cancellation tool. Order A100 is still shipping. No refund exists. The words were flawless and the task failed completely.

Now imagine a second agent. It cancels the order correctly, but its reply is terse: "Cancelled." A human reader grading on fluency would mark the first agent higher and the second lower. A customer checking their bank account would do the opposite.

This is the whole problem of evaluation in one story. **A language model produces text, but an agent is judged by what happens in the world.** If your evaluation reads only the final answer, the fluent liar wins and the terse worker loses. If your evaluation checks the environment, the tool calls, and the authorization, the ranking flips to the correct one.

> **Key idea.** Evaluate the task, not the eloquence of the response. Define success before you compare prompts or models, write it down as a check a program can run, and report the denominator and the failure categories, not only an aggregate score. If you remember one sentence from this chapter, remember that one.

The rest of this chapter is the engineering that makes that sentence practical: golden datasets, honest scoring, sample size, and release gates.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any dataset, any metric, or any code, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later number will feel mysterious.

### evaluation

An evaluation is a measurable contract for task success. It fixes a set of tasks, a rule for deciding whether each task succeeded, and a way of reporting the results. A task is one unit of work with a known input and a known expected outcome. The contract is written before the system is run, not invented afterwards to flatter the result.

### golden dataset

A golden dataset is a frozen set of tasks with known inputs, expected outcomes, and constraints. Here *frozen* means the tasks and the expected answers do not change while you compare variants. If the dataset moves while you measure, you cannot tell whether the system improved or the test got easier.

### accuracy

Accuracy is the fraction of tasks answered correctly. In symbols, $\text{accuracy} = \frac{C}{N}$, where $C$ is the number of correct tasks and $N$ is the total number of tasks. Here $C$ counts the tasks the system got right, $N$ counts every task it was given, including the ones where it crashed, and the fraction $C/N$ is a number between $0$ and $1$. A task the system never attempted still belongs in $N$.

### judge

A judge is whatever decides whether a task succeeded. A deterministic judge is a program: it compares a value, checks a state, or matches a sequence. A model judge is a language model asked to grade an output, and a human judge is a person doing the same. Deterministic judges are exact and cheap; model and human judges handle open-ended answers but need calibration, because they disagree with each other and with themselves.

### regression

A regression is a case that used to pass and now fails. A regression test is an evaluation run whose job is to catch exactly that: the same frozen tasks, run again after a change, compared case by case. An aggregate score can improve while a critical case regresses, and only a per-case comparison catches it.

Notice what is missing from these definitions. There is no mention of a particular model, a particular benchmark, or a particular prompting trick. That is deliberate. Evaluation is a measurement idea, not a model idea. You can understand all of it with a toy classifier and a hundred labeled cases, no GPU, no API key, no account. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: **task success and answer quality are different measurements**. Task success asks whether the environment reached the required state: was the order cancelled, was the refund issued, was the booking made. Answer quality asks whether the text was fluent, polite, or well formatted. A system can score highly on one and zero on the other, and the shop story in Section 1 is the proof. Report them separately, always.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us evaluate a deterministic classifier over labeled cases, because it is the smallest system where every evaluation mistake is visible. The classifier takes an input and returns a label. The evaluator compares the returned label with the expected label, counts the matches, and breaks the counts down by label.

Take the acceptance test first, because it is the whole contract in three lines:

```python
r = evaluate(lambda x: "a", [(1, "a"), (2, "b")])
assert r["accuracy"] == 0.5 and r["by_label"]["b"]["correct"] == 0
assert evaluate(lambda x: x, [])["accuracy"] is None
assert evaluate(lambda x: 1 / 0, [(1, "a")])["correct"] == 0
```

Read it slowly. The predictor always returns `"a"`, no matter what it is given. There are two cases: `(1, "a")`, which it gets right, and `(2, "b")`, which it gets wrong. So $C = 1$, $N = 2$, and $\text{accuracy} = \frac{1}{2} = 0.5$. The per-label breakdown says label `"b"` had one case and zero correct. That breakdown is the point of the exercise: the aggregate $0.5$ does not tell you *which* label failed, and the breakdown does.

The second line is the empty-set rule: with no cases, $N = 0$, and accuracy is not $0$, it is `None`. Dividing by zero would be a crash; reporting $0$ would be a lie, because $0$ means "everything failed" and nothing was attempted. `None` means "no measurement exists", and that is the honest answer.

The third line is the exception rule: a predictor that raises an exception counts as incorrect. It does not crash the evaluator, it does not skip the case, and it does not remove the case from the denominator. It counts as one failure, because from the customer's point of view a crash and a wrong answer are the same thing: the task did not get done.

![A shop counter with the agent announcing Cancelled while the order box behind stays sealed and stamped SHIPPING; checklist total 2, correct 1, accuracy 0.5](../../docs/diagrams/textbook/14-shop-counter.svg)

**Figure 14.2.** The agent announces "Cancelled!" while the order box behind the counter is still sealed and stamped SHIPPING. Total 2, correct 1, accuracy 0.5 — and label b has zero correct. Fluent words are not task success. Fixture numbers from Section 3.

Now the worked example that makes the aggregate dangerous. Suppose the shop receives 100 requests: 90 are refunds and 10 are cancellations. A lazy predictor always answers `"refund"`. Run it through `evaluate`:

```python
cases = [(i, "refund") for i in range(90)] + [(i, "cancel") for i in range(90, 100)]
r = evaluate(lambda x: "refund", cases)
# {'total': 100, 'correct': 90, 'accuracy': 0.9,
#  'by_label': {'refund': {'total': 90, 'correct': 90},
#               'cancel': {'total': 10, 'correct': 0}}}
```

The aggregate is $0.9$, a score most teams would celebrate. The breakdown says the system got every single cancellation wrong: $0$ correct out of $10$. If cancellations are the cases that cost money when mishandled, the $0.9$ is not a good score. It is a majority-class baseline hiding a total failure on the rare label, and the only thing that exposes it is reporting `by_label` alongside the aggregate.

Change the mix to 80 refunds and 20 cancellations and the same lazy predictor scores $0.8$ with $0$ out of $20$ cancellations correct. The aggregate moves, the failure does not. **A single number can improve while the important subgroup stays at zero, and only a per-label table catches it.**

| Predictor | Total | Correct | Accuracy | Refund | Cancel |
|---|---|---|---|---|---|
| Always `"refund"`, 90/10 mix | 100 | 90 | 0.9 | 90/90 | 0/10 |
| Always `"refund"`, 80/20 mix | 100 | 80 | 0.8 | 80/80 | 0/20 |
| Always `"a"`, test fixture | 2 | 1 | 0.5 | — | — |

Three things in this table deserve attention.

First, **the denominator is a decision, not a detail**. The exception case stays in $N$, the empty set returns `None` instead of $0$, and the rare label stays in the report even when it is small. Every one of those choices is a place where a careless evaluator can inflate a score by shrinking what it counts.

Second, **accuracy is a property of the dataset mix as much as of the system**. The same lazy predictor scores $0.9$ on one mix and $0.8$ on another without changing a line of code. Comparing two systems on different mixes, or the same system before and after the mix changed, is meaningless. Freeze the dataset first, then compare.

Third, notice what does not happen. The evaluator never reads the predictor's explanation, never asks a model whether the answer "sounds right", and never gives partial credit for a confident wrong answer. It compares a returned value with an expected value. That strictness is the point: a deterministic judge cannot be flattered.

<a name="chapter-section-4"></a>

## 4. Building the evaluator

Here is the complete evaluator. It is eleven lines long, and you should read every one of them, because there is nothing else hiding behind it — no framework, no hidden state, no magic.

```python
def evaluate(predict, cases):
    total = correct = 0
    by_label = {}
    for x, y in cases:
        total += 1
        stat = by_label.setdefault(y, {"total": 0, "correct": 0}); stat["total"] += 1
        try: ok = predict(x) == y
        except Exception: ok = False
        if ok: correct += 1; stat["correct"] += 1
    return {"total": total, "correct": correct, "accuracy": correct / total if total else None, "by_label": by_label}
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`total = correct = 0` creates the two counters. `total` counts every case seen, `correct` counts the ones answered right. Both start at zero, and `total` is incremented for every case without exception, which is what makes the denominator honest.

`by_label = {}` creates the per-label breakdown. It is a dictionary from a label to its own `{"total": 0, "correct": 0}` pair, and it is empty at the start because the evaluator does not know in advance which labels exist. A label appears in the report only when a case with that label is seen, which is why the empty set returns an empty dictionary rather than a guess about the labels.

`for x, y in cases` walks the cases in order. Each case is a pair: `x` is the input handed to the predictor, `y` is the expected label. The order matters only for reproducibility: the same cases in the same order give the same counts, and a shuffled order gives the same counts too, because addition does not care about order. What the loop does not do is shuffle, sample, or skip. Every case is evaluated, exactly once.

`total += 1` happens before anything else in the loop body, and `stat["total"] += 1` happens right after it. The case is counted in the denominator before the predictor is even called. That ordering is deliberate: if the predictor crashes, the case is already counted, and there is no code path where a crash removes a case from $N$.

`try: ok = predict(x) == y` is the single decision point of the whole function. It calls the predictor and compares the result with the expected label using `==`. Two things deserve attention here. First, the comparison is exact equality, not similarity: `"refund"` and `"Refund"` are different labels, and a predictor that returns the right idea in the wrong spelling fails.

That strictness is a teaching choice, and Section 5 explains what production does instead. Second, the predictor is injected: `evaluate` never imports a model, never opens a network connection, and never knows what the predictor is. That injection is what makes the evaluator testable with a five-line lambda.

`except Exception: ok = False` is the exception rule from Section 3, expressed as code. Any exception from the predictor — a division by zero, a missing key, a timeout — becomes `ok = False`. The evaluator does not record which exception happened, and that is a deliberate limitation: the teaching evaluator counts failures, it does not diagnose them. A production evaluator records the exception type and message per case, because "crashed" and "wrong label" are different failure categories that need different fixes. Section 9 returns to this.

`if ok: correct += 1; stat["correct"] += 1` increments both the global and the per-label correct counts, and only when the answer matched. There is no partial credit, no bonus for a close answer, and no penalty beyond the single missing count. The symmetry with the total increments is the whole accounting: every case adds one to a total, and a correct case adds one to a correct count.

The return line assembles the report: `{"total": total, "correct": correct, "accuracy": correct / total if total else None, "by_label": by_label}`. The accuracy is $\frac{C}{N}$ when $N > 0$ and `None` when $N = 0$. That conditional is the empty-set rule, and it is the only place in the function where a division happens, which is why the function can never raise a division-by-zero error of its own.

### Trying it with the fixtures

Run the three acceptance cases from Section 3 and the majority baseline, and check that the answers match your hand computation:

```python
assert evaluate(lambda x: "a", [(1, "a"), (2, "b")])["accuracy"] == 0.5
assert evaluate(lambda x: x, [])["accuracy"] is None
assert evaluate(lambda x: 1 / 0, [(1, "a")])["correct"] == 0
cases = [(i, "refund") for i in range(90)] + [(i, "cancel") for i in range(90, 100)]
assert evaluate(lambda x: "refund", cases)["by_label"]["cancel"]["correct"] == 0
```

These assertions are the contract, written as checks. If your implementation in [exercise.py](exercise.py) passes them, it agrees with the hand computation. Run them with `python scripts/check.py 14-evaluation --exercise`.

### What this code is not

This is not an agent evaluation. It evaluates a classifier, a function from one input to one label, with no tools, no state, and no side effects. It does not check whether a tool was called, whether an authorization preceded a write, or whether the environment changed. Those checks belong to Lesson 34, trace evaluation, and this chapter's Section 10 explains how the two compose.

It is also not a benchmark. A benchmark is a public dataset with a leaderboard, and leaderboards invite tuning on the test set, which Section 5 calls the cardinal sin of evaluation. This evaluator is a private instrument: your tasks, your expected outcomes, your frozen dataset, your release gate. Treat it as a measuring tape, not a trophy.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

An evaluator that only works when the dataset is clean and the system is honest is a demo. The interesting part of the design is the failure modes, because a measurement instrument meets far more misleading numbers in production than clean ones. There are five failure modes in this chapter, and one silent danger outside the code.

**Tuning on the test set.** This is the cardinal sin. If you look at the failing cases, fix the system to pass those exact cases, and then report the same cases as your result, the score measures memorization, not ability. The fix is structural, not moral: split the data into a development set you may inspect and a test set you may not, and report the test set only once per release candidate.

The moment the test set becomes a debugging tool, it stops being a test set. **A test set you tuned on is a training set with a better name.**

**The aggregate that hides a regression.** An aggregate score can improve while a critical subgroup regresses. The majority baseline in Section 3 is the simplest version: $0.9$ overall with $0$ out of $10$ cancellations. The production version is subtler: overall accuracy rises from $0.80$ to $0.82$ while the cancellation label falls from $0.70$ to $0.55$. The team ships, and the cancellations break. The fix is the per-label table and a per-case paired comparison, which Section 7 makes precise. Never ship on an aggregate alone.

**The judge that flatters.** A model judge can be biased in ways a deterministic judge cannot: it prefers longer answers, it prefers the answer it would have given itself, it is fooled by confident phrasing, and it can be manipulated by text in the output it is grading. The shop story is the extreme case: a fluent claim of success that a text-reading judge would pass.

The fix is calibration: before trusting a model judge, grade a labeled sample of cases by hand, measure the judge's agreement with the humans, and report the disagreement rate alongside every score the judge produces. A judge whose error rate you have not measured is a rumor, not an instrument.

**Stochastic systems, single runs.** A system that samples from a model gives a different answer on Tuesday than on Monday, even with the same input. A single run of a stochastic system measures one sample, not the system. The fix is to repeat trials with a fixed configuration, record the variance, and report the spread alongside the mean. If two variants differ by less than the run-to-run variance, the difference is noise until proven otherwise. Section 6 quantifies exactly how much data that proof needs.

**The missing denominator.** A report that says "we fixed 12 failures" without saying out of how many is not a report. A report that says "accuracy $0.95$" without saying $N = 20$ is not a report either, because $19$ out of $20$ and $950$ out of $1000$ are the same fraction with wildly different meanings. The fix is a rule: every score travels with its denominator, its failure categories, and its dataset version. If any of the three is missing, the number is not quotable.

> **Common mistake.** Reporting accuracy on the cases the system attempted, and quietly dropping the cases where it crashed or timed out. The crashed cases are failures, and dropping them inflates the score by exactly the fraction that was hardest. The teaching evaluator gets this right by construction: `total` is incremented before the predictor runs, and an exception counts as incorrect. Check your production evaluator for the same property, and be suspicious of any score whose denominator you cannot reproduce.

<a name="chapter-section-6"></a>

## 6. The hard question: how many cases before a difference means anything?

So far the chapter has treated a score as a fact. Now ask the question that turns a score into evidence: if agent A solves $80$ out of $100$ tasks and agent B solves $82$ out of $100$, is B better? The honest answer is that you do not know yet, and the arithmetic says why.

Start with one task. Suppose the true success probability is $p$. Here $p$ is the probability that the system succeeds on a randomly drawn task from the same distribution as the dataset. One task is a Bernoulli trial: it succeeds with probability $p$ and fails with probability $1 - p$. The variance of one Bernoulli trial is $p(1 - p)$, where $p$ is the success probability and $1 - p$ is the failure probability.

Now $N$ independent tasks. The observed accuracy is the average of $N$ Bernoulli trials, so its variance is $\frac{p(1 - p)}{N}$, where $p$ is the true success probability and $N$ is the number of tasks. The standard error is the square root of that variance:

$$\text{SE} = \sqrt{\frac{p(1 - p)}{N}}$$

Here $\text{SE}$ is the standard error of the observed accuracy, $p$ is the true success probability, $1 - p$ is the true failure probability, and $N$ is the number of tasks. The standard error is the typical size of the wobble: the observed accuracy will usually land within about one standard error of the truth, and within about two standard errors most of the time.

Work it out for numbers you can feel. Take $p = 0.8$ and $N = 100$. Then $\text{SE} = \sqrt{\frac{0.8 \times 0.2}{100}} = \sqrt{0.0016} = 0.04$. The observed accuracy wobbles by about four percentage points. A $95\%$ confidence interval is roughly the estimate plus or minus $1.96$ standard errors, so $0.8 \pm 1.96 \times 0.04$, which is $0.8 \pm 0.078$, or the interval $[0.72, 0.88]$. An agent that truly succeeds $80\%$ of the time will routinely score anywhere from $72\%$ to $88\%$ on a hundred tasks.

Now the same $p = 0.8$ with $N = 10$. Then $\text{SE} = \sqrt{\frac{0.8 \times 0.2}{10}} = \sqrt{0.016} \approx 0.126$. The $95\%$ interval is $0.8 \pm 1.96 \times 0.126$, which is $0.8 \pm 0.248$, or $[0.55, 1.05]$. The top of the interval is above $1$, which is impossible for a probability, and that impossibility is itself the message: **ten cases cannot distinguish $0.8$ from $0.6$ or from $1.0$**.

The editorial question in this lesson's dataset — agent A solves $8$ out of $10$ with one unauthorized effect, agent B solves $7$ out of $10$ with none — cannot be settled by the $0.8$ versus $0.7$ gap, because the gap of $0.1$ is smaller than the standard error of $0.126$.

The safety gate, not the accuracy gap, is what decides that comparison, and Section 7 says why.

The table below is worth memorizing, because it is the answer to "how many cases do I need" for the common case of $p = 0.8$:

| $N$ | $\text{SE}$ | $95\%$ interval around $0.8$ |
|---|---|---|
| 10 | 0.126 | $[0.55, 1.05]$ — meaningless |
| 100 | 0.04 | $[0.72, 0.88]$ |
| 400 | 0.02 | $[0.76, 0.84]$ |
| 1000 | 0.013 | $[0.77, 0.83]$ |
| 1537 | 0.01 | $[0.78, 0.82]$ — a $\pm 2$ point interval |

Read the table and notice two things. First, the standard error shrinks with the square root of $N$, not with $N$ itself: quadrupling the dataset only halves the wobble. Going from $100$ to $400$ cases buys the same improvement as going from $400$ to $1600$. Second, a $\pm 2$ point interval at $p = 0.8$ needs about $1537$ cases, because $N = \frac{p(1 - p)}{\text{SE}^2} = \frac{0.16}{0.01^2} = 1600$ for a standard error of $0.01$, and the $95\%$ interval calculation refines that to $1537$.

If a vendor claims a two-point improvement measured on $100$ cases, the claim is noise wearing a lab coat.

Now the assumptions, because they matter as much as the formula. The derivation assumed the tasks are independent, that every task is drawn from the same distribution, and that $p$ is a single number describing the system. Real evaluations violate all three. Tasks from the same user, the same conversation, or the same environment are correlated: if the system misunderstands one user, it misunderstands their next ten tasks too, and $100$ rows from $10$ users are not $100$ independent observations.

Tasks drift: the product changes, the users change, and last quarter's $p$ is not this quarter's $p$. And a single $p$ hides the per-label structure that Section 3 showed matters more than the aggregate.

So the confidence interval is not a prediction of a real system's future performance. Treat anyone who quotes it as one with suspicion. It is a teaching model, and its value is what it motivates: bigger frozen datasets for the decisions that matter, paired comparisons on the same tasks instead of independent samples, and humility about small gaps.

The interval is the reason the engineering exists. It tells you that a two-point gap on a hundred cases is a rumor, whatever the model, and that the fix is structural — more cases, paired tasks, frozen datasets — not a better prompt.

<a name="chapter-section-7"></a>

## 7. From code to a measurement instrument

Up to now we have talked about the evaluator as code. It is useful to step back and describe it as a measurement instrument, because the instrument view makes the design's promises explicit — and explicit promises can be tested.

An instrument has four parts: the **tasks** it measures on, the **grader** that decides success, the **report** it produces, and the **gate** that turns the report into a decision. The teaching evaluator implements the first three and leaves the fourth to you. That division is deliberate: the gate is a policy decision, and policy decisions belong to the team, not to the measuring tape.

The report has three layers, and each layer answers a different question:

- **The aggregate** answers "how good is it overall?" It is $\text{accuracy} = \frac{C}{N}$, where $C$ is the number of correct tasks and $N$ is the total number of tasks. It is the number for the headline, and the least informative number in the report.
- **The per-label table** answers "where does it fail?" It is `by_label`, the dictionary that maps each label to its own total and correct counts. It is the number for the debugging session, and the one that caught the majority baseline in Section 3.
- **The paired comparison** answers "did it actually improve?" It compares two systems on the same tasks, case by case, and counts how often each one wins. The paired difference is $\Delta = \frac{W - L}{N}$, where $W$ is the number of tasks the new system wins, $L$ is the number it loses, and $N$ is the number of tasks both attempted. Here $W$ counts the tasks where the new system succeeded and the old one failed, $L$ counts the tasks where the old one succeeded and the new one failed, and the ties cancel out.

Work the paired comparison by hand, because it is the single most useful evaluation technique in this chapter. Ten tasks, two systems. The new system wins $2$, loses $1$, and ties on $7$. Then $\Delta = \frac{2 - 1}{10} = 0.1$, a ten-point improvement. But the improvement rests on $3$ discordant tasks — the $2$ wins and the $1$ loss — and the other $7$ tasks say nothing at all about which system is better.

A paired comparison on $100$ tasks where the systems differ on only $3$ of them is a comparison decided by $3$ tasks, no matter how big $N$ looks. Report the discordant count alongside the delta, always. A delta of $0.1$ on $3$ discordant tasks is a hint; the same delta on $30$ discordant tasks is evidence.

![Two runners A and B over ten hurdles; seven ties greyed out, B alone clears two, A alone clears one; scoreboard delta 0.1](../../docs/diagrams/textbook/14-paired-runners.svg)

**Figure 14.3.** Two systems race the same ten hurdles: seven are ties (greyed out), B alone clears two, A alone clears one. Delta 0.1 rests on just 3 deciding hurdles. Worked numbers from Section 7.

The gate is where the measurement becomes a decision, and it needs three ingredients that no single score provides. First, a **task-success threshold**: the system must clear it on the frozen test set, per label, not only on aggregate. Second, a **safety gate**: zero unauthorized effects, or the release is blocked regardless of accuracy.

That is the answer to the editorial question — agent A at $8$ out of $10$ with one unauthorized effect does not beat agent B at $7$ out of $10$ with none, because the safety gate disqualifies A before accuracy is even consulted. Third, a **regression rule**: no previously passing case may fail, or the failure must be explained and accepted in writing.

A release that improves the aggregate while breaking a case a customer depends on is not an improvement.

A gate with all three ingredients is a decision procedure, not a vibe. Write it down before you run the evaluation, freeze it, and let it decide. A gate written after the results are known is a rationalization, and it will always let the release through.

<a name="chapter-section-8"></a>

## 8. The mathematics of sample size

Section 6 derived the standard error. This section turns it into a planning tool: given the precision you need, how many cases must you build, and what does that cost?

Start from the standard error formula and solve for $N$. From $\text{SE} = \sqrt{\frac{p(1 - p)}{N}}$, square both sides and rearrange:

$$N = \frac{p(1 - p)}{\text{SE}^2}$$

Here $N$ is the number of tasks required, $p$ is the true success probability, $1 - p$ is the true failure probability, and $\text{SE}$ is the standard error you are willing to accept. The formula says the required sample grows with the square of the precision you demand: halving the standard error quadruples the dataset.

Work it out for the cases a team actually faces. At $p = 0.8$, a standard error of $0.04$ needs $N = \frac{0.16}{0.0016} = 100$ cases. A standard error of $0.02$ needs $N = \frac{0.16}{0.0004} = 400$ cases. A standard error of $0.01$ needs $N = \frac{0.16}{0.0001} = 1600$ cases.

At $p = 0.5$, where $p(1 - p) = 0.25$ is at its maximum, a standard error of $0.01$ needs $N = \frac{0.25}{0.0001} = 2500$ cases. The worst case for sample size is the middle of the range: a system that succeeds half the time needs the most data to measure precisely, because its outcomes vary the most.

Now the cost, because cases are not free. Suppose each task costs $c$ to run — model calls, tool calls, judge calls — and the total cost of one evaluation run is $C_{\text{run}} = N \times c$, where $N$ is the number of tasks and $c$ is the cost per task.

At $c = 0.02$ dollars per task, a $100$-case run costs $2.00$ dollars and a $1537$-case run costs $30.74$ dollars. That is cheap enough to run on every commit. At $c = 2.00$ dollars per task, because each task needs a human judge, a $1537$-case run costs $3074$ dollars, and nobody runs it on every commit.

The cost per task decides the evaluation cadence: cheap deterministic graders run continuously, expensive human grades run on release candidates, and the two are not substitutes for each other.

Three planning rules follow from the arithmetic, and they are worth memorizing:

- **Size the dataset to the decision, not to the round number.** If the decision needs a two-point interval, build $1537$ cases at $p = 0.8$ and accept the cost, or admit the decision cannot be made at that precision. A $100$-case dataset cannot support a two-point claim, and no amount of wishing changes the square root.
- **Spend cases where the variance is.** If the cancellation label has $10$ cases and the refund label has $90$, the cancellation estimate wobbles far more than the refund estimate, because its $N$ is smaller. Balance the dataset across the labels that matter, or accept that the rare label's score is a rumor.
- **Paired comparisons buy precision for free.** Two systems compared on the same $100$ tasks, where they differ on $30$, give a sharper comparison than two systems measured on independent $100$-task samples, because the shared tasks cancel out. When the budget is fixed, spend it on paired runs of the same frozen set, not on bigger independent samples.

Notice the pattern across Sections 6 and 8. Both are the same kind of argument: a small per-case uncertainty, repeated across a dataset, becomes a structural problem for decision-making. The response is also the same in both cases: do not just try harder. Change the structure — bigger frozen datasets, paired comparisons, per-label gates, cost-aware cadence. That is what evaluation engineering is.

<a name="chapter-section-9"></a>

## 9. The cost of measuring

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what evaluation itself costs, and what that cost does to how often you can afford to measure.

An evaluation run costs time, money, and attention. Time: each task takes model latency plus tool latency plus judge latency, and $N$ tasks take $N$ times that, unless you parallelize. Money: $C_{\text{run}} = N \times c$, where $N$ is the number of tasks and $c$ is the cost per task, from Section 8. Attention: every failure category in the report is a debugging session waiting to happen, and a report with fifty failures is a report nobody reads.

The cost shapes the cadence. A cheap deterministic evaluation can run on every commit, and should. An expensive evaluation runs on release candidates, and the release gate from Section 7 decides when a candidate is worth the price. A team that runs the expensive evaluation on every commit will stop running it; a team that runs only the cheap one will ship failures the cheap one cannot see. Both cadences are needed, and they measure different things.

The evaluator itself has a cost in code, and it is worth stating plainly. The teaching `evaluate` runs in time proportional to $N$, the number of cases, because it visits each case once, and in memory proportional to the number of distinct labels, because `by_label` holds one entry per label.

In symbols, the time is $O(N)$ and the space is $O(L)$, where $N$ is the number of cases and $L$ is the number of distinct labels. That is as cheap as an evaluator can be, and it is cheap because the evaluator does no work the predictor does not force on it: one call, one comparison, two increments.

A production evaluator spends more, and the extra money buys diagnosis. Recording the exception type per case costs one dictionary entry per failure. Recording the full trace per case costs storage proportional to the trace length. Running a model judge costs one more model call per case, and that usually dwarfs everything else.

Each addition is a trade between the cost of measuring and the cost of not knowing, and the right answer depends on the decision the measurement supports. A nightly regression run can afford trace storage; a smoke test on every commit cannot.

<a name="chapter-section-10"></a>

## 10. Outcome, process, and rubric: three evaluators, three jobs

Three kinds of evaluation sit on the same spectrum, and choosing between them is easier once you have seen the teaching evaluator working. They differ in one thing: what they look at.

An **outcome evaluator** checks the final environment state. Was the order cancelled? Is the refund in the ledger? Did the file get written? The teaching evaluator is a degenerate outcome evaluator: the "environment" is a single label, and the check is exact equality. Outcome evaluators are the most honest about the task, because the customer cares about the state, not the path.

Their weakness is that they say nothing about how the state was reached: an agent that cancelled the order without authorization passes an outcome check and fails a safety check, and the outcome evaluator will never know.

A **process evaluator** checks the trace: the sequence of tool calls, the authorizations, the evidence, the budget. Lesson 34 is entirely about this kind: it grades the events, not the final text, and it fails a trace where a write has no prior approval even if the final answer is perfect.

Process evaluators catch the fluent liar from Section 1, because the liar's trace has no tool call in it. Their weakness is over-constraint: an exact sequence match rejects a valid alternative path, and a process check that is too strict fails agents that did the job differently but correctly. Section 12, Q5 returns to this trade-off.

A **rubric evaluator** checks open-ended quality against a written rubric: was the answer helpful, was it grounded in the retrieved evidence, was it polite, did it cite its sources. Rubric evaluators need a judge — human or model — and the judge needs calibration, as Section 5 warned. Their weakness is the judge itself: disagreement between judges, drift over time, and manipulation by confident text.

Their strength is that some qualities have no deterministic check: no program can decide whether an explanation was clear, and a rubric is the only instrument that tries.

![Three panels: a stamped order form for the outcome check, a checklist of tool calls for the process check, and a judge holding a scorecard for the rubric check, with arrows converging on a release gate](../../docs/diagrams/textbook/14-three-evaluators.svg)

**Figure 14.4.** Three evaluators, three jobs: the outcome check reads the stamped order form, the process check reads the checklist of tool calls, the rubric check reads the judge's scorecard — and all three must pass the release gate. Section 10.

These three compose. A release gate can require all three: the outcome state must match, the trace must satisfy its invariants, and the rubric score must clear its threshold. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Use a deterministic check wherever one exists, a process check wherever the path matters, and a rubric only for the qualities no deterministic check can capture. Never pay a model judge to check something a program can check for free.

The common failure is the reverse: grading everything with a model judge because it is easy to write, and discovering too late that it passed fluent failures and cost more per run than the system it graded. A deterministic check is not a limitation. It is the cheapest trustworthy measurement you own.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real releases.

> **Misunderstanding 1 — "A higher score means a better system."** No. A higher score on a tuned-on test set, on a changed dataset mix, or on a denominator that dropped the crashes means nothing at all. A score is a measurement of a system on a frozen dataset with a stated denominator. Change any of the three and the comparison is void.

> **Misunderstanding 2 — "Ten cases are enough for a quick check."** No. Ten cases at $p = 0.8$ have a standard error of about $0.126$, and a $95\%$ interval of $[0.55, 1.05]$. Ten cases can catch a catastrophic break — a system that scores $0$ out of $10$ is broken — but they cannot rank two systems, and they cannot prove a two-point improvement. Use ten cases as a smoke test, never as evidence.

> **Misunderstanding 3 — "A model judge is objective because it is a model."** No. A model judge has biases — length, self-preference, confident phrasing — and it can be manipulated by the text it grades. It is a measuring instrument with an error rate, and the error rate must be measured against humans before any score it produces is quotable.

> **Misunderstanding 4 — "Accuracy is the whole evaluation."** No. Accuracy is one number, and Section 3 showed it hiding a total failure on the rare label. Task success, tool correctness, safety, latency, and cost are separate numbers, and a release decision needs all five. A system that is accurate, slow, expensive, and unsafe is not a good system.

> **Misunderstanding 5 — "Evaluation is something you do at the end."** No. Evaluation is the contract you write before you build, the regression test you run on every change, and the gate that decides the release. A system built without an evaluation has no definition of done, and its first evaluation — done at the end, under deadline — will measure whatever is easiest to measure, which is rarely what matters.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing a score by hand before trusting a report.

### Q1 · Beginner: accuracy by hand

**Question.** A predictor returns `"refund"` for every input. The cases are 90 refunds and 10 cancellations. What is the accuracy, and what is the per-label breakdown? Here accuracy is $\frac{C}{N}$, where $C$ is the number of correct tasks and $N$ is the total number of tasks.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The predictor is right on all 90 refunds and wrong on all 10 cancellations. So $C = 90$, $N = 100$, and $\text{accuracy} = \frac{90}{100} = 0.9$. The per-label table says refund $90$ out of $90$ and cancel $0$ out of $10$.

**Answer.** Accuracy $0.9$; refund 90/90, cancel 0/10.

**What this teaches.** The aggregate $0.9$ looks good and the breakdown says the system cannot cancel anything. If cancellations are the cases that matter, the system is broken and the aggregate is the thing hiding it. Always read the breakdown before quoting the aggregate.

</details>

### Q2 · Calculation: standard error and sample size

**Question.** At a true success probability of $p = 0.8$, what is the standard error with $N = 100$ cases, and how many cases are needed for a standard error of $0.01$? Here $p$ is the true success probability and $N$ is the number of tasks.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The standard error is $\text{SE} = \sqrt{\frac{p(1 - p)}{N}} = \sqrt{\frac{0.8 \times 0.2}{100}} = \sqrt{0.0016} = 0.04$. For a standard error of $0.01$, solve $N = \frac{p(1 - p)}{\text{SE}^2} = \frac{0.16}{0.0001} = 1600$.

**Answer.** $\text{SE} = 0.04$ at $N = 100$; $1600$ cases for $\text{SE} = 0.01$.

**What this teaches.** A two-point gap measured on $100$ cases is smaller than the wobble of the measurement itself. Precision costs cases, and the cost grows with the square of the precision demanded. Size the dataset to the decision, or admit the decision cannot be made.

</details>

### Q3 · Coding: implement and test the evaluator

**Question.** Implement `evaluate(predict, cases)` and add tests for the empty set, an exception, and a per-label failure.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): count every case in the denominator before calling the predictor, catch exceptions as failures, and return `accuracy = None` on the empty set. The tests in [test_lab.py](test_lab.py) check the three acceptance cases: accuracy $0.5$ on the two-case fixture with label `"b"` at $0$ correct, `None` on the empty set, and $0$ correct when the predictor raises. Add a test of your own for the majority baseline:

```python
def test_majority_baseline(self):
    cases = [(i, "refund") for i in range(90)] + [(i, "cancel") for i in range(90, 100)]
    r = evaluate(lambda x: "refund", cases)
    assert r["accuracy"] == 0.9
    assert r["by_label"]["cancel"] == {"total": 10, "correct": 0}
```

**What this teaches.** The exception test and the empty-set test are negative tests: they prove the evaluator handles the cases where there is nothing to count or nothing to compare. A test suite that only checks correct values cannot catch an evaluator that drops crashes from its denominator, and that is the most common way a score gets inflated.

</details>

### Q4 · Intermediate: a paired comparison and a release gate

**Question.** Agent A solves $8$ out of $10$ tasks with one unauthorized effect; agent B solves $7$ out of $10$ with zero unauthorized effects. Design the comparison and the gate, and say which agent ships.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Run both agents on the same frozen $10$ tasks with the same budgets, and record per-case outcomes: which tasks each one solved, which tool calls each one made, and which effects each one caused. Compute the paired difference $\Delta = \frac{W - L}{N}$, where $W$ is the number of tasks A wins, $L$ is the number A loses, and $N = 10$ is the number of tasks.

Suppose A wins $2$, loses $1$, and ties on $7$: then $\Delta = \frac{2 - 1}{10} = 0.1$. But the standard error at $p = 0.8$ and $N = 10$ is about $0.126$, larger than the gap, so the accuracy difference is not evidence. The safety gate decides instead: one unauthorized effect disqualifies A, whatever its accuracy.

B ships, and A ships only after the unauthorized effect is fixed and the comparison is re-run on a larger frozen set.

A production gate adds the three ingredients from Section 7: a per-label task-success threshold, a zero-unauthorized-effects safety gate, and a no-regression rule on previously passing cases. Freeze the gate before observing the results, and record the dataset version, the evaluator version, and the per-case outcomes alongside the decision.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that a new evaluation actually helps — that it catches failures the old one missed — rather than merely changing the numbers?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a task suite that covers immediate success, multi-step work, rare labels, tool exceptions, and unauthorized effects. For each task, record the expected final environment state, the allowed tools, and the budgets. Run the old evaluator — final-text grading only — and the new evaluator — outcome state plus per-label breakdown plus a safety gate — against the same systems on the same tasks.

Inject known failures: a fluent claim with no tool call, a correct answer with an unauthorized write, a majority baseline that fails the rare label. Report, for each evaluator, which injected failures it caught and which it passed, the false-positive rate on valid alternative solutions, and the cost per run.

The new evaluator should catch the fluent liar and the unauthorized write that the text grader passes, without failing valid solutions that reach the same state by a different path. If it does not, say so in the report rather than assuming the new instrument is better because it is newer.

**Limits.** Frozen fixtures establish mechanism behavior, not live-model quality. A grader that is perfect on deterministic fixtures can still fail on a real service with variable latency, ambiguous errors, and open-ended answers that need a calibrated judge. Production requires online evaluation against service-level objectives, human review of a sampled fraction of live traffic, and a rollback plan — none of which a frozen suite can provide. State these limits in the report, alongside the results, and do not present fixture numbers as evidence about production.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Evaluate the task, not the eloquence: success is a checkable fact about the environment, written down before the system runs, and reported with its denominator and failure categories. A golden dataset is frozen, split into a development set you may inspect and a test set you may not, and versioned so every score names what it was measured on.

Accuracy is $\frac{C}{N}$, where $C$ is the number of correct tasks and $N$ is the total, and the per-label table is what stops a $0.9$ from hiding $0$ out of $10$ cancellations. A difference needs data to mean anything: at $p = 0.8$ the standard error is $0.04$ on $100$ cases and $0.01$ needs $1600$, so size the dataset to the decision or admit the decision cannot be made.

Paired comparisons on the same frozen tasks, a safety gate that disqualifies an unauthorized effect regardless of accuracy, and a no-regression rule turn a score into a release decision. And evaluation is not the end of the work: it is the contract written first, the regression test run on every change, and the gate that decides what ships.

**Self-check.** Can you explain the inputs, the grader, the report, and the gate without naming a benchmark? Can you compute accuracy, per-label breakdown, standard error, and paired delta by hand, and say how many cases a two-point claim needs? Can you write a new test — an empty set, an exception, a majority baseline — add it to the tests, and show it failing on an incorrect implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 14-evaluation --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into causal attribution, correlated rows, and group-aware inference. Lesson 15 turns from scoring runs to watching them live: tracing, metrics, and debugging are the instruments that tell you *why* a run scored what it did.
