# Masked negative log-likelihood: pay only for the tokens you teach

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 18 and 65, especially sampling (Lesson 18) and tokenization (Lesson 65)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have computed a masked mean loss by hand and in code, and you will know exactly which positions the mean counts and which it ignores. Second pass: Sections 5–9, then read the [deep dive](DEEP_DIVE.md) and change one variable at a time.

The mathematics in Sections 6 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the mask will feel earned rather than arbitrary.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a mask](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the loss](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: what is the gradient, and where does it go?](#chapter-section-6)
- [7. From code to arithmetic: what the mean actually weighs](#chapter-section-7)
- [8. The mathematics of the logsumexp](#chapter-section-8)
- [9. The cost of a full vocabulary](#chapter-section-9)
- [10. Three reductions, three objectives](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a mask

A chat example has two user tokens and two assistant tokens. What should the mean loss divide by if only replies are trained?

![Three-panel example: User tokens — Mask: 0, 0 — Neither loss nor count / Assistant tokens — Losses: 0.2, 0.8 — Together they contribute 1.0 / Average over kept tokens — 1.0 / 2 = 0.5 — Dividing by 4 understates loss](../../docs/diagrams/textbook/66-mobile-example.svg)
**Figure 66.1.** Dividing by 4 understates loss.

Imagine you train a chatbot on conversations. Each training example is a prompt followed by an answer: the user asks a question, the assistant replies. You want the model to learn to produce the answer. You do not want it to learn to produce the prompt — the prompt is the input, not the target. But the model reads the whole sequence, prompt and answer together, in one pass. How do you teach it to pay attention to the answer and ignore the prompt when the loss is computed?

The naive answer is to compute the loss over every token. That teaches the model to predict the user's questions as well as the assistant's answers. It wastes training signal on text the model will never be asked to generate, and worse, it rewards the model for memorizing prompts. The loss goes down, the model looks better on paper, and it has learned the wrong thing.

The standard answer is a mask. Each position in the sequence gets a flag: supervised or not. The loss averages only the supervised positions. Prompt tokens are masked out, padding tokens are masked out, and only the answer tokens contribute. The idea is one line long, but the arithmetic around it — what the denominator counts, what happens when nothing is supervised, what the gradient looks like at a masked position — is where real training bugs live.

> **Key idea.** The mask decides what the model is taught, not what the model sees. Masked positions still condition everything after them through attention; they simply contribute no loss and receive no gradient. If you remember one sentence from this chapter, remember that one.

That distinction is the whole chapter, stated in advance. Seeing is not supervising. A prompt token shapes the answer through attention, and at the same time its own prediction earns no loss. Confuse the two and you will either train on the wrong tokens or, just as bad, throw away the context the answer needs.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the denominator of the mean will look like a detail, when it is actually the decision that defines the objective.

### logits

Logits, written $z$, are the raw scores a model assigns to each vocabulary item at one position, before any normalization. Here $z$ is a vector with one entry per vocabulary item, $z_j$ is the score for item $j$, and the vocabulary size is $V$. Logits can be any real number: negative, zero, or as large as $1000$. They are not probabilities, and they do not sum to $1$.

### softmax

The softmax turns logits into probabilities. For logits $z$ and item $j$, the probability is $p_j = \frac{\exp(z_j)}{\sum_k \exp(z_k)}$, where $\exp$ is the exponential function, $z_j$ is the logit for item $j$, and the sum in the denominator runs over all $V$ vocabulary items. The probabilities are positive and sum to $1$. Softmax is the bridge between raw scores and the probability the loss actually talks about.

### negative log-likelihood

The negative log-likelihood, written NLL, is the loss for one supervised position. For logits $z$ and target token $y$, it is $\text{NLL}(z, y) = -\log p_y$, where $p_y$ is the softmax probability of the target token $y$ and $\log$ is the natural logarithm. A probability of $1$ gives a loss of $0$; a probability of $0.5$ gives a loss of about $0.693$; a probability near $0$ gives a loss that grows without bound. The loss is large exactly when the model is confidently wrong.

### mask

A mask is a per-position flag saying whether that position is supervised. In this chapter the mask is a list of booleans, one per position: `True` means the position contributes its loss to the mean, `False` means it contributes nothing — no loss, no gradient, and no place in the denominator. Padding positions are always masked out. Prompt positions are masked out in response-only training. The mask is data, not model behavior: the same sequence with a different mask defines a different training objective.

### reduction

The reduction is how per-position losses are combined into one number. This chapter uses the token mean: add the losses of all supervised positions and divide by the number of supervised positions. The denominator is the count of `True` entries in the mask, not the length of the sequence. That one choice is the difference between a correct loss and a loss silently diluted by padding.

Notice what is missing from these definitions. There is no optimizer, no batching, no distributed training, no learning-rate schedule. That is deliberate. This chapter isolates one component — the masked mean loss for one batch — and studies it until it is boring. Full training adds the other pieces around it, and Section 9 says exactly which pieces those are.

One more distinction, because it prevents a common confusion later: the **label** at a position is the token the model must predict, and in causal training the label is the *next* token, not the token at the same position. The logits at position $t$ predict the token at position $t + 1$. If you align labels without shifting, you train the model to predict the token it has just seen, which is trivially easy and teaches nothing. Section 4 returns to this.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us compute the loss by hand for one small batch. Take three positions with a vocabulary of two items. The logits, labels, and mask are:

| Position | Logits | Label | Mask |
|---|---|---|---|
| 0 | $[2, 1, 0]$ | 0 | `True` |
| 1 | $[0, 0]$ | 1 | `True` |
| 2 | $[1000, 1000]$ | $-100$ | `False` |

Wait — position 0 has three logits, so its vocabulary size is $3$, while position 1 has two. In a real batch every row has the same vocabulary size; this table is deliberately ragged so that each row can be checked on its own. Read each row as its own tiny example, and the batch as three separate computations that happen to sit side by side.

![Three rows of token boxes; the first two glow amber and drop coins into a jar labeled MEAN, the third is crossed out and its coins fall on the floor](../../docs/diagrams/textbook/66-masked-mean.svg)
**Figure 66.2.** Only the two kept positions pay into the mean; the masked position contributes no loss, no gradient, and no place in the denominator.

**Position 0.** The logits are $[2, 1, 0]$ and the target is $0$. The softmax probabilities are proportional to $\exp(2)$, $\exp(1)$, and $\exp(0)$, which are about $7.389$, $2.718$, and $1$. Their sum is about $11.107$, so the probabilities are about $0.665$, $0.245$, and $0.090$. The target probability is $p_0 \approx 0.665$, and the loss is $-\log(0.665) \approx 0.4076$. Work it as a logsumexp instead: $\log(\exp(2) + \exp(1) + \exp(0)) \approx 2.4076$, minus the target logit $2$, gives $0.4076$. Both routes agree, as they must.

**Position 1.** The logits are $[0, 0]$ and the target is $1$. Both probabilities are $0.5$, so the loss is $-\log(0.5) = \log 2 \approx 0.6931$. This is the loss of a fair coin: the model is maximally uncertain between two items, and the loss is exactly $\log 2$. Remember this number. It is the baseline every other loss in this chapter is measured against.

**Position 2.** The logits are $[1000, 1000]$, the label is $-100$, and the mask is `False`. The label $-100$ is the conventional "ignore" marker, not a vocabulary index. This position contributes nothing: no loss, no gradient, no place in the denominator. It does not matter that the logits are enormous. It does not matter that the label is not a valid index. A masked position is never even looked at, which is why the code in Section 4 can skip it before any validation.

The batch loss is the mean over the two supervised positions: $(0.4076 + 0.6931) / 2 \approx 0.5504$. That denominator, $2$, is the number of `True` entries in the mask. If the denominator were $3$ — the length of the batch — the loss would be about $0.3669$, a smaller number that means nothing. A smaller loss is not a better model when the denominator is wrong; it is a bookkeeping error wearing a good number as a disguise.

Three things in this table deserve attention.

First, **the masked position is skipped before validation, not after**. The code never checks whether $-100$ is a valid index, because it never looks at the row. That ordering is a design decision: masking is a gate, and anything behind the gate is invisible. Section 5 explains what happens when the gate is applied in the wrong order.

Second, **the loss of a uniform distribution is $\log V$**, where $V$ is the vocabulary size. Position 1 has $V = 2$ and loss $\log 2 \approx 0.6931$. A uniform distribution over $V = 128000$ items would give a loss of $\log 128000 \approx 11.76$. That is the loss of a model that has learned nothing at all. Any trained loss far below that number is evidence of learning; any loss near it is evidence that the model is still guessing.

Third, **perplexity is the exponential of the loss**. The perplexity of position 1 is $\exp(0.6931) = 2.0$, which reads as "the model is as uncertain as if it were choosing between $2$ equally likely items." The perplexity of position 0 is $\exp(0.4076) \approx 1.503$. Perplexity turns an abstract loss into a concrete count of effective choices, and it is the number most training reports quote. But perplexity inherits the denominator: a perplexity computed over a wrongly diluted loss is wrong in exactly the same way.

<a name="chapter-section-4"></a>

## 4. Building the loss

Here is the complete teaching implementation. It is twelve lines long, and you should read every one of them, because there is nothing else hiding behind it — no training loop, no optimizer, no hidden state.

```python
def nll(logits, labels, mask):
    import math
    if not len(logits) == len(labels) == len(mask):
        raise ValueError("length mismatch")
    out = []
    for row, y, keep in zip(logits, labels, mask):
        if not keep:
            continue
        if not row or type(y) is not int or not 0 <= y < len(row) or not all(math.isfinite(x) for x in row):
            raise ValueError("invalid active row")
        m = max(row)
        out.append(math.log(sum(math.exp(x - m) for x in row)) + (m - row[y]))
    if not out:
        raise ValueError("empty supervision")
    return sum(out) / len(out)
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause checks the shapes before any arithmetic happens. `len(logits) == len(labels) == len(mask)` requires the three lists to have the same length: one label and one mask entry per row of logits. If they disagree, the call raises `ValueError("length mismatch")` before a number is ever returned. A shape mismatch is a caller error, and the loudest place to catch it is here, not three functions later when a silent broadcast has already produced a wrong mean.

The loop walks the three lists together with `zip`. For each row it first asks `if not keep: continue`. This is the mask gate from Section 3, and its position is the most important line in the function. A masked row is skipped before anything else happens: before the row is checked, before the label is validated, before any exponential is computed.

The label $-100$ in a masked row is never examined, and enormous logits in a masked row never reach the arithmetic. Masking is a gate, not a filter applied afterwards.

Only a supervised row reaches the validation: `if not row or type(y) is not int or not 0 <= y < len(row) or not all(math.isfinite(x) for x in row)`. Four conditions, each load-bearing. The row must be non-empty, because a row with no logits has no distribution. The label must be an integer of exactly type `int` — a boolean `True` is not accepted, because `type(True) is not int` in Python, and a float label like $1.0$ is not accepted either.

The label must satisfy $0 \leq y < \text{len(row)}$: here $y$ is the target index and $\text{len(row)}$ is the vocabulary size, so $y$ must name a real item. And every logit must be finite: an infinite or `NaN` logit would silently poison the sum. Anything failing these checks raises `ValueError("invalid active row")` before a number is ever returned.

Then comes the stable computation, in two lines. `m = max(row)` finds the largest logit, and the loss is `math.log(sum(math.exp(x - m) for x in row)) + (m - row[y])`. Here $m$ is the maximum logit, $x$ runs over the logits in the row, and $\text{row}[y]$ is the logit of the target token.

Subtracting $m$ before exponentiating is the whole trick: every exponent is now at most $0$, so $\exp(x - m)$ is at most $1$, and the sum can never overflow. Adding $m$ back afterwards restores the exact value, because $\log \sum_j \exp(z_j) = m + \log \sum_j \exp(z_j - m)$ for any $m$.

The naive version, $\log \sum_j \exp(z_j) - z_y$, computes $\exp(1000)$ directly and fails: Python raises `OverflowError: math range error`. The stable version returns $\log 2 \approx 0.6931$ for the $[1000, 1000]$ row, because the two exponentials are both $\exp(0) = 1$, their sum is $2$, and $\log 2 + (1000 - 1000) = \log 2$.

After the loop, `if not out: raise ValueError("empty supervision")` handles the case where every position was masked. There is no mean of zero numbers. The function refuses to invent one: it raises instead of returning $0$, because returning $0$ would report "perfect loss" for a batch that taught the model nothing. A batch with no supervised positions is a data bug, and the honest response is an error.

The last line is the reduction: `return sum(out) / len(out)`. Here `out` holds one loss per supervised position, and `len(out)` is the count of supervised positions — the number of `True` entries in the mask. That denominator is the entire subject of Section 3, and it is the line most implementations get wrong when they divide by the batch length instead.

### Trying it with the three rows

Run the three rows from Section 3 through the function and check that the answers match your hand computation:

```python
assert nll([[1000, 1000], []], [1, -100], [True, False]) == math.log(2)
assert nll([[0, 0], [0, 0]], [0, 1], [1, 1]) == math.log(2)
```

The first assertion is the stability test from [test_lab.py](test_lab.py): logits of $1000$ would overflow the naive computation, and the masked row with label $-100$ must be skipped before validation. The second assertion is the uniform baseline: two rows, both uniform over two items, both losses $\log 2$, mean $\log 2$. Run them with `python scripts/check.py 66-masked-nll --exercise`.

### The research-free check: three probabilities, one mask

The [deep dive](DEEP_DIVE.md) poses a self-check that is worth doing here, because it is the same arithmetic with probabilities instead of logits. Three target probabilities $0.5$, $0.25$, and $0.1$, with mask $[1, 1, 0]$. Here $0.5$, $0.25$, and $0.1$ are the model's probabilities for the target tokens, and the mask says the third position is not supervised.

The losses are $-\log 0.5 \approx 0.6931$ and $-\log 0.25 \approx 1.3863$, and the mean is $(0.6931 + 1.3863) / 2 \approx 1.0397$. Verify it in code with logits $\log 0.5$, $\log 0.25$, and $\log 0.1$:

```python
nll([[math.log(0.5), math.log(0.5)],
     [math.log(0.25), math.log(0.75)],
     [math.log(0.1), math.log(0.9)]], [0, 0, 0], [True, True, False])
# 1.0397207708399179
```

The third position, with target probability $0.1$ and loss $-\log 0.1 \approx 2.3026$, is excluded entirely. Including it would give $(0.6931 + 1.3863 + 2.3026) / 3 \approx 1.4607$, a different number answering a different question. The mask is not a detail of the code. It is the definition of the objective.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A loss that only works when the batch is clean is a demo. The interesting part of the design is the failure modes, because a training loop meets far more ragged batches in production than clean ones. There are five failure modes in this chapter, and one silent danger outside the code.

**Length mismatch.** Three lists of different lengths raise `ValueError("length mismatch")` before any arithmetic. A batch where the labels are one shorter than the logits is a data-pipeline bug, and `zip` would silently drop the extra row if the guard were missing. The guard exists so that the truncation never happens quietly. The test in [test_lab.py](test_lab.py) does not check this case directly; add it yourself in Exercise Q3.

**Empty supervision.** A batch where every mask entry is `False` raises `ValueError("empty supervision")`. The alternative — returning $0$ — would report a perfect loss for a batch that taught nothing, and an optimizer would happily take a step on it. The test checks this: `nll([[1]], [-100], [False])` must raise `ValueError`. Notice the label $-100$ is never validated, because the row is masked. The mask gate comes first, and the error is about supervision, not about the label.

**Invalid active row.** A supervised row with an empty logit list, a non-integer label, an out-of-range label, or a non-finite logit raises `ValueError("invalid active row")`. Each condition guards a different silent corruption. An out-of-range label would index the wrong logit. A `NaN` logit would make the whole sum `NaN`, and the mean would be `NaN` too — a loss that looks like a number but means nothing. The validation exists so that a broken row fails loudly at the loss, instead of quietly training on garbage.

**Overflow in the naive formula.** The naive computation $\log \sum_j \exp(z_j) - z_y$ overflows when any logit is large: $\exp(1000)$ raises `OverflowError` in Python, and in lower-precision arithmetic it silently becomes infinity, making the loss infinite. The max-shift in Section 4 removes the overflow exactly, with no approximation. There is no reason to use the naive formula. If you see it in a codebase, replace it.

**A denominator that counts the wrong things.** Dividing by the batch length instead of the supervised count dilutes the loss whenever any position is masked. With two supervised losses $[1, 3]$ and one padded loss of $99$, the correct mean is $(1 + 3) / 2 = 2$, while the naive mean over all three positions is $(1 + 3 + 99) / 3 \approx 34.33$.

The naive number is seventeen times larger, and it is not "more conservative" — it is the loss of a different objective, one that trains the model to predict padding. The padded loss of $99$ is not a large real loss. It is a placeholder that was never supposed to be averaged.

> **Common mistake.** Computing the loss first and masking afterwards — multiplying the per-position losses by the mask and then dividing by the batch length. The multiplication zeroes the masked losses, which looks right, but the denominator still counts the masked positions, so the loss is diluted by exactly the masked fraction. The fix is one word: divide by the supervised count, not the batch length. If your loss drops every time you add padding to a batch, this is the bug.

**The silent danger: the causal shift.** Nothing in this chapter's code checks whether the labels are shifted by one position. The function trusts that the logits at position $t$ are aligned with the label for position $t + 1$. If the caller passes unshifted labels, the loss is small — predicting a token you have just seen is easy — and the training looks successful while teaching nothing.

The loss cannot detect this. Only a check on the data pipeline can, for example by verifying that the first supervised label is the second token of the sequence, not the first. Section 6 returns to the shift, because it is the most expensive silent bug in this chapter.

<a name="chapter-section-6"></a>

## 6. The hard question: what is the gradient, and where does it go?

So far we have used the loss. Now let us derive its gradient, because the gradient is where the mask does its second job: it decides which positions receive any learning signal at all.

Start from the definition. For logits $z$ and target $y$, the loss is $\text{NLL}(z, y) = -\log p_y$, where $p_y$ is the softmax probability of the target. Writing the softmax out, $\text{NLL}(z, y) = \log \sum_j \exp(z_j) - z_y$, where the sum runs over all $V$ vocabulary items and $z_y$ is the logit of the target token. The first term depends on every logit; the second term depends only on the target logit.

Differentiate with respect to one logit $z_j$. The derivative of $\log \sum_k \exp(z_k)$ with respect to $z_j$ is $\frac{\exp(z_j)}{\sum_k \exp(z_k)}$, which is exactly the softmax probability $p_j$. The derivative of $-z_y$ with respect to $z_j$ is $-1$ when $j = y$ and $0$ otherwise. Put them together:

$$\frac{\partial \text{NLL}}{\partial z_j} = p_j - 1[j = y]$$

Here $p_j$ is the softmax probability of item $j$, $y$ is the target token, and $1[j = y]$ is the indicator that equals $1$ when $j$ is the target and $0$ otherwise. The gradient is the difference between what the model predicted and what it should have predicted. If the model assigns probability $1$ to the target, the gradient is $0$ everywhere: nothing to learn.

If it assigns probability $0.665$ to the target, the gradient at the target is $0.665 - 1 = -0.335$, pushing that logit up, and the gradient at every other item is its probability, pushing those logits down.

![Three buckets labeled with softmax probabilities 0.67, 0.24, 0.09; an amber arrow pushes the first up, small arrows push the others down, with a target star on the first](../../docs/diagrams/textbook/66-gradient-buckets.svg)
**Figure 66.3.** The gradient is p minus one-hot: the target logit (p = 0.67) is pushed up by 0.335, the others are pushed down by their probabilities.

Check it by hand on the row from Section 3. Logits $[2, 1, 0]$, target $0$: the softmax is about $[0.665, 0.245, 0.090]$, so the analytic gradient is $[-0.335, 0.245, 0.090]$. A central finite-difference check with step $h = 10^{-6}$ gives $[-0.33476, 0.24473, 0.09003]$, matching the analytic values to about $10^{-7}$. The gradient is real, it is checkable, and it is the reason the loss works: every training step moves probability from the wrong items toward the target, in proportion to how wrong the model currently is.

Now the mask. The batch loss is the mean over supervised positions, so the gradient with respect to the logits at a masked position is exactly $0$: the position contributes no term to the mean, so no derivative flows through it. That is the second half of the key idea from Section 1.

A masked position receives no gradient, which means its logits are not updated by this batch at all. But — and this is the point that trips people up — the masked position still affects the loss through attention. The logits at later supervised positions were computed by attending to the masked tokens, so the gradient flows back into the masked tokens' *representations* through the attention weights, even though the masked positions themselves have no direct loss. The mask removes the direct supervision, not the influence.

A concrete consequence: if you mask the prompt in response-only training, the prompt tokens get no direct gradient, but the model still learns to *use* the prompt, because the answer's loss depends on the prompt's representation. Masking the prompt does not mean ignoring the prompt. It means teaching the model to condition on the prompt rather than to generate it.

One more property of the gradient deserves attention, because it explains a training behavior you will see in practice. The gradient components sum to $0$: $\sum_j (p_j - 1[j = y]) = 1 - 1 = 0$, where the sum runs over all $V$ vocabulary items, $p_j$ is the softmax probability of item $j$, and $1[j = y]$ is $1$ only for the target.

The loss pushes probability around; it never creates or destroys total probability. A step that raises the target logit must lower the others, and the softmax normalization enforces that automatically.

<a name="chapter-section-7"></a>

## 7. From code to arithmetic: what the mean actually weighs

The token mean is one choice of reduction, and it is worth seeing what it weighs — because the same losses combined differently give a different objective, and the difference matters most exactly when sequences have unequal lengths.

Take two responses. Response A has one token with loss $1$. Response B has three tokens, each with loss $3$. The token mean adds all four losses and divides by four: $(1 + 3 + 3 + 3) / 4 = 2.5$. The sequence mean first averages within each response — A averages to $1$, B averages to $3$ — and then averages the two responses: $(1 + 3) / 2 = 2$.

The two numbers differ because the token mean gives the longer response three times the weight of the shorter one, while the sequence mean gives them equal weight.

| Reduction | Computation | Result |
|---|---|---|
| Token mean | $(1 + 3 + 3 + 3) / 4$ | $2.5$ |
| Sequence mean | $(1 + 3) / 2$ | $2$ |

Neither is wrong in the abstract. The token mean says every token is an equal unit of supervision: a long answer teaches three times as much as a short one, because it contains three times as many predictions. The sequence mean says every response is an equal unit of supervision: a long answer and a short answer count the same, because each is one example of the behavior you want.

The choice is a statement about what you are training, and it should be made deliberately, not inherited from a default.

In practice, the token mean is the default for language-model training, and the reason is the gradient. Under the token mean, each supervised token contributes equally to the gradient, which means the model learns as much from one token of a long answer as from one token of a short answer.

Under the sequence mean, a token in a short answer contributes three times the gradient of a token in a long answer, which means short answers dominate the update. If your data mixes one-word answers with paragraph answers, the sequence mean will spend most of its training signal on the short ones. That may be what you want — or it may be a bias you never intended.

The same weighing question appears in distributed training, and it is the place where the token mean is easiest to get wrong. If each worker computes its own mean over its own supervised tokens and the workers then average their means, the result is a mean of means — the sequence-mean problem at the scale of workers.

The correct aggregation is to sum the losses and sum the supervised counts globally, and divide once at the end. A worker with $10$ supervised tokens and a worker with $1000$ supervised tokens must not contribute equally to the final number. The [deep dive](DEEP_DIVE.md) states this as the rule for distributed training: sum losses and valid counts globally before taking the mean.

The batch loss from Section 3 is a token mean over two supervised positions, $(0.4076 + 0.6931) / 2 \approx 0.5504$. If those two positions belonged to different sequences of different lengths, a sequence mean would weigh them differently — and the training would optimize a different objective. When you read a training loss in a report, ask which mean it is. The number alone does not say.

<a name="chapter-section-8"></a>

## 8. The mathematics of the logsumexp

Everything so far has been about one batch. Now step back and derive the stable computation from the beginning, because the derivation shows where each piece comes from — and where the guarantees stop.

Start with the softmax probability of the target: $p_y = \frac{\exp(z_y)}{\sum_j \exp(z_j)}$, where $z_y$ is the target logit and the sum runs over all $V$ vocabulary items. The negative log-likelihood is $-\log p_y = \log \sum_j \exp(z_j) - z_y$. The quantity $\log \sum_j \exp(z_j)$ is called the logsumexp, written $\text{LSE}(z)$, and it is the entire numerical difficulty of this chapter in one function.

The logsumexp has a simple bound that explains both the problem and the fix. For any vector $z$ with maximum $m = \max_j z_j$, the logsumexp satisfies $m \leq \text{LSE}(z) \leq m + \log V$, where $m$ is the largest logit and $V$ is the vocabulary size. The lower bound holds because the sum contains the term $\exp(m)$, so $\sum_j \exp(z_j) \geq \exp(m)$ and the logarithm is at least $m$.

The upper bound holds because every term is at most $\exp(m)$, so the sum is at most $V \exp(m)$ and the logarithm is at most $m + \log V$. For the $[1000, 1000]$ row, $m = 1000$ and $V = 2$, so the logsumexp lies between $1000$ and $1000 + \log 2 \approx 1000.6931$ — and its exact value is $1000.6931$, because both terms are equal.

The max-shift identity turns the bound into an algorithm. For any shift $m$, $\text{LSE}(z) = m + \log \sum_j \exp(z_j - m)$, where $z_j - m$ is the shifted logit. The identity holds because factoring $\exp(m)$ out of the sum gives $\sum_j \exp(z_j) = \exp(m) \sum_j \exp(z_j - m)$, and the logarithm splits the product into a sum.

Choosing $m = \max_j z_j$ makes every shifted logit at most $0$, so every exponential is at most $1$, and the sum is at most $V$ — no overflow is possible, whatever the original logits were. The code in Section 4 is exactly this identity with $m = \max(\text{row})$.

What the identity does not do is equally important. It does not change the value: the stable computation and the naive computation are mathematically identical, and they agree to floating-point precision on any input where the naive one does not overflow. It does not fix underflow either, in the sense that very negative shifted logits exponentiate to $0$ — but that is harmless, because a term of $\exp(-1000)$ contributes nothing to the sum anyway.

And it does not make the loss meaningful when the logits are garbage: a `NaN` logit still poisons the sum, which is why the validation in Section 4 rejects non-finite logits before the arithmetic.

![A tall bar for the biggest logit with a dashed line at its top labeled max; a cloud of tiny exponentials below, and a bracket showing the logsumexp squeezed between max and max plus log V](../../docs/diagrams/textbook/66-logsumexp-bound.svg)
**Figure 66.4.** The logsumexp sits between max and max + log V; shifting by the max keeps every exponential at most 1, so nothing overflows.

The second piece of mathematics in this chapter is the cross-entropy identity, which connects this chapter to the next one. The expected NLL under a true distribution $p$ is the cross-entropy $H(p, q) = -\sum_j p_j \log q_j$, where $p_j$ is the true probability of item $j$ and $q_j$ is the model's probability.

When the true distribution is a single correct token — $p_y = 1$ and $p_j = 0$ elsewhere — the cross-entropy collapses to $-\log q_y$, which is exactly the NLL of this chapter. The NLL is cross-entropy with a one-hot truth. Lesson 67 develops the cross-entropy, the entropy, and the KL divergence in full, and it proves the identity $H(p, q) = H(p) + D_{\text{KL}}(p \| q)$, where $H(p)$ is the entropy of the true distribution and $D_{\text{KL}}(p \| q)$ is the KL divergence from $q$ to $p$. The NLL you compute here is the first term of that decomposition in disguise.

The honest summary of the mathematics is one paragraph: the loss is the negative log of the target's softmax probability, the logsumexp is the numerically delicate part, the max-shift makes it exact and overflow-free, and the gradient is the predicted distribution minus the one-hot truth. Everything else — the mask, the reduction, the shift — is bookkeeping around this core, and Section 9 lists the costs.

<a name="chapter-section-9"></a>

## 9. The cost of a full vocabulary

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the loss costs when the vocabulary is large, because the softmax sums over every item in the vocabulary at every supervised position.

The work per batch is proportional to the number of logits: batch size $B$ times sequence length $T$ times vocabulary size $V$. Each logit needs one exponential and one addition in the logsumexp, plus one subtraction for the gradient. The time cost is $O(BTV)$, where $B$ is the batch size, $T$ is the sequence length, and $V$ is the vocabulary size. The memory cost is the same order: storing the logits for the backward pass needs $BTV$ numbers.

Work it out for numbers you can feel. Take $B = 8$ sequences, $T = 1024$ tokens each, and $V = 128000$ vocabulary items. The number of logits is $8 \times 1024 \times 128000 = 1048576000$, just over one billion. At $4$ bytes per float, that is about $4.2$ gigabytes for one batch of logits — before the model, before the optimizer, before anything else.

Halving the precision to $2$ bytes still leaves about $2.1$ gigabytes. The loss is not a cheap afterthought at this scale. It is one of the largest tensors in the whole training step.

The mask does not change this cost. Masked positions still produce logits — the model computes the full distribution at every position, because attention needs the representations — and the logits still occupy memory. The mask saves loss computation and gradient at the masked positions, but it does not save the forward pass. If you want to save the forward cost, you need a different architecture, not a different mask.

Three responses to the cost are worth knowing by name. **Chunked cross-entropy** computes the loss in slices over the sequence, materializing only one slice of logits at a time, so the memory is $O(B \cdot \text{chunk} \cdot V)$ instead of $O(BTV)$. **Vocabulary pruning** at inference time restricts the softmax to a shortlist of plausible items, which is exact only if the true item is always on the shortlist.

And **fused kernels** compute the logsumexp and the gradient without ever writing the full logits to memory. None of these change the loss. They change what it costs to compute it, and they are the reason a training run with a large vocabulary can fit on the hardware at all.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-position cost, repeated across a vocabulary and a horizon, becomes a structural problem. The response is also the same in both cases: do not just try harder. Change the structure — a stable identity for the arithmetic, a chunked computation for the memory. That is what loss engineering is.

<a name="chapter-section-10"></a>

## 10. Three reductions, three objectives

Three ways of combining per-position losses sit on the same spectrum, and choosing between them is easier once you have seen the token mean working. They differ in one thing: what counts as one unit of supervision.

A **token mean** adds the losses of all supervised positions and divides by the supervised count. It is the reduction in this chapter's code. It says every token is an equal unit of supervision, and it is the default for language-model training because it gives every token an equal gradient. Its weakness is the one from Section 7: long responses dominate the update, and a batch of one long answer and many short ones spends most of its signal on the long answer.

A **sequence mean** averages within each sequence first, then averages the sequences. It says every response is an equal unit of supervision, and it is the right choice when responses are the unit you care about — for example, when you are comparing answers to the same question and a long answer should not count triple. Its weakness is the mirror image: a token in a short answer contributes more gradient than a token in a long answer, so short answers dominate the update.

A **sum** adds the losses with no division at all. It says the batch is the unit of supervision, and it is the right choice when the batch size is fixed and you want the gradient magnitude to grow with the amount of supervision. Its weakness is that the gradient scale depends on the batch size, so changing the batch size changes the effective learning rate. A sum with a varying batch size is a learning rate that nobody set.

These three compose in practice, not in code: a token mean over a fixed batch is a sum divided by a constant, and a sequence mean is a token mean with per-sequence weights. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Use the token mean unless you have a reason not to. If responses are the unit you care about, use the sequence mean and say so in the report. If you use a sum, fix the batch size or scale the learning rate with it. Never average means across workers; sum the losses and the counts globally, then divide once.

The common failure is the reverse: inheriting a reduction from a framework default without knowing which one it is, and then wondering why the loss moves when the padding changes. The loss is the objective. The reduction is part of the objective. Read it before you trust the number.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real training runs.

> **Misunderstanding 1 — "Masked positions are ignored by the model."** No. Masked positions are ignored by the *loss*. The model still reads them, attends to them, and conditions on them. A masked prompt still shapes the answer. The mask removes supervision, not influence.

> **Misunderstanding 2 — "A lower loss always means a better model."** No. A loss diluted by padding is lower without the model improving at all. Dividing by the batch length instead of the supervised count makes the loss drop every time you add padding. Check the denominator before you celebrate the number.

> **Misunderstanding 3 — "The naive logsumexp is fine for small logits."** No. It is fine until it is not, and the failure is an overflow that crashes the run or an infinity that silently poisons the loss. The max-shift costs one line and is exact. There is no input on which the naive version is better.

> **Misunderstanding 4 — "The mask and the causal shift are the same thing."** No. The mask says which positions are supervised. The shift says which token each position predicts. You can shift without masking, and you can mask without shifting, and each mistake produces a different wrong objective. Check both, separately.

> **Misunderstanding 5 — "Perplexity measures how good the model is."** No. Perplexity measures how uncertain the model is about the supervised tokens, in units of effective choices. A perplexity of $2.0$ on a two-way choice is the model guessing. A low perplexity on the wrong tokens — the prompt, the padding — is not evidence of anything except a wrong denominator.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a loss by hand before trusting code.

### Q1 · Beginner: count the supervised positions

**Question.** A batch has logits for $5$ positions, labels $[3, 0, 2, 1, 4]$, and mask $[\text{True}, \text{True}, \text{False}, \text{True}, \text{False}]$. How many positions are supervised, and what is the denominator of the mean? If the three supervised losses are $0.5$, $1.5$, and $2.0$, what is the batch loss?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The mask has three `True` entries, at positions $0$, $1$, and $3$. The denominator is the supervised count, $3$, not the batch length $5$. The batch loss is the mean of the three supervised losses: $(0.5 + 1.5 + 2.0) / 3 = 4.0 / 3 \approx 1.3333$. The two masked positions contribute nothing, and their labels $2$ and $4$ are never examined.

**Answer.** Three supervised positions; denominator $3$; batch loss about $1.3333$.

**What this teaches.** The denominator is the supervised count. If you divided by $5$, the answer would be $0.8$, a smaller number that means nothing. Whenever a loss looks surprisingly good, count the denominator first.

</details>

### Q2 · Calculation: compute the loss by hand

**Question.** Logits $[2, 1, 0]$, target $0$. Compute the softmax probabilities, the loss, and the perplexity. Here the logits are $z = [2, 1, 0]$, the target is $y = 0$, and $\log$ is the natural logarithm.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The exponentials are about $7.389$, $2.718$, and $1$, summing to about $11.107$. The probabilities are about $0.665$, $0.245$, and $0.090$. The loss is $-\log(0.665) \approx 0.4076$, or by logsumexp, $\log(11.107) - 2 \approx 2.4076 - 2 = 0.4076$. The perplexity is $\exp(0.4076) \approx 1.503$.

**Answer.** Probabilities about $[0.665, 0.245, 0.090]$; loss about $0.4076$; perplexity about $1.503$.

**What this teaches.** The loss is the negative log of one number: the target's probability. Everything else in the computation — the exponentials, the sum, the shift — exists to produce that one number stably. If you can compute it by hand for three logits, you can read any cross-entropy implementation.

</details>

### Q3 · Coding: implement and test the loss

**Question.** Implement `nll(logits, labels, mask)` and add tests for the stability case, the empty-supervision case, and one invalid input of your own.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): check the lengths, skip masked rows before validation, validate supervised rows, compute the max-shifted logsumexp, raise on empty supervision, and divide by the supervised count. The tests in [test_lab.py](test_lab.py) check the stability case — `nll([[1000, 1000], []], [1, -100], [True, False])` must equal $\log 2$ — and the empty case — `nll([[1]], [-100], [False])` must raise `ValueError`. Add a length-mismatch test of your own:

```python
def test_length_mismatch(self):
    with self.assertRaises(ValueError):
        nll([[0, 0]], [0, 1], [True])
```

**What this teaches.** The guard clauses are part of the contract, not decoration. A test that only checks correct values cannot catch an implementation that silently truncates a mismatched batch or returns $0$ for an empty one. Negative tests — tests that something *must* fail — are how you prove the guards work.

</details>

### Q4 · Intermediate: verify the gradient by finite differences

**Question.** For logits $[2, 1, 0]$ and target $0$, compute the analytic gradient from Section 6 and check it against a central finite difference with step $h = 10^{-6}$. Here $h$ is the small step used to probe the slope.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The softmax is about $[0.665, 0.245, 0.090]$, so the analytic gradient is $p_j - 1[j = 0]$, which is $[-0.335, 0.245, 0.090]$. The finite-difference check evaluates the loss a hair above and a hair below each logit and divides by $2h$. It gives $[-0.33476, 0.24473, 0.09003]$, matching the analytic values to about $10^{-7}$. The agreement is the evidence that the derivation in Section 6 is right and that the implementation computes the loss it claims to compute.

**Answer.** Analytic gradient about $[-0.335, 0.245, 0.090]$; finite-difference gradient about $[-0.33476, 0.24473, 0.09003]$; they agree to about $10^{-7}$.

**What this teaches.** A gradient you cannot verify by finite differences is a gradient you should not trust. The check costs three extra loss evaluations and catches sign errors, off-by-one shifts, and wrong denominators — the three most common bugs in a loss implementation.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that response-only masking actually helps, rather than merely changing the numbers?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a small instruction dataset with prompts and answers of unequal length. Train two runs that differ only in the mask: one with response-only masking, one with loss over every token. Use the same model, the same data order, the same number of steps, and the same seed.

After training, evaluate both on held-out prompts by generating answers and scoring them with an independent judge — human ratings or a fixed rubric — not by comparing training losses, because the two runs optimize different objectives and their losses are not comparable. Also record the supervised token count per batch for each run, and the loss on answer tokens only, computed identically for both runs.

The response-only run should produce better answers on the held-out set. If it does not, say so in the report rather than assuming the textbook is right.

**Limits.** A small instruction dataset establishes mechanism behavior, not production performance. It has short prompts, clean formatting, no distribution shift across batches, and no human preference signal. A real training run has all four, and any of them can dominate the effect of the mask. State these limits in the report, alongside the results, and do not present toy numbers as evidence about LLM training.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

The loss for one supervised position is the negative log of the target's softmax probability, $\text{NLL}(z, y) = -\log p_y$, and the batch loss is the mean over supervised positions only, with the denominator equal to the supervised count. The mask decides what the model is taught, not what it sees: masked positions contribute no loss and receive no direct gradient, but they still condition everything after them through attention.

The logsumexp is computed with a max-shift, $\text{LSE}(z) = m + \log \sum_j \exp(z_j - m)$, which is exact and overflow-free, and the gradient is the predicted distribution minus the one-hot truth, $p_j - 1[j = y]$. The token mean and the sequence mean weigh long and short responses differently, and the choice between them is a statement about what counts as one unit of supervision.

And the loss is one component of training, not the whole trainer — the data pipeline, the causal shift, the optimizer, and the evaluation sit around it, and the loss cannot detect a mistake in any of them.

**Self-check.** Can you compute the masked mean loss for a three-row batch without looking at the table? Can you derive the gradient $p_j - 1[j = y]$ from the logsumexp, including why the components sum to $0$? Can you explain why a batch with every position masked must raise an error rather than return $0$, and what would go wrong in distributed training if workers averaged their means?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 66-masked-nll --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into cross-entropy reduction, masking, and gradients. Lesson 67 turns the single-token loss into the full information-theoretic picture: entropy, cross-entropy, and KL divergence.
