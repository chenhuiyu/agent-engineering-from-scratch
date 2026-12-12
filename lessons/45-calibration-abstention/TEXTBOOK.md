# Calibrated confidence and selective prediction

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 36, model routing, especially the idea that a confidence number can steer a decision

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have scored a set of confidences by hand and in code, and you will know exactly what a threshold accepts and what it refuses. Second pass: Sections 5–9, then re-run the worked example with your own numbers and change one variable at a time.

The mathematics in Section 8 is the reason the engineering in Sections 6 and 7 exists. Read them in that order and the formulas will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a number, not a feeling](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the measurement](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why does a higher threshold not always help?](#chapter-section-6)
- [7. From numbers to a decision rule](#chapter-section-7)
- [8. The mathematics of honest scoring](#chapter-section-8)
- [9. The cost of refusing](#chapter-section-9)
- [10. Calibration, discrimination, abstention](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a number, not a feeling

The highest confidence among three predictions is .9. At a threshold of .95, should the accepted-case error rate be zero or undefined?

![Three-panel example: Raw scores — .9, .7, .4 — No score reaches .95 / Coverage — 0/3 = 0 — Nothing is answered automatically / Error on accepted cases — Undefined, not 0% — There are no accepted cases to divide by](../../docs/diagrams/textbook/45-mobile-example.svg)
**Figure 45.1.** There are no accepted cases to divide by.

Imagine you run a support agent that answers customer questions. It drafts an answer, and before sending it, it reports a number: "I am 90% confident this answer is correct." Your routing rule is simple: if the confidence is high, send the answer; if it is low, escalate to a human.

One morning you audit a week of traffic and find something unsettling. Of the answers the agent marked 90% confident, only 60% were actually correct. The number was not a measurement. It was a feeling dressed up as a measurement — and your routing rule trusted it.

This is the exact point where a confidence score stops being a decoration and becomes a contract. A confidence of 0.9 is a claim about the world: "out of a hundred cases like this one, about ninety are correct." If that claim is false, every downstream decision built on it is mispriced. The escalation threshold is wrong, the staffing plan is wrong, and the answers that reach customers are worse than the ones a human would have written.

The fix is not to stop using confidence. The fix is to measure it the way you would measure anything else: with a scoring rule that rewards honesty, a threshold that is fitted on data you did not test on, and an explicit decision about what happens to the cases you refuse. That is what this chapter builds, in fourteen lines of code and four worked numbers you can check by hand.

> **Key idea.** A confidence number is a claim about frequency. "90% confident" means "right about nine times out of ten in cases like this." If the frequency does not match, the number is wrong, no matter how it was produced.

That is the whole idea. The rest of this chapter is the measurement that makes it checkable: how to score a set of confidences, how to draw the line between answering and abstaining, and how to tell a genuinely well-calibrated model from one that is merely loud.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, any code, or any threshold, there are five words. Learn them properly and the rest of the chapter is variations on a theme. Rush past them and every later section will feel mysterious.

### confidence

A confidence is a predicted probability $p$ that a particular answer is correct, where $p$ is a number between 0 and 1. Here $p = 0.9$ means the model claims a 90% chance of being right on this case.

### Brier score

The Brier score is the mean squared error between predicted probabilities and actual outcomes: the average of $(p - y)^2$ over all cases, where $p$ is the predicted probability and $y$ is the outcome, 1 for correct and 0 for incorrect. Lower is better; 0 is perfect and 1 is as bad as it gets.

### calibration

Calibration asks whether the claimed frequencies come true: among the cases given confidence $p$, about a fraction $p$ of them are actually correct. A model that says 0.9 and is right 90% of the time is calibrated at 0.9. A model that says 0.9 and is right 60% of the time is overconfident at 0.9.

### coverage

Coverage is the fraction of cases the system answers rather than abstains on: accepted divided by total, or $\text{accepted} / N$, where $N$ is the number of cases. A threshold $\tau$ accepts every case with $p \geq \tau$, so raising the threshold lowers coverage.

### selective risk

Selective risk is the error rate among the cases the system chose to answer: errors divided by accepted, or $\text{errors} / \text{accepted}$. It is a conditional rate — it says nothing about the cases that were refused, and it is undefined when nothing is accepted.

Notice what is missing from these definitions. There is no mention of a particular model, a particular prompting trick, or a particular way of producing the number $p$. That is deliberate. Calibration is a property of a set of (probability, outcome) pairs, not of a model architecture. You can measure all of it with four rows of numbers and a pocket calculator. That is exactly what this chapter does.

Two distinctions prevent the most common confusions later. First, **calibration is not discrimination**. Calibration asks whether the numbers mean what they say. Discrimination asks whether correct answers get higher numbers than incorrect ones. A model that always says 0.5 on balanced data can be perfectly calibrated and completely unable to tell right from wrong.

Second, **selective risk is not overall accuracy**. It is the error rate on the accepted subset only. A system can have a selective risk of zero by answering a single easy case and refusing everything else — and that tells you nothing about its usefulness until you also look at coverage.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a single tiny dataset go through the whole measurement. Four predictions, four outcomes:

| Case | Confidence $p$ | Outcome $y$ | Squared error $(p - y)^2$ |
|---|---|---:|---:|
| 1 | 0.9 | 1 (correct) | $(0.9 - 1)^2 = 0.01$ |
| 2 | 0.8 | 0 (incorrect) | $(0.8 - 0)^2 = 0.64$ |
| 3 | 0.6 | 1 (correct) | $(0.6 - 1)^2 = 0.16$ |
| 4 | 0.2 | 0 (incorrect) | $(0.2 - 0)^2 = 0.04$ |

Add the squared errors: $0.01 + 0.64 + 0.16 + 0.04 = 0.85$. Divide by the number of cases, $N = 4$: the Brier score is $0.85 / 4 = 0.2125$. That number is the whole-dataset verdict on these four confidences, and you can verify it with the code in Section 4: `metrics(rows, 0.8)` returns `0.2125` as its first value, exactly.

Now add a threshold $\tau$ and watch coverage and selective risk move. The rule is: accept a case when $p \geq \tau$, refuse it otherwise.

| Threshold $\tau$ | Accepted | Coverage | Errors among accepted | Selective risk |
|---:|---|---:|---:|---:|
| 0.0 | all 4 | $4/4 = 1.0$ | 2 | $2/4 = 0.5$ |
| 0.5 | 0.9, 0.8, 0.6 | $3/4 = 0.75$ | 1 | $1/3 \approx 0.333$ |
| 0.8 | 0.9, 0.8 | $2/4 = 0.5$ | 1 | $1/2 = 0.5$ |
| 0.9 | 0.9 | $1/4 = 0.25$ | 0 | $0/1 = 0.0$ |
| 0.95 | none | $0/4 = 0.0$ | 0 | undefined (`None`) |

Every cell in this table is a real run of the code, not a prediction. Run `metrics(rows, 0.5)` yourself and you will get `(0.2125, 0.75, 0.3333333333333333)`; run `metrics(rows, 0.95)` and you will get `(0.2125, 0.0, None)`.

Three things in this table deserve attention.

First, **the Brier score does not move**. It is 0.2125 at every threshold, because the threshold changes which cases are answered, not how good the probabilities were. Scoring the probabilities and choosing the threshold are two different jobs, and this chapter keeps them separate.

Second, **raising the threshold does not always lower the risk**. From $\tau = 0.5$ to $\tau = 0.8$, coverage falls from 0.75 to 0.5 — but the selective risk rises from about 0.333 to 0.5. The case that was dropped, $p = 0.6$, was correct; the case that stayed, $p = 0.8$, was wrong.

A threshold can only remove the cases below it. If the ranking is wrong — if a wrong answer carries higher confidence than a right one — then raising the line removes good cases and keeps bad ones. Section 6 is entirely about this trap.

Third, **at $\tau = 0.95$ the risk is undefined, not zero**. Nothing was accepted, so there is no error rate to report. The code returns `None`, and that `None` is a deliberate design decision, not a missing value. A system that reports "zero risk" because it answered nothing has confused refusing to play with playing well. Section 5 returns to why that distinction matters in production.

![Threshold gate sliding along the confidence line from 0 to 1](../../docs/diagrams/textbook/45-threshold-gate.svg)

**Figure 45.2.** The threshold gate slides along the confidence line: at τ ≈ 0.7 the cases at 0.2 and 0.6 are refused, while 0.8 (wrong) and 0.9 are answered. Sliding the gate right shrinks the answered bucket without removing the mistake.

<a name="chapter-section-4"></a>

## 4. Building the measurement

Here is the complete measurement. It is fourteen lines long, and you should read every one of them, because there is nothing else hiding behind it — no framework, no hidden state, no magic.

```python
def metrics(rows, threshold):
    import math
    rows=list(rows)
    if not rows or not math.isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError("invalid data or threshold")
    squared, accepted, errors = 0.0,0,0
    for p,y in rows:
        if type(y) is not bool or not math.isfinite(p) or not 0 <= p <= 1:
            raise ValueError("invalid observation")
        squared += (p-int(y))**2
        if p >= threshold:
            accepted += 1
            errors += int(not y)
    return squared/len(rows), accepted/len(rows), errors/accepted if accepted else None
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`rows=list(rows)` copies the input into a list. The copy matters for a small reason: the function needs `len(rows)` twice, and an iterator or generator would be exhausted after the first pass. Materializing the list once makes the length available and the loop safe.

The guard clause, `if not rows or not math.isfinite(threshold) or not 0 <= threshold <= 1`, rejects three things at once: an empty dataset, a non-finite threshold such as infinity or NaN, and a threshold outside $[0, 1]$. All three raise `ValueError` before any arithmetic. The test in [test_lab.py](test_lab.py) checks each of these: `metrics([], 0)` raises, `metrics([(.5, True)], 2)` raises, and so does a probability of 1.2. A measurement that silently accepts nonsense inputs produces nonsense scores, and nonsense scores are worse than no scores, because they look like evidence.

`squared, accepted, errors = 0.0,0,0` initializes three accumulators in one line. Here `squared` is the running sum of squared errors, `accepted` counts the cases at or above the threshold, and `errors` counts the incorrect ones among those accepted. Three numbers, three jobs, and the rest of the function is just updating them.

Inside the loop, each row is validated before it is used: `if type(y) is not bool or not math.isfinite(p) or not 0 <= p <= 1`. Note the strictness of `type(y) is not bool`. In Python, `1 == True`, so a plain truthiness check would accept the integer 1 as a label. This check does not. The test verifies it: `metrics([(.5, 1)], .5)` must raise `ValueError`, because the label 1 is an integer, not a boolean. Labels are booleans in this chapter, and the type check is the enforcement.

`squared += (p-int(y))**2` is the Brier accumulation. Here `int(y)` converts the boolean outcome to 0 or 1, so $(p - y)^2$ is exactly the squared error from the definition in Section 2. Case 2 contributes $(0.8 - 0)^2 = 0.64$, the largest single term in the worked example, because an 0.8 confidence on a wrong answer is the most expensive kind of mistake this score knows how to price.

`if p >= threshold` is the acceptance rule, and it is inclusive: a case exactly at the threshold is accepted. That boundary matters for reproducibility — two implementations that disagree about `>=` versus `>` will report different coverage on any dataset with a case sitting exactly on the line. When the case is accepted, `accepted` grows by one, and `errors += int(not y)` adds one exactly when the answer was wrong. `not y` is `True` for an incorrect answer, and `int(True)` is 1.

The return line, `return squared/len(rows), accepted/len(rows), errors/accepted if accepted else None`, produces the three numbers in one tuple: the Brier score, the coverage, and the selective risk. The conditional at the end is the whole story of the $\tau = 0.95$ row in Section 3: when `accepted` is 0, the division would be a `ZeroDivisionError`, so the function returns `None` instead.

Undefined is a value with a meaning. It says "there is no error rate here," which is the truth. Returning 0.0 would say "we answered perfectly," which is a lie.

### Trying it with the worked example

Run the function on the four rows from Section 3 and check every number against the hand computation:

```python
from solution import metrics
rows = [(.9, True), (.8, False), (.6, True), (.2, False)]
assert metrics(rows, .8) == (0.2125, 0.5, 0.5)
assert metrics(rows, .95)[1:] == (0, None)
assert metrics([(1., True), (0., False)], 0) == (0, 1, .5)
```

Trace the first assertion by hand before you run it. The squared errors sum to 0.85, so the Brier score is $0.85 / 4 = 0.2125$. At $\tau = 0.8$, the accepted cases are 0.9 and 0.8, so coverage is $2/4 = 0.5$. One of those two is wrong, so the risk is $1/2 = 0.5$.

The third assertion is the perfect-probability case: confidences 1.0 and 0.0, both exactly right about their own outcomes, so the Brier score is 0.0. But at threshold 0 everything is accepted, including the 0.0 case — and that case's answer is incorrect ($y$ is `False`), so it counts as an error: coverage is 1.0 and risk is $1/2 = 0.5$.

A Brier score of zero does not mean every answer was correct. It means every probability was correct, including the 0.0 that correctly claimed "this answer is certainly wrong." That distinction is the point of the example, and it is worth pausing on.

The assertions are not decoration. They are the contract, written as checks. Run them with `python scripts/check.py 45-calibration-abstention --exercise` after implementing [exercise.py](exercise.py).

### What this code is not

This is not a calibration method. Nothing here fixes a miscalibrated model; the function only measures one. This is not a threshold optimizer either; it evaluates one threshold at a time, and choosing between them is your job, covered in Section 7. And this is not a production evaluation harness — it has no confidence intervals, no subgroup breakdowns, and no protection against fitting the threshold on the same data you report on. That protection is a procedure, not a function, and Section 7 states it as a rule.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A measurement that only works when everything goes right is a demo. The interesting part of the design is the failure exits, because an evaluation meets far more confusing inputs in production than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**Invalid inputs.** An empty dataset, a threshold outside $[0, 1]$, a probability of 1.2, a label that is the integer 1 instead of the boolean `True` — all raise `ValueError` before any arithmetic. The test in [test_lab.py](test_lab.py) checks all four. The guard clause exists so that a broken caller fails loudly at the measurement, instead of quietly reporting a score computed from garbage.

**An empty accepted set.** At $\tau = 0.95$ on the worked example, nothing is accepted and the risk is `None`. The silent danger is what a caller does with that `None`. If downstream code treats it as 0.0 — "no errors, ship it" — then the strictest threshold looks like the best one, and the system learns to refuse everything and call it quality.

Any code that consumes this function must handle `None` explicitly: report "no answers," not "zero risk." If your dashboard cannot display `None`, that is a dashboard bug, not a reason to substitute a number.

**A threshold fitted on the test set.** The function will happily evaluate any threshold on any data, including the data you used to choose the threshold. Nothing in the code stops you from sweeping $\tau$ over the test set, picking the value with the lowest risk, and reporting it as the system's performance.

That number is optimistic by construction: the threshold was chosen to look good on exactly the cases it is judged on. The rule is procedural — fit on validation, freeze, evaluate once on held-out data — and no function can enforce it for you. Section 7 makes it a checklist item.

**A confidence that is not a probability.** The function accepts any number in $[0, 1]$, including a raw model logit squashed through the wrong transform, a ranking score rescaled to fit, or a "confidence" that was never trained to mean anything about correctness. The Brier score will still compute. It will measure how well those numbers behave as probabilities, and if they were never probabilities, the answer will be bad — correctly so.

Garbage in, honest score out. The measurement cannot tell you that the input was never a probability in the first place; only the provenance of the number can.

> **Common mistake.** Reading the Brier score as accuracy. A Brier score of 0.2125 does not mean the system is "78.75% accurate." It is a mean squared error on probabilities, and it mixes calibration and discrimination together. The accuracy of the worked example is $2/4 = 0.5$; the Brier score is 0.2125. They are different quantities with different units of meaning, and converting one into the other is an arithmetic error disguised as an interpretation.

**The silent danger: the confidence is about the wrong event.** Nothing in this chapter's code checks what the probability is a probability *of*. A model can be perfectly calibrated about "this answer is fluent" while being wildly wrong about "this answer is correct." If you score fluency-confidence against correctness labels, the Brier score will be bad, and the correct response is not to recalibrate — it is to ask what event the number was ever supposed to describe. Calibrate the specific correctness event you route on, not generic model confidence.

<a name="chapter-section-6"></a>

## 6. The hard question: why does a higher threshold not always help?

So far the threshold has looked like a simple dial: turn it up, answer fewer cases, make fewer mistakes. Section 3 already showed that story breaking — risk rose from about 0.333 to 0.5 when the threshold moved from 0.5 to 0.8. Now let us understand why, because the reason decides whether your threshold is doing any work at all.

A threshold can only remove cases below it. It cannot fix the order of the cases above it. If the confidence ranking is good — correct answers above, incorrect answers below — then raising the threshold peels off the worst cases first and the risk falls. If the ranking is bad, raising the threshold peels off correct cases and keeps incorrect ones, and the risk rises. The threshold is a filter, not a repair. It inherits whatever ranking quality the confidences already have.

Here is a second dataset that makes the point sharper. Take a constant predictor that says 0.5 for every case, on two correct and two incorrect answers:

```python
metrics([(.5, True), (.5, False), (.5, True), (.5, False)], .5)
# (0.25, 1.0, 0.5)
```

The Brier score is 0.25: each case contributes $(0.5 - y)^2 = 0.25$, and the mean of four 0.25s is 0.25. At $\tau = 0.5$ everything is accepted, coverage 1.0, risk 0.5. Now raise the threshold to 0.6:

```python
metrics([(.5, True), (.5, False), (.5, True), (.5, False)], .6)
# (0.25, 0.0, None)
```

Coverage collapses to zero and the risk becomes undefined — not because the system got better, but because the dial has only two positions when every confidence is identical: answer everything or answer nothing. A constant confidence carries no ranking information at all, so no threshold can separate right from wrong. The threshold is only as useful as the ordering underneath it.

And here is the contrast case, a predictor whose ranking is perfect:

```python
metrics([(.9, True), (.1, False), (.8, True), (.3, False)], .5)
# (0.0375, 0.5, 0.0)
```

The Brier score is 0.0375 — check it by hand: $0.01 + 0.01 + 0.04 + 0.09 = 0.15$, divided by 4 is 0.0375. At $\tau = 0.5$ the accepted cases are exactly the two correct ones, coverage 0.5, risk 0.0. Here the threshold works beautifully, because the ranking does the work and the threshold only harvests it. Same mechanism, same code, opposite result. The difference is entirely in the confidences.

> **Key idea.** A threshold harvests ranking; it does not create it. If raising the threshold does not lower selective risk, the problem is the confidence ordering, not the threshold value. Fix the scorer before you tune the dial.

This is why the risk–coverage curve is the right picture to draw, and why Section 7 insists on plotting it. A curve that falls steeply means the ranking is informative. A curve that is flat — or rises — means the confidences are not separating right from wrong, and no threshold will save the system. The curve is the diagnosis; the threshold is only the treatment for a system that is already diagnosably healthy.

![Two staircases: good ranking falls steeply, bad ranking stays flat then jumps](../../docs/diagrams/textbook/45-risk-staircase.svg)

**Figure 45.3.** With good ranking, risk falls steeply as coverage falls; with bad ranking, risk stays flat and then jumps, because the threshold drops right answers and keeps the wrong one.

<a name="chapter-section-7"></a>

## 7. From numbers to a decision rule

You have a score and a threshold dial. How do you actually choose the threshold — and how do you report the result honestly? There are four steps, and the order matters.

**Step 1: pick the metric you actually care about.** Selective risk alone is not a target, because it can be driven to zero by answering nothing. Coverage alone is not a target either, because it can be driven to one by answering everything. The honest target is a pair: a maximum acceptable risk and a minimum acceptable coverage, set from the cost of an error versus the cost of an escalation.

If a wrong answer costs ten times an escalation, you will accept low coverage. If escalation is expensive and errors are cheap, you will accept higher risk. Write the costs down before you look at any curve; otherwise the curve will choose them for you.

**Step 2: sweep the threshold on validation data.** Compute coverage and selective risk at every candidate threshold — 0.5, 0.6, 0.7, 0.8, 0.9 — on data that was not used to train the model or the confidence scorer. Plot the risk–coverage curve. Read it as a menu: each point is a (coverage, risk) pair you can buy, and the price of lower risk is lower coverage. Pick the threshold that meets your risk target with the highest coverage.

**Step 3: freeze the threshold, then evaluate once.** Once the threshold is chosen, it is fixed. Evaluate it a single time on held-out data you have not touched, and report the coverage and risk you actually observe there. If the held-out risk is worse than the validation risk, that gap is information: your threshold was fitted to validation noise, or the data drifted. Do not re-tune on the held-out set. Re-tuning turns it into a second validation set, and then you have no honest measurement left at all.

**Step 4: report the abstention policy, not just the numbers.** A selective risk of 0.05 at coverage 0.6 means "we answer six cases in ten, and one answer in twenty is wrong." It also means four cases in ten go somewhere else — a human queue, a refusal message, a fallback. Say where they go, and what that path costs. A system that abstains without a defined escalation path has not solved the error problem; it has moved it to a queue nobody staffed.

A worked illustration with round numbers — a teaching example, not a measured result — shows how Step 2 reads in practice. Suppose a validation set of 200 cases gives these (coverage, risk) pairs: at $\tau = 0.8$, coverage 0.60 and risk 0.08; at $\tau = 0.9$, coverage 0.40 and risk 0.05.

If your risk target is 0.10 with coverage at least 0.50, the 0.8 threshold is the choice: it meets the risk target while answering 60% of cases, and the stricter threshold buys a small risk reduction at the price of twenty points of coverage. If instead your risk target is 0.05, only the 0.9 threshold qualifies, and you pay for it in coverage.

The numbers are invented for illustration; the reasoning — a target first, then the cheapest threshold that meets it — is the part to keep.

One more discipline, because it is the easiest to skip: **report the Brier score alongside the threshold results, on the same data.** The Brier score is threshold-free, so it cannot be gamed by choosing a flattering threshold, and it is the number that tells you whether the confidences themselves are any good. If the Brier score is bad, a good risk–coverage point is luck, not engineering, and it will not survive the next data shift.

<a name="chapter-section-8"></a>

## 8. The mathematics of honest scoring

Everything so far has been measurement. Now the question underneath it: why does the Brier score reward honesty? Why should a model report what it actually believes, rather than exaggerating its confidence to look good?

Suppose the true probability that an answer is correct is $q$, so the outcome $Y$ is 1 with probability $q$ and 0 with probability $1 - q$. The model reports a probability $p$. The expected Brier score of that report is:

$$E[(p - Y)^2] = q(p - 1)^2 + (1 - q)p^2$$

Here $E$ is the expected value over the random outcome $Y$, $p$ is the reported probability, $q$ is the true probability, and $Y$ is 1 when the answer is correct and 0 otherwise. The first term covers the case $Y = 1$, which happens with probability $q$; the second covers $Y = 0$, with probability $1 - q$.

Expand it. The first term is $q(p^2 - 2p + 1) = qp^2 - 2qp + q$. The second is $p^2 - qp^2$. Add them: the $qp^2$ terms cancel, leaving:

$$E[(p - Y)^2] = p^2 - 2qp + q$$

Now ask which reported $p$ minimizes this. Take the derivative with respect to $p$ and set it to zero: $2p - 2q = 0$, so $p = q$. The second derivative is 2, which is positive, so this is a minimum, not a maximum. The expected score is smallest exactly when the reported probability equals the true probability. That is what makes the Brier score a **proper scoring rule**: honesty is the optimal strategy, and any exaggeration is penalized in expectation.

The minimum value itself is instructive. Substitute $p = q$ into the expanded form: $q^2 - 2q^2 + q = q(1 - q)$. That is the variance of the outcome — the irreducible uncertainty of a coin that lands correct with probability $q$. Even a perfectly honest model cannot score below $q(1 - q)$, because the world itself is uncertain.

At $q = 0.5$ the floor is 0.25, which is exactly the constant predictor's Brier score from Section 6: saying 0.5 when the truth is a coin flip is honest, and 0.25 is the best any report can do there.

Work a concrete comparison. Let the true probability be $q = 0.7$. An honest report of $p = 0.7$ scores, in expectation, $0.7(1 - 0.7) = 0.21$. An overconfident report of $p = 0.9$ scores $0.7(0.9 - 1)^2 + 0.3(0.9 - 0)^2 = 0.7 \times 0.01 + 0.3 \times 0.81 = 0.007 + 0.243 = 0.25$.

The exaggeration costs 0.04 in expectation — the price of claiming 0.9 when the truth is 0.7. Check both numbers against the expansion $p^2 - 2qp + q$: for $p = 0.9$, $0.81 - 1.26 + 0.7 = 0.25$; for $p = 0.7$, $0.49 - 0.98 + 0.7 = 0.21$. The two routes agree, as they must.

![U-shaped expected Brier score, lowest at honest p = q = 0.7](../../docs/diagrams/textbook/45-brier-u.svg)

**Figure 45.4.** The expected Brier score is a U in the reported probability p, lowest at honest p = q = 0.7 (score 0.21); exaggerating to p = 0.9 costs 0.25, a penalty of 0.04.

There is also a classical decomposition that separates the Brier score into three interpretable parts. Group the predictions into bins by their reported probability — all the cases reported at about 0.8 in one bin, all at about 0.6 in another — and let each bin $k$ hold $n_k$ cases with mean reported probability $\bar{p}_k$ and observed correct fraction $\bar{o}_k$. Then the Brier score decomposes, up to binning, into reliability minus resolution plus uncertainty:

$$\text{Brier} \approx \frac{1}{N}\sum_k n_k(\bar{p}_k - \bar{o}_k)^2 - \frac{1}{N}\sum_k n_k(\bar{o}_k - \bar{o})^2 + \bar{o}(1 - \bar{o})$$

Here $N$ is the total number of cases, $\bar{o}$ is the overall correct fraction, the first sum is **reliability** (how far each bin's claim sits from its observed frequency — lower is better), the second sum is **resolution** (how much the bins' observed frequencies spread apart — higher is better, hence the minus sign), and the last term is **uncertainty** (the base rate's own variance, which no prediction can remove).

A model can improve its Brier score two ways: by making its claims match reality bin by bin, or by separating the cases it gets right from the ones it gets wrong. The decomposition is the formal version of the Section 2 distinction between calibration and discrimination, and it is why a single Brier number can hide two different stories: a well-calibrated model with no discrimination, or a sharp discriminator whose numbers are miscalibrated.

Now the assumptions, because they matter as much as the derivation. The proof assumed the outcome is binary and the true probability $q$ is fixed for the case at hand. Real answers are not always binary — an answer can be half right, or right for the wrong reason — and the true probability drifts across cases, topics, and time.

The properness argument also assumes the model is scored on the same event it reports about, which is exactly the silent danger from Section 5. So the Brier score is not a verdict on a real system. Treat anyone who quotes it as one with suspicion. It is a teaching model, and its value is what it motivates: report what you believe, measure whether the frequencies match, and never let a threshold hide a ranking that does not work.

<a name="chapter-section-9"></a>

## 9. The cost of refusing

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what abstention costs — not in risk, but in everything else the system has to do with the refused cases.

Every refused case goes somewhere. In a support system it goes to a human queue. In a code assistant it becomes a "I cannot answer this" message. In a medical triage tool it becomes an urgent escalation. Each of those paths has a cost: human time, user frustration, latency, or a missed opportunity. Call the cost of an error $C_e$ and the cost of an escalation $C_a$. Then the expected cost per case at threshold $\tau$ is:

$$\text{Cost}(\tau) = \text{coverage}(\tau) \times \text{risk}(\tau) \times C_e + (1 - \text{coverage}(\tau)) \times C_a$$

Here $\text{coverage}(\tau)$ is the fraction answered, $\text{risk}(\tau)$ is the error rate among answered cases, $C_e$ is the cost of one wrong answer, and $C_a$ is the cost of one escalation. The first term is the errors you pay for; the second is the refusals you pay for. The threshold that minimizes this cost is the economically right threshold, and it is not necessarily the one with the lowest risk.

Run the worked example through it. At $\tau = 0.5$, coverage is 0.75 and risk is about 0.333, so the expected cost per case is $0.75 \times 0.333 \times C_e + 0.25 \times C_a = 0.25 C_e + 0.25 C_a$. At $\tau = 0.8$, coverage is 0.5 and risk is 0.5, so the cost is $0.5 \times 0.5 \times C_e + 0.5 \times C_a = 0.25 C_e + 0.5 C_a$.

The error term is identical — $0.25 C_e$ in both cases — because the threshold removed one correct case and kept the same single error. But the escalation term doubled, from $0.25 C_a$ to $0.5 C_a$. On these four cases, raising the threshold from 0.5 to 0.8 bought nothing and paid double the escalation cost. That is the Section 3 trap, now priced in dollars rather than percentages.

The same formula explains when abstention is genuinely worth it. If a wrong answer costs far more than an escalation — $C_e$ much larger than $C_a$ — then even a small risk reduction justifies a large coverage loss. If escalation is nearly as expensive as an error, the optimal threshold is low, and the system should answer almost everything.

The threshold is not a quality knob. It is a price, and the price depends on costs that live outside the model entirely: staffing, latency budgets, user tolerance, and the blast radius of a wrong answer in the specific product.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-case quantity, aggregated over a population, becomes a structural decision. The response is also the same in both cases: do not just try harder. Change the structure — report honest probabilities, measure the ranking, price the refusals, and staff the escalation path. That is what selective prediction engineering is.

![Balance scale weighing the cost of a wrong answer against the cost of an escalation](../../docs/diagrams/textbook/45-cost-scale.svg)

**Figure 45.5.** The threshold is a price: the cost of one wrong answer (Ce) on the left pan against the cost of one escalation (Ca) on the right, with the threshold gate at the pivot.

<a name="chapter-section-10"></a>

## 10. Calibration, discrimination, abstention

Three tools from this chapter deserve a fuller treatment now that you have seen them working, because choosing between them is the first design decision in any confidence-based system, and it is easy to get wrong.

**Calibration** fixes what the numbers mean. If the model says 0.9 and is right 60% of the time, calibration — recalibrating on held-out data, for example by binning past confidences against observed frequencies — moves the number toward 0.6. Calibration never changes the ordering of cases, so it never changes which cases a threshold accepts. It changes what the threshold means.

**Discrimination** fixes the ordering. If wrong answers carry higher confidence than right ones, no threshold and no recalibration will help: the ranking itself is broken, and the fix is a better scorer — a verifier model, a self-consistency check, a retrieval step that grounds the answer. Discrimination is the only one of the three that can lower selective risk at fixed coverage.

**Abstention** fixes what happens at the margin. Given a fixed ranking and fixed numbers, the threshold decides how much of the tail you are willing to answer. It trades coverage for risk at the exchange rate the ranking allows, and Section 9 prices that trade.

These three compose. A verifier can improve discrimination, recalibration can fix the numbers, and a threshold can set the operating point. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Diagnose before you treat. If the risk–coverage curve is flat, fix discrimination first. If the curve is steep but the numbers lie, fix calibration. Only when both are healthy does tuning the threshold buy anything.

The common failure is the reverse: tuning the threshold on a system whose ranking is broken, and concluding from the flat curve that "abstention does not work." Abstention works fine. It was given nothing to work with.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "High confidence means the answer is right."** No. High confidence means the model claims a high probability of being right. In the worked example, the 0.8-confidence answer was wrong. Confidence is a claim about frequency, and claims can be false. Check the calibration before you trust the number.

> **Misunderstanding 2 — "A higher threshold always means fewer errors."** No. A higher threshold means fewer answers, and the error rate among the remaining ones can rise, as Section 3 showed: risk went from about 0.333 at $\tau = 0.5$ to 0.5 at $\tau = 0.8$. The threshold removes cases below it; it cannot remove the wrong answers above it.

> **Misunderstanding 3 — "Answering nothing is zero risk."** No. Answering nothing is undefined risk, and the code says so by returning `None`. Zero risk means every answer given was correct. Refusing to answer is not the same as answering correctly, and any dashboard that reports it as zero is lying to its operators.

> **Misunderstanding 4 — "A low Brier score means the model is accurate."** No. A low Brier score means the probabilities are good, which mixes calibration and discrimination. The constant 0.5 predictor scores 0.25 — the best possible for a coin flip — while being right exactly half the time and unable to distinguish anything. Read the Brier score together with coverage, risk, and the calibration curve, never alone.

> **Misunderstanding 5 — "Tuning the threshold on the test set is fine if the score improves."** No. The improvement is fitted to the test cases, so it is not evidence about new cases. Fit on validation, freeze, evaluate once on held-out data. A threshold tuned on the test set is a memory of the test set, not a property of the system.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of scoring a set of confidences by hand before trusting a threshold.

### Q1 · Beginner: score four predictions

**Question.** Rows $[  (0.9, \text{True}), (0.8, \text{False}), (0.6, \text{True}), (0.2, \text{False}) ]$, threshold 0.8. What are the Brier score, the coverage, and the selective risk?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The squared errors are $(0.9-1)^2 = 0.01$, $(0.8-0)^2 = 0.64$, $(0.6-1)^2 = 0.16$, and $(0.2-0)^2 = 0.04$. Their sum is 0.85, and the mean over 4 cases is 0.2125. At threshold 0.8, the accepted cases are 0.9 and 0.8, so coverage is $2/4 = 0.5$. One of those two is wrong, so the selective risk is $1/2 = 0.5$.

**Answer.** Brier 0.2125, coverage 0.5, selective risk 0.5 — exactly what `metrics(rows, .8)` returns, and exactly what the test in [test_lab.py](test_lab.py) asserts.

**What this teaches.** The Brier score is a mean over all cases, while coverage and risk are about the accepted subset only. The same four rows give a Brier score that never moves with the threshold and a risk that does. Keep the two jobs separate in your head, and the table in Section 3 will always make sense.

</details>

### Q2 · Calculation: the price of exaggeration

**Question.** The true probability of correctness is $q = 0.7$. Compare the expected Brier score of an honest report $p = 0.7$ with an overconfident report $p = 0.9$. How much does the exaggeration cost?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The expected score is $E[(p - Y)^2] = q(p - 1)^2 + (1 - q)p^2$. For the honest report: $0.7(0.7 - 1)^2 + 0.3(0.7 - 0)^2 = 0.7 \times 0.09 + 0.3 \times 0.49 = 0.063 + 0.147 = 0.21$. For the overconfident report: $0.7(0.9 - 1)^2 + 0.3(0.9 - 0)^2 = 0.7 \times 0.01 + 0.3 \times 0.81 = 0.007 + 0.243 = 0.25$. The difference is $0.25 - 0.21 = 0.04$.

**Answer.** Honest 0.21, overconfident 0.25; the exaggeration costs 0.04 in expected Brier score.

**What this teaches.** The honest report scores $q(1 - q) = 0.21$, the irreducible variance of the outcome. Any deviation from $q$ adds a penalty — here $0.04$ — which is the squared distance between the claim and the truth, $(p - q)^2 = 0.04$. That is the whole content of properness in one number: exaggeration is not free, it is priced.

</details>

### Q3 · Coding: implement and test the measurement

**Question.** Implement `metrics(rows, threshold)` and add tests for the empty accepted set and for invalid inputs.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing "this must be undefined" is to assert the exact sentinel the contract promises. For the empty accepted set, the function returns `None` as the third element — not 0.0, not an exception. Assert the tuple's tail: `metrics(rows, .95)[1:] == (0, None)`. For invalid inputs, use `assertRaises`: an empty row list, a threshold of 2, a probability of 1.2, and an integer label 1 must all raise `ValueError`.

The integer-label case is the subtle one: in Python `1 == True`, so only a strict `type(y) is bool` check catches it. If your implementation uses truthiness instead, that test will fail — and the failure is the lesson.

```python
def metrics(rows, threshold):
    import math
    rows = list(rows)
    if not rows or not math.isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError("invalid data or threshold")
    squared, accepted, errors = 0.0, 0, 0
    for p, y in rows:
        if type(y) is not bool or not math.isfinite(p) or not 0 <= p <= 1:
            raise ValueError("invalid observation")
        squared += (p - int(y)) ** 2
        if p >= threshold:
            accepted += 1
            errors += int(not y)
    return squared / len(rows), accepted / len(rows), errors / accepted if accepted else None
```

Trace the `None` path: at $\tau = 0.95$ on the worked example, `accepted` stays 0 through the whole loop, so the conditional expression returns `None` instead of dividing by zero. The test for it is in [test_lab.py](test_lab.py); run it with `python scripts/check.py 45-calibration-abstention --exercise`.

**What this teaches.** Negative tests are as important as positive ones, and a sentinel value is a contract: `None` means "undefined," and every consumer must handle it. Notice the strict type check on the label — a measurement that accepts integers as booleans will silently score mislabeled data, and the score will look like evidence.

</details>

### Q4 · Intermediate: choose a threshold from a curve

**Question.** You have a validation set and a risk target of 0.10 with coverage at least 0.50. At $\tau = 0.8$ you observe coverage 0.60 and risk 0.08; at $\tau = 0.9$ you observe coverage 0.40 and risk 0.05. Which threshold do you choose, and what do you report on held-out data?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Choose $\tau = 0.8$. It meets the risk target (0.08 is below 0.10) while answering 60% of cases, and the stricter threshold buys a risk reduction of 0.03 at the price of twenty points of coverage — a bad trade unless the cost of an error is very high.

Then freeze 0.8 and evaluate it once on held-out data. Report the held-out coverage and risk you actually observe, plus the Brier score on the same data, and state the escalation path for the refused 40%: where those cases go, and what that path costs. If the held-out risk is worse than 0.08, say so plainly — that gap is information about validation noise or drift, not a reason to re-tune on the held-out set.

**Limits.** The (coverage, risk) pairs in this question are a teaching illustration with round numbers, not a measured result. A real validation sweep needs enough cases per threshold that the risk estimates are stable — with 200 cases, a risk of 0.08 has a standard error of roughly $\sqrt{0.08 \times 0.92 / 120} \approx 0.025$ on the 120 accepted cases, so the difference between 0.08 and 0.05 is inside the noise. Do not over-read small differences between neighboring thresholds.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that adding a confidence threshold improves on answering everything?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a task suite that covers easy cases, hard cases, cases where the model is confidently wrong, and cases where the confidence is near the threshold. For each case, record the model's answer, its confidence, and the correct label. Run two policies on the same cases with the same model: answer-everything, and the threshold policy with $\tau$ fitted on a separate validation split and frozen.

Report the Brier score, the coverage and selective risk of the threshold policy, the overall accuracy of answer-everything, and the cost model from Section 9 with explicit values for $C_e$ and $C_a$. Also report the calibration curve — observed correct fraction per confidence bin — and the risk–coverage curve, so a reader can see whether the threshold harvested a real ranking or a flat one.

For stochastic models, record model versions and seeds, and use paired comparisons on the same cases, so the comparison measures the policy rather than the luck of a particular sample. Prefer the threshold policy only when it meets the risk target at acceptable coverage and the cost model favors it. Keep the escalation path staffed and measured; an abstention policy whose queue is never serviced is a refusal to answer, not a safety mechanism.

**Limits.** This design is a reference experiment, not a claim that it was run. The numbers in this chapter come from four hand-checked rows and the code in [solution.py](solution.py), not from a live model evaluation. A threshold that works on a frozen suite can still fail on live traffic if confidences drift, if the task mix shifts, or if the escalation path saturates.

Production requires online monitoring of calibration and coverage against service-level objectives — none of which a frozen suite can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A confidence number is a claim about frequency: 0.9 means right about nine times out of ten, and the claim is checkable. The Brier score, the mean of $(p - y)^2$, measures how good the probabilities are — 0.2125 on the four worked rows — and it is smallest exactly when the reported probability equals the true one.

Coverage is the fraction answered and selective risk is the error rate among the answered, and raising the threshold can raise the risk when the ranking is wrong, as it did from about 0.333 to 0.5 in the worked example. The threshold is fitted on validation, frozen, and evaluated once on held-out data; an empty accepted set reports undefined risk, not zero.

Abstention has a price — the escalation cost of every refused case — and the right threshold is the one that minimizes total cost, not the one with the lowest risk. And a threshold harvests ranking; it does not create it, so a flat risk–coverage curve means the scorer needs fixing, not the dial.

**Self-check.** Can you compute the Brier score, coverage, and selective risk of four rows by hand, without looking at the table? Can you explain why the risk at $\tau = 0.95$ is `None` and not 0.0, and what a caller must do with that `None`? Can you derive why the honest report minimizes the expected Brier score, and price an exaggeration in one number?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 45-calibration-abstention --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into risk–coverage curves, recalibration, and a layered research experiment. Lesson 46 turns from scoring confidences to the splits that keep the evaluation honest — the point where a good measurement can still be ruined by a leaked test set.
