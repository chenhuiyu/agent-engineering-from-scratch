# Expected calibration error: does 90 percent mean 90 percent?

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 14 and 45, especially evaluation (Lesson 14) and calibration and abstention (Lesson 45)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have computed expected calibration error by hand and in code, and you will know exactly what each bin contributes. Second pass: Sections 5–9, then read the [deep dive](DEEP_DIVE.md) and change one variable at a time.

The mathematics in Sections 6 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the binning will feel earned rather than arbitrary.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a calibration check](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the measurement](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why does the binning change the answer?](#chapter-section-6)
- [7. From code to geometry: the reliability diagram](#chapter-section-7)
- [8. The mathematics of perfect calibration](#chapter-section-8)
- [9. The cost of small bins](#chapter-section-9)
- [10. Three ways to score a probability](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a calibration check

Two groups make predictions with different confidence. How far apart are confidence and observed correctness?

![Three-panel example: Lower-confidence bin — 4 cases: 0.50 versus 0.50 — This bin contributes zero gap. / Higher-confidence bin — 6 cases: 0.90 versus 0.50 — The gap in this bin is 0.40. / Weight by sample count — ECE = 0.6 × 0.40 = 0.24 — Don't weight the two bins equally.](../../docs/diagrams/textbook/85-mobile-example.svg)
**Figure 85.1.** Don't weight the two bins equally.

Imagine a medical test that reports a probability with every result. It says "90 percent chance this patient has the condition" for a hundred patients. If the test is honest, about ninety of those hundred patients should actually have it. If only fifty do, the test is overconfident: its 90 percent means 50 percent, and every decision made on the strength of that number is built on a lie.

Now imagine the same test says "90 percent" for one group and "10 percent" for another, and both groups are right exactly half the time. The test is wrong in opposite directions, and the two errors cancel if you average them. A single summary number computed over the whole population would report no error at all. The test looks calibrated, and it is not.

That is the whole subject of this chapter: how to measure whether a model's stated confidence matches its actual accuracy, and why the measurement depends on how you slice the predictions. The tool is expected calibration error — ECE — and it is the standard answer to the question "does 90 percent mean 90 percent?" The catch is that ECE is not one number. It is a family of numbers, one per binning, and the binning you choose decides what the measurement can see.

> **Key idea.** Calibration is a claim about groups, not about single predictions. A model is calibrated when, among all the predictions it makes with confidence $p$, the fraction that turn out correct is $p$. ECE measures how far reality is from that claim, bin by bin, weighted by bin size. If you remember one sentence from this chapter, remember that one.

That sentence is the whole chapter, stated in advance. Calibration is not accuracy: a model can be perfectly calibrated and wrong half the time, if it honestly says 50 percent. And calibration is not confidence: a model can be highly confident and perfectly calibrated, if it is right exactly as often as it claims. The measurement compares two numbers per bin — the mean confidence and the accuracy — and the gap between them is the error.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the binning will look like a detail, when it is actually the decision that defines the measurement.

### confidence

Confidence, written $p$, is the probability a model assigns to its own prediction being correct. Here $p$ is a number between $0$ and $1$, where $p = 0.9$ means the model claims a 90 percent chance of being right and $p = 0.5$ means it claims a coin flip. Confidence is a statement the model makes about itself. Whether the statement is true is a separate question, and this chapter is the test.

### accuracy

Accuracy, in one bin, is the fraction of predictions in that bin that turned out correct. Here a prediction is correct when its label is `True`, the accuracy is the number of correct predictions divided by the number of predictions in the bin, and the accuracy is a property of the data, not of the model. A bin with $10$ predictions of which $7$ were correct has accuracy $0.7$.

### bin

A bin is a group of predictions with similar confidence. In this chapter the bins are equal-width intervals over $[0, 1]$: with $B$ bins, bin $b$ covers confidence in $[\frac{b}{B}, \frac{b+1}{B})$, where $B$ is the number of bins and $b$ runs from $0$ to $B - 1$. Here the last bin also includes $p = 1$, because a confidence of exactly $1$ would otherwise fall outside every interval. The bin is the unit of the measurement: ECE compares confidence and accuracy inside each bin, never across bins.

### reliability diagram

A reliability diagram plots, for each bin, the mean confidence on the horizontal axis against the accuracy on the vertical axis. Here a perfectly calibrated model lies on the diagonal, where accuracy equals confidence, a point above the diagonal means underconfidence — the model was right more often than it claimed — and a point below the diagonal means overconfidence. The diagram is the picture ECE summarizes in one number, and it shows what the number hides: which bins are wrong and in which direction.

### expected calibration error

The expected calibration error, written ECE, is the weighted average of the absolute gaps between mean confidence and accuracy across bins: $\text{ECE} = \sum_b \frac{n_b}{N} |\bar{p}_b - \bar{a}_b|$, where $b$ runs over the non-empty bins, $n_b$ is the number of predictions in bin $b$, $N$ is the total number of predictions, $\bar{p}_b$ is the mean confidence in bin $b$, and $\bar{a}_b$ is the accuracy in bin $b$.

Here the weight $\frac{n_b}{N}$ is the fraction of predictions in the bin, and the absolute value means overconfidence and underconfidence in different bins do not cancel — they add.

Notice what is missing from these definitions. There is no model, no training loop, no threshold. That is deliberate. This chapter isolates the measurement itself — one function on a list of confidence-label pairs — and studies it until it is boring. Evaluation uses this measurement everywhere, and Section 9 says exactly where.

One more distinction, because it prevents a common confusion later: **ECE measures calibration, not accuracy**. A model that always predicts with confidence $0.5$ and is right half the time has ECE $0$ and accuracy $0.5$. A model that always predicts with confidence $0.9$ and is right 90 percent of the time also has ECE $0$, with accuracy $0.9$. Both are perfectly calibrated. Only the second is useful. ECE tells you whether to trust the number. It never tells you whether the number is good enough.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us compute ECE by hand for one small set of predictions. Take five predictions with confidences and labels:

| Prediction | Confidence $p$ | Label $y$ |
|---|---|---|
| 1 | $0.9$ | correct |
| 2 | $0.8$ | correct |
| 3 | $0.7$ | wrong |
| 4 | $0.6$ | correct |
| 5 | $0.5$ | wrong |

The mean confidence is $(0.9 + 0.8 + 0.7 + 0.6 + 0.5) / 5 = 3.5 / 5 = 0.7$. The accuracy is $3 / 5 = 0.6$. The overall gap is $|0.7 - 0.6| = 0.1$. If ECE were computed over a single bin, it would be $0.1$. But ECE is computed per bin, and the binning changes the answer. Work through three binnings of the same five predictions.

![A diagonal line of perfect calibration with one dot on it and two red dots far below it, with a big gap arrow](../../docs/diagrams/textbook/85-calibration-gap.svg)
**Figure 85.2.** Perfect calibration is the diagonal: stated confidence equals observed accuracy. Two of the three points sit far below it — the model is overconfident there, and the gap is the error.

**One bin.** All five predictions fall in a single bin covering $[0, 1]$. The bin has $n = 5$ predictions, mean confidence $0.7$, accuracy $0.6$, and gap $|0.7 - 0.6| = 0.1$. The weight is $5 / 5 = 1$, so the ECE is $1 \times 0.1 = 0.1$. One bin, one gap, one number.

**Two bins.** Bin $0$ covers $[0, 0.5)$ and bin $1$ covers $[0.5, 1]$. All five confidences are $0.5$ or above, so all five fall in bin $1$ — including the prediction with confidence exactly $0.5$, because the bin edge at $0.5$ belongs to the upper bin. The summary is identical to the one-bin case: one non-empty bin with $n = 5$, mean confidence $0.7$, accuracy $0.6$, gap $0.1$, and ECE $0.1$. Two bins, but only one of them is occupied, so the answer does not change.

**Five bins.** Now each prediction lands in its own bin: $0.5$ in bin $2$, $0.6$ in bin $3$, $0.7$ in bin $3$, $0.8$ in bin $4$, $0.9$ in bin $4$. The non-empty bins are three: bin $2$ holds one prediction with confidence $0.5$ and label wrong, so its gap is $|0.5 - 0| = 0.5$; bin $3$ holds two predictions with mean confidence $0.65$ and accuracy $0.5$, so its gap is $|0.65 - 0.5| = 0.15$; bin $4$ holds two predictions with mean confidence $0.85$ and accuracy $1.0$, so its gap is $|0.85 - 1.0| = 0.15$.

The ECE is the weighted sum: $\frac{1}{5} \times 0.5 + \frac{2}{5} \times 0.15 + \frac{2}{5} \times 0.15 = 0.1 + 0.06 + 0.06 = 0.22$.

**Ten bins.** Each prediction is alone in its bin, and the ECE is the mean of the five individual gaps: $|0.9 - 1| = 0.1$, $|0.8 - 1| = 0.2$, $|0.7 - 0| = 0.7$, $|0.6 - 1| = 0.4$, $|0.5 - 0| = 0.5$. The mean is $(0.1 + 0.2 + 0.7 + 0.4 + 0.5) / 5 = 1.9 / 5 = 0.38$.

| Bins | ECE |
|---|---|
| $1$ | $0.1$ |
| $2$ | $0.1$ |
| $5$ | $0.22$ |
| $10$ | $0.38$ |

Three things in this table deserve attention.

First, **ECE grows as the bins get finer**. The same five predictions score $0.1$ with one bin and $0.38$ with ten bins — nearly four times larger. The model did not change. The measurement changed, because finer bins separate predictions that coarser bins averaged together, and the absolute value stops opposite errors from cancelling. An ECE number without a bin count is meaningless, and comparing ECE values computed with different bin counts is comparing different measurements.

Second, **the ten-bin ECE is the mean absolute error of the individual predictions**. With one prediction per bin, each bin's gap is $|p - y|$ for a single prediction, and the ECE is the average of those gaps. That is a legitimate measurement — it is the mean absolute calibration error per prediction — but it is a noisier one, because each bin has one sample and the accuracy in a one-sample bin is either $0$ or $1$. Section 9 explains why that noise makes fine bins unreliable on small samples.

Third, **the one-bin ECE hides everything**. A single bin reports the gap between the overall mean confidence and the overall accuracy, which is $0.1$ here. It cannot see that the $0.7$ prediction was wrong while the $0.9$ prediction was right, because it averages them together. The next section's counterexample makes this failure exact: a coarse bin can report zero error for a model that is systematically wrong in both directions.

<a name="chapter-section-4"></a>

## 4. Building the measurement

Here is the complete teaching implementation. It is eleven lines long, and you should read every one of them, because there is nothing else hiding behind it — no model, no plot, no hidden state.

```python
def ece(rows, bins):
    import math
    rows = list(rows)
    if type(bins) is not int or bins < 1 or not rows:
        raise ValueError("invalid input")
    groups = [[] for _ in range(bins)]
    for p, y in rows:
        if type(y) is not bool or not math.isfinite(p) or not 0 <= p <= 1:
            raise ValueError("invalid sample")
        groups[min(int(p * bins), bins - 1)].append((p, y))
    summary = [(len(g), sum(p for p, _ in g) / len(g), sum(y for _, y in g) / len(g)) for g in groups if g]
    return sum(n * abs(p - a) for n, p, a in summary) / len(rows), summary
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause checks the inputs before any arithmetic happens. `type(bins) is not int` requires the bin count to be an integer of exactly type `int` — a boolean `True` is not accepted, because `type(True) is not int` in Python, and a float like $2.0$ is not accepted either. `bins < 1` requires at least one bin. `not rows` requires at least one prediction: ECE over zero predictions is undefined, and the function refuses to invent a value for it. Anything failing these checks raises `ValueError("invalid input")` before a number is ever returned.

The next line creates the bins: `groups = [[] for _ in range(bins)]`. Here `bins` is the number of bins and each group starts as an empty list. There is one group per bin, including bins that will end up empty. Empty bins are not an error — they are simply skipped later, when the summary is built.

The loop walks the rows and assigns each prediction to a bin. For each pair `(p, y)` it first validates the sample: `type(y) is not bool` requires the label to be a real boolean — an integer $1$ is not accepted, because `type(1) is not bool` — `math.isfinite(p)` requires the confidence to be finite, and `0 <= p <= 1` requires it to lie in $[0, 1]$. A confidence of $1.5$ or a label of $1$ raises `ValueError("invalid sample")` before the prediction reaches any bin.

Then comes the bin assignment: `groups[min(int(p * bins), bins - 1)].append((p, y))`. Here $p$ is the confidence, `bins` is the number of bins, and `int(p * bins)` is the index of the interval $[0, 1]$ that $p$ falls into. The `min(..., bins - 1)` is the edge rule from Section 2: a confidence of exactly $p = 1$ gives `int(1 * bins) = bins`, which is one past the last index, so it is clamped into the last bin.

A confidence of $p = 0.5$ with $2$ bins gives `int(1.0) = 1`, the upper bin — the edge belongs to the bin above it. Every prediction lands in exactly one bin, and the last bin is closed on both ends.

The summary line builds one triple per non-empty bin: `(len(g), sum(p for p, _ in g) / len(g), sum(y for _, y in g) / len(g))`. Here `len(g)` is the bin count $n_b$, the second element is the mean confidence $\bar{p}_b$, and the third is the accuracy $\bar{a}_b$. The `if g` filter drops empty bins: they have no mean confidence and no accuracy, and they contribute nothing.

Note that `sum(y for _, y in g)` works because a boolean `True` counts as $1$ in Python arithmetic — the sum of the labels is the number of correct predictions, and dividing by the bin count gives the accuracy.

The last line is the ECE itself: `sum(n * abs(p - a) for n, p, a in summary) / len(rows)`. Here $n$ is the bin count, `abs(p - a)` is the absolute gap $|\bar{p}_b - \bar{a}_b|$, and `len(rows)` is the total $N$. Multiplying each gap by its bin count and dividing by $N$ is the same as weighting by $\frac{n_b}{N}$, as in the definition. The function returns a pair: the ECE and the summary, so the caller can see the per-bin numbers behind the single score.

### Trying it with the five predictions

Run the five predictions from Section 3 through the function and check that the answers match your hand computation:

```python
assert ece([(.9, True), (.1, False)], 2)[0] == .1
assert ece([(1, True), (0, False)], 2)[0] == 0
```

The first assertion is the two-sample case from [test_lab.py](test_lab.py): two predictions in two different bins, each with gap $0.1$, weighted equally, giving ECE $0.1$. The second assertion is the perfect case: confidence $1$ with a correct label and confidence $0$ with a wrong label, both gaps $0$, giving ECE $0$. Run them with `python scripts/check.py 85-ece --exercise`.

### The research-free check: one bin against two

The [deep dive](DEEP_DIVE.md) poses a self-check that is worth doing here, because it is the cleanest demonstration of what binning hides. Four predictions with confidences $0.4$, $0.4$, $0.6$, $0.6$ and labels correct, correct, wrong, wrong:

```python
ece([(.4, True), (.4, True), (.6, False), (.6, False)], 1)
# (0.0, [(4, 0.5, 0.5)])
ece([(.4, True), (.4, True), (.6, False), (.6, False)], 2)
# (0.6, [(2, 0.4, 1.0), (2, 0.6, 0.0)])
```

With one bin, the mean confidence is $0.5$ and the accuracy is $0.5$, so the ECE is $0$. With two bins, the lower bin has confidence $0.4$ and accuracy $1.0$ — a gap of $0.6$, underconfident — and the upper bin has confidence $0.6$ and accuracy $0.0$ — a gap of $0.6$, overconfident.

The weighted sum is $\frac{2}{4} \times 0.6 + \frac{2}{4} \times 0.6 = 0.6$. The same four predictions score $0$ and $0.6$ depending on the binning. The one-bin number is not a measurement of calibration. It is a measurement of the average, and the average hid two opposite errors of $0.6$ each.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A measurement that only works when the predictions are clean is a demo. The interesting part of the design is the failure modes, because an evaluation pipeline meets far more ragged inputs in production than clean ones. There are five failure modes in this chapter, and one silent danger outside the code.

**Invalid input.** A non-integer bin count, a bin count below $1$, or an empty row list all raise `ValueError("invalid input")` before any arithmetic. The empty case matters most: ECE over zero predictions has no definition, and returning $0$ would report "perfectly calibrated" for a model that made no predictions at all. The test checks this: `ece([], 2)` must raise `ValueError`.

**Invalid sample.** A non-boolean label, a non-finite confidence, or a confidence outside $[0, 1]$ raises `ValueError("invalid sample")`. Each condition guards a different silent corruption. A label of $1$ instead of `True` would be summed as a correct prediction — and in this code it would actually work, which is exactly why the check rejects it: a caller passing integers is passing a different type than the contract promises, and the next caller might pass $2$.

A confidence of $1.5$ would land in a bin past the end of the list if the clamp were missing. The validation exists so that a broken row fails loudly at the measurement, instead of quietly producing a wrong ECE.

**The edge at $p = 1$.** A confidence of exactly $1$ gives `int(1 * bins) = bins`, one past the last bin index. Without the `min(..., bins - 1)` clamp, the assignment would raise an `IndexError`. With it, the prediction lands in the last bin, which is closed on both ends: $[\frac{B-1}{B}, 1]$.

The test checks this implicitly through the perfect case: `ece([(1, True), (0, False)], 2)` must return $0$, which requires the $p = 1$ prediction to land in bin $1$ and the $p = 0$ prediction to land in bin $0$.

**The edge at $p = 0.5$.** A confidence of exactly $0.5$ with $2$ bins gives `int(0.5 * 2) = 1`, the upper bin. The bin edges are half-open intervals $[\frac{b}{B}, \frac{b+1}{B})$, so a value on the boundary belongs to the bin above it. This is a convention, not a theorem: the alternative convention would put $0.5$ in the lower bin.

What matters is that the convention is consistent and documented, because a prediction on a boundary moves between bins when the convention changes, and the ECE moves with it. If your ECE changes when you reimplement the binning, check the edges first.

**Comparing ECE across bin counts.** The same predictions score $0.1$ with one bin and $0.38$ with ten bins, as Section 3 showed. Comparing those two numbers as if they measured the same thing is an error. Two ECE values are comparable only when they use the same bin count, the same bin edges, and the same data.

A paper that reports ECE without reporting the bins has reported a number that cannot be reproduced. Always report the bin count next to the ECE, and treat any ECE quoted without one as incomplete.

> **Common mistake.** Reporting ECE $0$ as proof of calibration. A one-bin ECE of $0$ proves only that the overall mean confidence equals the overall accuracy. The four-prediction counterexample in Section 4 has one-bin ECE $0$ and two-bin ECE $0.6$. Before you claim a model is calibrated, look at the reliability diagram: if the points are far from the diagonal in opposite directions, the single number is hiding the errors, not measuring them.

**The silent danger: the labels are the truth.** Nothing in this chapter's code checks whether the labels are correct. ECE compares confidence against labels, and if the labels are noisy — human annotations with disagreement, or automated labels with systematic errors — then the accuracy in each bin is the accuracy against noisy labels, not against the truth.

A model that is perfectly calibrated against the truth can show a large ECE against noisy labels, and a model that has learned the label noise can show ECE $0$ while being wrong about the world. The measurement cannot detect this. Only a check on the label quality can, for example by measuring annotator agreement before computing ECE. Section 9 returns to this, because it is the most expensive silent bug in this chapter.

<a name="chapter-section-6"></a>

## 6. The hard question: why does the binning change the answer?

So far we have used the fact that finer bins give larger ECE. Now let us derive why, because the derivation is where the binning stops looking like a nuisance and starts looking like the measurement itself.

Start from the definition with $B$ bins: $\text{ECE}_B = \sum_b \frac{n_b}{N} |\bar{p}_b - \bar{a}_b|$, where $b$ runs over the non-empty bins, $n_b$ is the bin count, $N$ is the total, $\bar{p}_b$ is the mean confidence in bin $b$, and $\bar{a}_b$ is the accuracy in bin $b$. Now split one bin into two.

The original bin has $n$ predictions with mean confidence $\bar{p}$ and accuracy $\bar{a}$, contributing $\frac{n}{N} |\bar{p} - \bar{a}|$ to the ECE. After the split, the two sub-bins have counts $n_1$ and $n_2$ with $n_1 + n_2 = n$, mean confidences $\bar{p}_1$ and $\bar{p}_2$, and accuracies $\bar{a}_1$ and $\bar{a}_2$, contributing $\frac{n_1}{N} |\bar{p}_1 - \bar{a}_1| + \frac{n_2}{N} |\bar{p}_2 - \bar{a}_2|$.

The mean confidence of the original bin is the weighted average of the sub-bin means: $\bar{p} = \frac{n_1 \bar{p}_1 + n_2 \bar{p}_2}{n}$, where $n_1$ and $n_2$ are the sub-bin counts and $\bar{p}_1$ and $\bar{p}_2$ are the sub-bin mean confidences. The same holds for the accuracy: $\bar{a} = \frac{n_1 \bar{a}_1 + n_2 \bar{a}_2}{n}$. So the original gap is the absolute value of a weighted average of the sub-bin gaps:

$$|\bar{p} - \bar{a}| = \left| \frac{n_1}{n} (\bar{p}_1 - \bar{a}_1) + \frac{n_2}{n} (\bar{p}_2 - \bar{a}_2) \right|$$

The triangle inequality says the absolute value of a sum is at most the sum of the absolute values:

$$\left| \frac{n_1}{n} (\bar{p}_1 - \bar{a}_1) + \frac{n_2}{n} (\bar{p}_2 - \bar{a}_2) \right| \leq \frac{n_1}{n} |\bar{p}_1 - \bar{a}_1| + \frac{n_2}{n} |\bar{p}_2 - \bar{a}_2|$$

Multiply both sides by $\frac{n}{N}$ and the inequality becomes a statement about ECE contributions: the original bin's contribution is at most the sum of the two sub-bins' contributions. Splitting a bin can never decrease the ECE, and it strictly increases it whenever the two sub-bins err in opposite directions — one overconfident, one underconfident — because then the absolute value on the left cancels what the sum on the right keeps separate.

That is exactly the four-prediction counterexample: one bin with gap $0$ splits into two bins with gaps $0.6$ and $0.6$, and the ECE goes from $0$ to $0.6$.

![One wide bin where +0.6 and -0.6 cancel to zero, then the same bin split in two, each half keeping its own red 0.6 error, total 0.6](../../docs/diagrams/textbook/85-bin-split.svg)
**Figure 85.3.** One bin with +0.6 and −0.6 errors cancels to zero; split it in two and each half keeps its own 0.6 error, for a total of 0.6. Splitting a bin can never decrease ECE.

The same argument applied repeatedly says ECE is monotone in refinement: any finer binning gives an ECE at least as large as any coarser binning it refines. The one-bin ECE is the smallest possible value — the gap between the overall means — and the per-prediction ECE, with one prediction per bin, is the largest — the mean of $|p - y|$ over individual predictions.

Every binning in between sits on a ladder between those two extremes, and the ladder is the measurement. There is no "true" ECE waiting at the top of the ladder. There is only the value at the binning you chose, and the honest report states the choice.

The practical consequence is a rule: **fix the binning before you compare**. Ten bins is the conventional default, and this chapter's worked examples use $2$, $5$, and $10$ to show the ladder explicitly. But the convention is only a convention. What matters is that two models are compared at the same binning, on the same data, with the same edges. A model with ECE $0.05$ at $10$ bins and a model with ECE $0.03$ at $5$ bins have not been compared. They have been measured with different rulers.

<a name="chapter-section-7"></a>

## 7. From code to geometry: the reliability diagram

The reliability diagram is the picture ECE summarizes, and it is worth reading directly, because it shows what the single number hides: which bins are wrong, in which direction, and by how much.

Take the five predictions from Section 3 and the five-bin summary the code returns: bin $2$ has one prediction with mean confidence $0.5$ and accuracy $0.0$; bin $3$ has two predictions with mean confidence $0.65$ and accuracy $0.5$; bin $4$ has two predictions with mean confidence $0.85$ and accuracy $1.0$.

Plot those three points against the diagonal, where accuracy equals confidence. Bin $2$ sits below the diagonal by $0.5$: the model claimed $0.5$ and was right $0$ percent of the time — overconfident. Bin $3$ sits below the diagonal by $0.15$: the model claimed $0.65$ and was right half the time — overconfident.

Bin $4$ sits above the diagonal by $0.15$: the model claimed $0.85$ and was right every time — underconfident.

The ECE of $0.22$ is the weighted average of the vertical distances from the diagonal: $\frac{1}{5} \times 0.5 + \frac{2}{5} \times 0.15 + \frac{2}{5} \times 0.15 = 0.1 + 0.06 + 0.06 = 0.22$. That is all the number is: a weighted mean distance from the diagonal. The diagram adds what the number cannot: the direction.

Two of the three bins are overconfident and one is underconfident, and the overconfidence is concentrated at low confidence while the underconfidence sits at high confidence. A single number cannot say that. The diagram can.

A perfectly calibrated model has all its points on the diagonal. Ten predictions at confidence $0.7$ with seven correct give one point at $(0.7, 0.7)$, exactly on the diagonal, and ECE $0$ at $10$ bins. That is the honest $0$: every bin on the diagonal, not an average that happens to cancel.

Compare it with the four-prediction counterexample, where the one-bin ECE is also $0$ but the two-bin diagram has points at $(0.4, 1.0)$ and $(0.6, 0.0)$ — one far above the diagonal, one far below it. The two zeros are different zeros. The diagram tells them apart. The number does not.

Two companion scores belong next to the diagram, because they measure things ECE does not. The **Brier score** is the mean squared error between confidence and label: $\text{Brier} = \frac{1}{N} \sum_i (p_i - y_i)^2$, where $p_i$ is the confidence of prediction $i$ and $y_i$ is its label, $1$ for correct and $0$ for wrong.

For the four-prediction counterexample, the Brier score is $(0.36 + 0.36 + 0.36 + 0.36) / 4 = 0.36$. The Brier score is a proper scoring rule: it is minimized, in expectation, by reporting the true probability, and it does not depend on any binning. The **log loss**, or NLL, is $-\frac{1}{N} \sum_i [y_i \log p_i + (1 - y_i) \log (1 - p_i)]$, where $p_i$ is the confidence and $y_i$ is the label.

For the same four predictions it is $-\log 0.4 \approx 0.9163$. Log loss is also a proper scoring rule, and it punishes confident errors far more harshly than the Brier score does. Neither needs bins. Both complement ECE: ECE says whether the confidence means what it claims, Brier and log loss say how good the probabilities are overall.

For the five predictions of Section 3, the Brier score is $(0.01 + 0.04 + 0.49 + 0.16 + 0.25) / 5 = 0.95 / 5 = 0.19$, and the log loss is $-\frac{1}{5} [\log 0.9 + \log 0.8 + \log 0.3 + \log 0.6 + \log 0.5] \approx 0.5473$. The three numbers — ECE $0.22$ at $5$ bins, Brier $0.19$, log loss $0.5473$ — measure different things, and a report that quotes only one of them is telling one third of the story.

<a name="chapter-section-8"></a>

## 8. The mathematics of perfect calibration

Everything so far has been about finite samples. Now step back and define what perfect calibration means for the generator itself, because the definition shows where the measurement's guarantees stop.

A model is perfectly calibrated when, for every confidence value $p$, the fraction of predictions with that confidence that turn out correct equals $p$. In symbols, $\mathbb{P}(y = 1 \mid \hat{p} = p) = p$, where $\hat{p}$ is the model's stated confidence, $y = 1$ means the prediction was correct, and $\mathbb{P}$ is the probability over the data distribution.

Here the conditioning is on the stated confidence: among all the cases where the model says $p$, the true frequency of correctness is $p$. That is the definition. It says nothing about accuracy, nothing about the distribution of confidences, and nothing about any single prediction.

The definition has an immediate consequence for the expected gap. For a perfectly calibrated model, the expected value of the label given confidence $p$ is $p$ itself, so the expected gap in a bin is the average of $|\bar{p}_b - \bar{a}_b|$ over sampling variation — and that average is positive whenever the bin has finite samples, because the absolute value turns random noise into a one-sided error.

This is the finite-sample bias of ECE: **even a perfectly calibrated model has positive expected ECE on a finite sample**, because the absolute gap measures noise as well as miscalibration. The bias shrinks as the bins get more samples, and it grows as the bins get finer, which is the second reason — after the refinement monotonicity of Section 6 — that fine bins on small samples report large ECE values for models that are actually fine.

The same definition exposes what ECE cannot see. Two models can have identical ECE and different calibration in every bin, because ECE averages the absolute gaps and forgets the signs. A model that is overconfident by $0.2$ in half its bins and underconfident by $0.2$ in the other half has the same ECE as a model that is overconfident by $0.2$ everywhere — but the first model needs a different fix in each bin, while the second needs one global adjustment. The reliability diagram distinguishes them. The number does not.

![Two reliability diagrams side by side, both labeled ECE 0.2: dots scattered above and below the diagonal on the left, all below it on the right](../../docs/diagrams/textbook/85-two-diagrams.svg)
**Figure 85.4.** Two models, both ECE 0.2: one errs in both directions, the other is overconfident everywhere. The single number cannot tell them apart — which model would you trust?

The honest summary of the mathematics is one paragraph: perfect calibration is a conditional statement about frequencies, $\mathbb{P}(y = 1 \mid \hat{p} = p) = p$; ECE estimates the violation of that statement bin by bin, weighted by bin size; the estimate is biased upward on finite samples because the absolute value rectifies noise; and the single number forgets the direction of the error, so the diagram is part of the measurement, not decoration.

Everything else — the bin count, the edge rule, the companion scores — is bookkeeping around this core, and Section 9 lists the costs.

<a name="chapter-section-9"></a>

## 9. The cost of small bins

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what happens when the bins get small, because the accuracy in a bin is estimated from the predictions in that bin, and a small bin gives a noisy estimate.

The accuracy in a bin is a proportion estimated from $n_b$ samples. If the true accuracy in the bin is $a$, the standard error of the estimate is $\sqrt{\frac{a(1 - a)}{n_b}}$, where $a$ is the true accuracy and $n_b$ is the number of predictions in the bin. At $a = 0.5$ — the noisiest case — a bin with $n_b = 10$ predictions has standard error $\sqrt{0.25 / 10} \approx 0.158$.

A bin with $n_b = 100$ predictions has standard error $\sqrt{0.25 / 100} = 0.05$. The gap in a ten-sample bin is uncertain by about $0.16$ before any miscalibration is involved. A bin that reports a gap of $0.15$ on ten samples has reported noise, not a finding.

Work it out for numbers you can feel. Take $N = 100$ predictions and $10$ bins. If the predictions spread evenly, each bin has $10$ predictions, and each bin's accuracy is uncertain by about $0.16$ at the worst case. The ECE is a weighted average of ten such noisy gaps, and the noise does not average away: the absolute value makes each bin's noise contribute positively, so the ECE is biased upward by roughly the average noise level.

With $N = 10000$ predictions and the same $10$ bins, each bin has $1000$ predictions, the standard error falls to about $0.016$, and the bias becomes negligible. The measurement is only as good as the smallest bin it depends on.

Three responses to the cost are worth knowing by name. **Equal-mass bins** — also called quantile bins — put the same number of predictions in each bin instead of the same width of confidence, so no bin is starved of samples. They answer a different diagnostic question: equal-width bins ask "how calibrated is the model at confidence $0.8$?", while equal-mass bins ask "how calibrated is the model on its most confident tenth of predictions?" **Bootstrap intervals** resample the predictions with replacement and recompute ECE many times, giving an interval for the ECE rather than a point estimate.

And **recalibration on validation only** fits any correction — a temperature, a Platt scaling, an isotonic regression — on a held-out set, never on the set used to measure the ECE, because fitting and measuring on the same data reports the fit, not the calibration.

A note on what this chapter's code does not do: it implements equal-width bins only. Equal-mass binning, bootstrap intervals, and recalibration are extensions, and the [deep dive](DEEP_DIVE.md) lists them as the research assignment. The code is the measurement, not the whole evaluation practice. When you report an ECE, report the bin count, the sample size, and the per-bin counts from the summary — the three numbers that say whether the measurement itself can be trusted.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a measurement that looks like a fact — the ECE, the per-bin gap — turns out to be an estimate with bias and variance, and the cost is managed by measurement design rather than by faith. That is what evaluation engineering is: the metric gives you a number, and the design tells you whether the number means anything.

<a name="chapter-section-10"></a>

## 10. Three ways to score a probability

Three ways of scoring stated probabilities sit on the same spectrum, and choosing between them is easier once you have seen ECE working. They differ in one thing: what they punish and whether they need bins.

**ECE** is the binned absolute gap: $\text{ECE} = \sum_b \frac{n_b}{N} |\bar{p}_b - \bar{a}_b|$, where $b$ runs over the non-empty bins, $n_b$ is the bin count, $N$ is the total, $\bar{p}_b$ is the mean confidence, and $\bar{a}_b$ is the accuracy. It is interpretable — it reads as "the average amount by which confidence and accuracy disagree" — and it is the standard report for calibration.

Its weakness is the one from Sections 6 and 9: it depends on the binning, it is biased upward on finite samples, and it forgets the direction of the error. Use it for reporting calibration, always with the bin count and the reliability diagram beside it.

**Brier score** is the mean squared error: $\text{Brier} = \frac{1}{N} \sum_i (p_i - y_i)^2$, where $p_i$ is the confidence of prediction $i$ and $y_i$ is its label. It needs no bins, it is a proper scoring rule — minimized in expectation by reporting the true probability — and it decomposes into calibration plus refinement plus irreducible uncertainty.

Its weakness is that it mixes calibration with accuracy: a model can improve its Brier score by becoming more accurate without becoming better calibrated, and the single number does not say which happened. Use it for comparing probability quality overall, and decompose it when you need to know why it moved.

**Log loss** is the mean negative log-likelihood: $\text{LogLoss} = -\frac{1}{N} \sum_i [y_i \log p_i + (1 - y_i) \log (1 - p_i)]$, where $p_i$ is the confidence and $y_i$ is the label. It also needs no bins, it is also a proper scoring rule, and it punishes confident errors far more harshly than the Brier score: a confident wrong prediction with $p = 0.99$ and $y = 0$ contributes $-\log 0.01 \approx 4.605$ to the log loss but only $(0.99)^2 \approx 0.98$ to the Brier score.

Its weakness is the mirror image: a single confident error can dominate the average, so the log loss is sensitive to outliers in a way the Brier score is not. Use it when confident errors are the failure you care about most, and check the worst individual contributions before trusting the mean.

These three compose in practice, not in code: ECE for the calibration report, Brier for the overall probability comparison, log loss for the confident-error audit. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Report ECE with its bins and its diagram when the question is calibration. Report Brier when the question is overall probability quality. Report log loss when the question is confident errors. Never report one of them as if it answered the other two questions.

The common failure is the reverse: quoting a low ECE as proof that the probabilities are good, when the model is calibrated and useless — always saying $0.5$ and right half the time — or quoting a low Brier score as proof of calibration, when the model became more accurate without becoming better calibrated. The score is the answer to one question. Ask the question it answers.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real evaluations.

> **Misunderstanding 1 — "ECE of zero means the model is calibrated."** No. ECE of zero at one binning means the average gap at that binning is zero. The four-prediction counterexample has one-bin ECE $0$ and two-bin ECE $0.6$. A zero at a coarse binning proves nothing about finer bins. Always say the bin count, and always look at the diagram.

> **Misunderstanding 2 — "Calibration and accuracy are the same thing."** No. A model that always says $0.5$ and is right half the time has ECE $0$ and accuracy $0.5$. A model that always says $0.9$ and is right 90 percent of the time also has ECE $0$, with accuracy $0.9$. Both are calibrated. Only the second is useful. ECE measures whether to trust the number, not whether the number is good enough.

> **Misunderstanding 3 — "A lower ECE always means a better model."** No. A lower ECE at a coarser binning means nothing about a finer binning, and a lower ECE on a small sample can be luck: the finite-sample bias in Section 8 means small samples report larger ECE, so a model evaluated on fewer predictions can look worse for no reason except the sample size. Compare ECE only at the same binning and the same sample size.

> **Misunderstanding 4 — "ECE is a proper scoring rule."** No. ECE is bin-dependent and not a proper scoring rule by itself: a model can reduce its ECE by changing its reported confidences without changing its true probabilities, for example by moving predictions across bin edges. Brier score and log loss are proper scoring rules. ECE is a diagnostic built on top of them, not a replacement for them.

> **Misunderstanding 5 — "Overconfidence and underconfidence cancel."** No — not in ECE, and that is the point of the absolute value. They cancel in the overall mean gap, which is why the one-bin ECE can be $0$ for a badly miscalibrated model. Inside ECE, each bin's gap is taken in absolute value first, so opposite errors add. If your summary number lets opposite errors cancel, you are not measuring ECE. You are measuring the mean.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing the measurement by hand before trusting code.

### Q1 · Beginner: compute ECE for two predictions

**Question.** Two predictions: confidence $0.9$ with a correct label, and confidence $0.1$ with a wrong label. Compute the ECE with $2$ bins. Here the bins are $[0, 0.5)$ and $[0.5, 1]$, and ECE is $\sum_b \frac{n_b}{N} |\bar{p}_b - \bar{a}_b|$.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The $0.9$ prediction falls in bin $1$ and the $0.1$ prediction falls in bin $0$. Bin $0$ has one prediction with confidence $0.1$ and accuracy $0$, so its gap is $|0.1 - 0| = 0.1$. Bin $1$ has one prediction with confidence $0.9$ and accuracy $1$, so its gap is $|0.9 - 1| = 0.1$. The ECE is $\frac{1}{2} \times 0.1 + \frac{1}{2} \times 0.1 = 0.1$.

**Answer.** ECE $0.1$.

**What this teaches.** Each bin contributes its gap weighted by its share of predictions. With one prediction per bin, the ECE is the mean of the individual gaps $|p - y|$. If you got $0$, you probably averaged the signed gaps instead of the absolute ones.

</details>

### Q2 · Calculation: one bin against two

**Question.** Four predictions with confidences $0.4$, $0.4$, $0.6$, $0.6$ and labels correct, correct, wrong, wrong. Compute the ECE with $1$ bin and with $2$ bins. Here the labels are $1$, $1$, $0$, $0$ in order.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** With $1$ bin, the mean confidence is $(0.4 + 0.4 + 0.6 + 0.6) / 4 = 0.5$ and the accuracy is $2 / 4 = 0.5$, so the gap is $|0.5 - 0.5| = 0$ and the ECE is $0$. With $2$ bins, the lower bin holds the two $0.4$ predictions with accuracy $1.0$, gap $|0.4 - 1.0| = 0.6$; the upper bin holds the two $0.6$ predictions with accuracy $0.0$, gap $|0.6 - 0| = 0.6$. The ECE is $\frac{2}{4} \times 0.6 + \frac{2}{4} \times 0.6 = 0.6$.

**Answer.** ECE $0$ with $1$ bin; ECE $0.6$ with $2$ bins.

**What this teaches.** A coarse bin can report zero error for a model that is systematically wrong in both directions. The one-bin number is the gap of the averages. The two-bin number is the average of the gaps. They are different measurements, and the finer one sees what the coarser one hides.

</details>

### Q3 · Coding: implement and test the measurement

**Question.** Implement `ece(rows, bins)` and add tests for the two-prediction case, the perfect case, and one invalid input of your own.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): validate the bin count and the rows, assign each prediction to a bin with the edge clamp, build the per-bin summary, and return the weighted absolute gaps with the summary. The tests in [test_lab.py](test_lab.py) check the two-prediction case — `ece([(.9, True), (.1, False)], 2)[0]` must be $0.1$ — and the perfect case — `ece([(1, True), (0, False)], 2)[0]` must be $0$ — and one invalid case — `ece([], 2)` must raise `ValueError`. Add an invalid-sample test of your own:

```python
def test_invalid_sample(self):
    with self.assertRaises(ValueError):
        ece([(1.5, True)], 2)
```

**What this teaches.** The guard clauses are part of the contract, not decoration. A test that only checks correct values cannot catch an implementation that silently accepts a confidence of $1.5$ or returns $0$ for an empty row list. Negative tests — tests that something *must* fail — are how you prove the guards work.

</details>

### Q4 · Intermediate: Brier score and log loss beside ECE

**Question.** For the four predictions of Q2 — confidences $0.4$, $0.4$, $0.6$, $0.6$ with labels correct, correct, wrong, wrong — compute the Brier score and the log loss, and explain what each one adds beyond the two-bin ECE of $0.6$.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The Brier score is the mean squared error: $((0.4 - 1)^2 + (0.4 - 1)^2 + (0.6 - 0)^2 + (0.6 - 0)^2) / 4 = (0.36 + 0.36 + 0.36 + 0.36) / 4 = 0.36$. The log loss is the mean negative log-likelihood: $-[\log 0.4 + \log 0.4 + \log 0.4 + \log 0.4] / 4 = -\log 0.4 \approx 0.9163$, because the two correct predictions contribute $-\log 0.4$ each and the two wrong ones contribute $-\log(1 - 0.6) = -\log 0.4$ each.

The two-bin ECE of $0.6$ says the confidence disagrees with accuracy by $0.6$ on average. The Brier score of $0.36$ and the log loss of $0.9163$ add what ECE cannot: they need no bins, they are proper scoring rules, and they measure overall probability quality rather than binned calibration alone.

**Answer.** Brier score $0.36$; log loss about $0.9163$.

**What this teaches.** Three scores, three questions. ECE asks whether the confidence means what it claims, at a given binning. Brier asks how good the probabilities are overall. Log loss asks the same question with a much harsher penalty for confident errors. A report that quotes only one of them is telling one third of the story.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that a recalibration method actually improves calibration, rather than merely changing the numbers?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a held-out evaluation set with at least a few thousand predictions, and split it into a validation set and a test set. Fit the recalibration — a temperature, a Platt scaling, or an isotonic regression — on the validation set only, never on the test set. Then compute ECE at $10$ equal-width bins, the Brier score, and the log loss on the test set, before and after recalibration, and plot the reliability diagrams for both.

Also compute bootstrap intervals for the ECE by resampling the test predictions with replacement and recomputing ECE many times. The recalibrated model should show a smaller ECE with a bootstrap interval that excludes the original ECE, smaller Brier and log loss, and points closer to the diagonal — and the improvement should hold when you repeat the split with a different random seed. If it does not, say so in the report rather than assuming the textbook is right.

**Limits.** A held-out evaluation establishes measurement behavior, not production performance. It has fixed labels, no distribution shift over time, no label noise beyond what the dataset already contains, and no cost for abstaining. A real deployment has all four, and any of them can dominate the effect of recalibration. State these limits in the report, alongside the results, and do not present toy numbers as evidence about a deployed system.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Calibration means that among predictions made with confidence $p$, the fraction correct is $p$, and expected calibration error measures the violation bin by bin: $\text{ECE} = \sum_b \frac{n_b}{N} |\bar{p}_b - \bar{a}_b|$. The binning is part of the measurement: splitting a bin can never decrease ECE, the one-bin value is the gap of the averages, the per-prediction value is the mean of $|p - y|$, and the same five predictions score $0.1$ with one bin and $0.38$ with ten.

The reliability diagram shows what the single number hides — which bins are wrong and in which direction — and the Brier score and log loss complement ECE because they need no bins and are proper scoring rules. Even a perfectly calibrated model has positive expected ECE on a finite sample, because the absolute value turns sampling noise into a one-sided error, and the noise is worst when bins are small.

And ECE is one component of evaluation, not the whole practice — the labels, the sample size, the bin count, and the diagram sit around it, and the measurement cannot detect a mistake in any of them.

**Self-check.** Can you compute the ECE for the five predictions of Section 3 at $1$, $2$, $5$, and $10$ bins without looking at the table? Can you prove from the triangle inequality that splitting a bin never decreases ECE, including when the increase is strict? Can you explain why a one-bin ECE of $0$ proves nothing about calibration, and what three numbers a report must carry next to any ECE value?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 85-ece --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into calibration estimators and binning sensitivity. Lesson 86 turns a single calibration number into a comparison: McNemar's test for whether two models actually differ.
