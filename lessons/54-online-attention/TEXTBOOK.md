# Online attention: a weighted average that never overflows

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 01–05, 18 (sampling), and basic linear algebra — vectors, dot products, and what a weighted average is

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-10)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a streaming attention routine that cannot overflow, and a worked example you computed by hand. Second pass: Sections 5–8, then run the research experiment in [research.py](research.py) and change one variable at a time.

The block merge in Section 5 is the idea that real GPU attention kernels are built on, so read it after the single-stream recurrence feels obvious. The mathematics in Sections 4 and 5 is the reason the code looks the way it does. Read them in that order and the formulas will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A weighted average that explodes](#chapter-section-1)
- [2. Subtracting the maximum changes nothing](#chapter-section-2)
- [3. One complete example, by hand](#chapter-section-3)
- [4. The online recurrence: repair, don't restart](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Blocks: the same state, merged](#chapter-section-5)
- [6. The experiment: block size changes nothing (and that is the point)](#chapter-section-6)
- [7. Everything that can go wrong](#chapter-section-7)
- [8. Why GPUs care: the memory wall](#chapter-section-8)
- [9. Five misunderstandings](#chapter-section-9)

**Practice and mastery**

- [10. Worked exercises with full solutions](#chapter-section-10)
- [11. Summary and next step](#chapter-section-11)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A weighted average that explodes

If two attention blocks each return an average, can you average those two values for the global output?

![Three-panel example: Short block — One value: 0 — Equal scores give this block weight 1 / Long block — Three values: 4 each — Equal scores give this block weight 3 / Merge sums before dividing — Output: 12 / 4 = 3 — Averaging block outputs would give 2](../../docs/diagrams/textbook/54-mobile-example.svg)
**Figure 54.1.** Averaging block outputs would give 2.

Imagine you are grading essays. Three readers score the same essay, and you trust them differently, so you take a weighted average of their scores. The weights must add up to one, and a reader you trust twice as much should count twice as much. That is all attention is, at its core: a weighted average where the weights come from scores.

In a transformer, one query looks at many keys, produces one score per key, turns the scores into weights, and averages the values with those weights. The formula for the output is:

$$o = \sum_i w_i v_i$$

Here $o$ is the output vector, $i$ indexes the items being attended to, $w_i$ is the weight of item $i$ (a number between 0 and 1, with all weights summing to 1), and $v_i$ is the value vector of item $i$ (the information that item contributes). The weights come from the scores through softmax:

$$w_i = \frac{\exp(s_i)}{\sum_j \exp(s_j)}$$

Here $s_i$ is the score of item $i$ (a real number measuring how relevant item $i$ is to the query), $j$ is a second index that runs over the same items as $i$ (it appears in the denominator so the weights sum to 1), and $\exp$ is the exponential function. The score itself is usually a scaled dot product between a query vector and a key vector:

$$s_i = \frac{q \cdot k_i}{\sqrt{d}}$$

Here $q$ is the query vector (what you are looking for), $k_i$ is the key vector of item $i$ (what item $i$ offers), $q \cdot k_i$ is their dot product (large when the query and the key point in the same direction), $d$ is the dimension of the vectors (the number of entries in $q$ and $k_i$), and $\sqrt{d}$ is a scale factor that keeps the dot product from growing with dimension. None of this is the hard part. The hard part is what happens when you actually compute $\exp(s_i)$.

Suppose two scores are $s_1 = 1000$ and $s_2 = 999$. These are not exotic numbers. Raw dot products in a real model routinely reach the hundreds, and logits of 1000 are entirely possible. Now compute $\exp(1000)$. In Python, `math.exp(1000)` does not return a large number. It raises `OverflowError: math range error`, because the largest finite 64-bit float is about $1.8 \times 10^{308}$, and $\exp(x)$ exceeds it once $x$ passes about $709.78$.

In NumPy the same computation silently returns `inf`, and then `inf / inf` gives `nan`. Either way, the weighted average is destroyed before it begins.

> **Key idea.** The scores are fine. The exponentials are the problem. Softmax only cares about the *differences* between scores, never about their absolute size, so any computation that feeds raw scores into $\exp$ is doing unnecessary and dangerous work.

That sentence is the whole chapter. Everything after it is the engineering of computing exactly the same weighted average without ever evaluating an exponential of a large number.

<a name="chapter-section-2"></a>

## 2. Subtracting the maximum changes nothing

The fix is one line of algebra, and it is worth doing slowly, because the same trick returns in every section of this chapter.

Start from the definition of the weight:

$$w_i = \frac{\exp(s_i)}{\sum_j \exp(s_j)}$$

Here $s_i$ is the score of item $i$, $s_j$ runs over all scores in the denominator, and $\exp$ is the exponential function. Let $m$ be the largest score:

$$m = \max_j s_j$$

Here $m$ is the maximum score (a single number, the largest of all the $s_j$), and $j$ indexes all the items. Now multiply the numerator and the denominator by the same factor, $\exp(-m)$:

$$w_i = \frac{\exp(s_i) \exp(-m)}{\sum_j \exp(s_j) \exp(-m)} = \frac{\exp(s_i - m)}{\sum_j \exp(s_j - m)}$$

Here $s_i - m$ is the score of item $i$ measured relative to the maximum, and $s_j - m$ is the same shift applied to every score in the denominator. The equality holds because $\exp(a)\exp(b) = \exp(a + b)$, and because multiplying the top and bottom of a fraction by the same nonzero number does not change the fraction. The weights are *exactly* the same as before. Nothing was approximated.

But the computation is now safe. Since $m$ is the maximum, every $s_j - m$ is less than or equal to zero, so every $\exp(s_j - m)$ lies between 0 and 1. The largest exponent is exactly 0, giving $\exp(0) = 1$. No overflow is possible, no matter how large the scores are.

The smallest exponent can underflow to 0 — in 64-bit floats, $\exp(-746)$ is exactly $0.0$ — but that is harmless: a weight that small contributes nothing to the average anyway. Overflow destroys the answer; underflow only discards a negligible term.

### shifted softmax

The shifted softmax computes weights as $\exp(s_i - m) / \sum_j \exp(s_j - m)$, where $m = \max_j s_j$ is the maximum score. It equals the ordinary softmax exactly, and every exponential it evaluates has an argument at most 0.

There is one catch, and it is the reason this chapter exists. The trick needs $m$, the maximum over *all* scores, before you can compute *any* weight. If the scores arrive one at a time — streaming from disk, or in blocks from GPU memory — you do not know the maximum until the last score arrives.

Waiting for all of them means storing all of them, which is exactly the memory cost the trick was supposed to avoid. The next section solves that: keep a running maximum, and repair the sums every time it changes.

![Three steps: find block maximum, rescale sums, merge and divide](../../docs/diagrams/textbook/54-concept.svg)

**Figure 54.2.** Find the block maximum, rescale the old sums onto the new scale, then merge and divide. Each step keeps every exponential argument at most zero.

<a name="chapter-section-3"></a>

## 3. One complete example, by hand

Before any code, compute one example with pencil and paper. Scores $[1000, 999]$, scalar values $[2, 4]$. The naive route dies immediately: $\exp(1000)$ overflows. The shifted route works.

**Step 1 — find the maximum.** $m = \max(1000, 999) = 1000$. Here $m$ is the maximum score, and 1000 and 999 are the two scores $s_1$ and $s_2$.

**Step 2 — shift and exponentiate.** The shifted scores are $s_1 - m = 0$ and $s_2 - m = -1$. Their exponentials are $\exp(0) = 1$ and $\exp(-1) \approx 0.3679$. Here $0.3679$ is $e^{-1}$, the value of $\exp(-1)$ rounded to four decimal places.

**Step 3 — normalize.** The denominator is the sum of the shifted exponentials:

$$z = \exp(0) + \exp(-1) = 1 + 0.3679 = 1.3679$$

Here $z$ is the normalizer (the denominator of the softmax, sometimes called the partition function), $1$ is $\exp(0)$, and $0.3679$ is $\exp(-1)$. The weights are:

$$w_1 = \frac{1}{1.3679} \approx 0.7311, \qquad w_2 = \frac{0.3679}{1.3679} \approx 0.2689$$

Here $w_1$ and $w_2$ are the normalized weights of the two items, $1$ and $0.3679$ are the unnormalized shifted exponentials, and $1.3679$ is the normalizer $z$. They sum to 1, as weights must: $0.7311 + 0.2689 = 1.0000$.

**Step 4 — average.** The output is the weighted average of the values $v_1 = 2$ and $v_2 = 4$:

$$o = w_1 v_1 + w_2 v_2 = 0.7311 \times 2 + 0.2689 \times 4 \approx 2.5379$$

Here $o$ is the output (the attention result), $w_1$ and $w_2$ are the weights from Step 3, and $v_1 = 2$ and $v_2 = 4$ are the values. The exact value, computed by [research.py](research.py), is $2.5378828427399904$. Notice the answer is closer to 2 than to 4, because the first item has the higher score and therefore the larger weight. That is the whole meaning of attention in one number.

![Three steps: scores 1000 and 999, shifted to 0 and -1, output about 2.538](../../docs/diagrams/textbook/54-worked.svg)

**Figure 54.3.** Scores 1000 and 999, shifted to 0 and $-1$, with weights 1 and $\exp(-1)$, produce output $2.538$.

Now the twist that motivates the rest of the chapter. Suppose a third score arrives, $s_3 = 1001$, with value $v_3 = 3$. The maximum changes from 1000 to 1001. Every shifted exponential computed so far is now on the wrong scale: they were shifted by 1000, but the correct shift is 1001. Do you throw them away and start over? No. You rescale them, and rescaling is cheap. That is Section 4.

![Score bars with a new tallest bar 1001 striding in, a big arrow squashing the old bars, and a fresh block dropping on top](../../docs/diagrams/textbook/54-new-max.svg)

**Figure 54.4.** A new tallest score, 1001, arrives: the old sums are rescaled down instead of recomputed, and a fresh block drops on top.

<a name="chapter-section-4"></a>

## 4. The online recurrence: repair, don't restart

The streaming algorithm keeps three pieces of state and updates them one item at a time. The state is $(m, z, u)$:

- $m$ is the running maximum: the largest score seen so far.
- $z$ is the running sum: the sum of $\exp(s - m)$ over all scores seen so far, where $m$ is the *current* running maximum.
- $u$ is the running numerator: the sum of $\exp(s - m) v$ over all scores seen so far, using the same current $m$. When values are vectors, $u$ is a vector of the same dimension; when values are scalars, $u$ is a number.

At any moment, the correct answer for the items seen so far is $u / z$. Here $u$ is the running numerator defined above, and $z$ is the running sum defined above. The algorithm's job is to keep that ratio correct after every new item, without ever recomputing from scratch.

A new item $(s, v)$ arrives, where $s$ is its score and $v$ is its value. First compute the new running maximum:

$$m' = \max(m, s)$$

Here $m'$ is the updated running maximum, $m$ is the old running maximum, and $s$ is the new score. Then rescale the old state onto the new maximum's scale, and add the new item's contribution:

$$z' = z \exp(m - m') + \exp(s - m')$$

Here $z'$ is the updated running sum, $z$ is the old running sum, $\exp(m - m')$ is the rescale factor applied to all previously accumulated terms, and $\exp(s - m')$ is the new item's own shifted exponential. The numerator updates the same way, with the value attached:

$$u' = u \exp(m - m') + \exp(s - m') v$$

Here $u'$ is the updated running numerator, $u$ is the old running numerator, $\exp(m - m')$ is the same rescale factor, $\exp(s - m')$ is the new item's shifted exponential, and $v$ is the new item's value. Finally set $m$ to $m'$ and continue.

Why does this work? Look at the rescale factor $\exp(m - m')$. Since $m' = \max(m, s)$, we always have $m \le m'$, so $m - m' \le 0$ and $\exp(m - m') \le 1$. Two cases:

- **The new score is not a new maximum** ($s \le m$, so $m' = m$). Then $\exp(m - m') = \exp(0) = 1$: the old sums are untouched, and the new term $\exp(s - m)$ is simply added. Nothing needs repair.
- **The new score is a new maximum** ($s > m$, so $m' = s$). Then $\exp(m - m') = \exp(m - s) < 1$: every old term is multiplied by exactly the factor that converts it from the old shift to the new shift, because $\exp(s_{\text{old}} - m) \times \exp(m - s) = \exp(s_{\text{old}} - s)$. The new term is $\exp(s - s) = \exp(0) = 1$.

Every exponential the recurrence ever evaluates has an argument at most 0, so overflow is impossible at every step, not just at the end. And the state is tiny: $m$ is one number, $z$ is one number, and $u$ has the dimension of a value vector. If values have dimension $d$, the state costs $O(d)$ memory, where $d$ is the value dimension — independent of how many scores have streamed past.

The naive approach of storing all scores and all weights costs $O(n)$ memory, where $n$ is the number of scores, and for full attention the score matrix itself costs $O(n^2)$.

> **Key idea.** The rescale factor $\exp(m - m')$ is a change of units, not a fudge factor. Old terms were measured relative to the old maximum; multiplying by $\exp(m - m')$ re-expresses them relative to the new one. The ratio $u / z$ is invariant under the change, which is why the answer stays exact.

Trace it on the example from Section 3. Start with $m = -\infty$, $z = 0$, $u = 0$.

- Item $(1000, 2)$: $m' = 1000$. The rescale factor is $\exp(-\infty - 1000) = 0$, so the old (empty) sums vanish. $z' = 0 + \exp(0) = 1$. $u' = 0 + \exp(0) \times 2 = 2$. State: $(1000, 1, 2)$. Output so far: $2 / 1 = 2$.
- Item $(999, 4)$: $m' = \max(1000, 999) = 1000$. The rescale factor is $\exp(0) = 1$. $z' = 1 + \exp(-1) = 1.3679$. $u' = 2 + \exp(-1) \times 4 = 2 + 1.4715 = 3.4715$. State: $(1000, 1.3679, 3.4715)$. Output: $3.4715 / 1.3679 = 2.5379$. This matches Section 3 exactly.
- Item $(1001, 3)$: $m' = 1001$. The rescale factor is $\exp(1000 - 1001) = \exp(-1) \approx 0.3679$. $z' = 1.3679 \times 0.3679 + \exp(0) = 0.5032 + 1 = 1.5032$. $u' = 3.4715 \times 0.3679 + 1 \times 3 = 1.2771 + 3 = 4.2771$. Output: $4.2771 / 1.5032 \approx 2.8453$.

That last number is independently confirmed: the test suite in [test_lab.py](test_lab.py) computes the same three items with a direct stable softmax and expects $[2.8453021021155824, 4.81138458830817]$ for the two-component vector case. The streaming recurrence and the direct computation agree.

### The code, line by line

Here is the reference implementation from [solution.py](solution.py). It is the recurrence above, plus the validation that makes it a contract rather than a sketch:

```python
def attention(pairs):
    import math
    m=float("-inf");z=0.;u=None
    for s,v in pairs:
        v=list(v)
        if not math.isfinite(s) or not v or not all(math.isfinite(x) for x in v):
            raise ValueError("invalid score or value")
        if u is None:u=[0.]*len(v)
        if len(v)!=len(u):raise ValueError("dimension mismatch")
        nxt=max(m,s)
        a=math.exp(m-nxt);b=math.exp(s-nxt)
        z=a*z+b
        u=[a*x+b*y for x,y in zip(u,v)]
        m=nxt
    if u is None:raise ValueError("empty input")
    return [x/z for x in u]
```

Walk through it against the mathematics. `m=float("-inf")` starts the running maximum below every possible score, so the first item always becomes the new maximum. `z=0.` and `u=None` start the sums empty; `u` is created on the first item, once the value dimension is known. The validation rejects a non-finite score (`nan` or `inf`), an empty value, or a non-finite value entry — because a single `nan` would poison the running sums silently, and this code refuses to produce a silent `nan` output.

The dimension check rejects a value whose length differs from the first item's: $u$ is a vector of fixed dimension $d$, and adding a vector of a different length has no meaning.

Then the recurrence itself: `nxt=max(m,s)` is $m'$, `a=math.exp(m-nxt)` is the rescale factor $\exp(m - m')$, and `b=math.exp(s-nxt)` is the new item's shifted exponential $\exp(s - m')$. The updates `z=a*z+b` and `u=[a*x+b*y ...]` are exactly the formulas for $z'$ and $u'$. On the first item, $m = -\infty$, so $a = \exp(-\infty) = 0$ and $b = \exp(0) = 1$: the empty old state contributes nothing, and the first item initializes the sums.

Finally, `if u is None` catches the empty input — there is no weighted average of zero items — and `return [x/z for x in u]` divides the numerator by the normalizer, component by component.

Notice what the code does *not* do. It never stores the scores. It never stores the weights. At the end it holds $m$, $z$, and one vector $u$ — that is the entire memory footprint, regardless of how many items streamed through. And it never evaluates an exponential of a positive number: both `a` and `b` have arguments at most 0, because `nxt` is the maximum of `m` and `s`.

Try it with a toy input before running the tests:

```python
attention([(1000, [2]), (1000, [4])])   # [3.0]
attention([(1000, [2]), (999, [4])])    # [2.5378828427399904]
```

The first case is a useful sanity check: equal scores mean equal weights, so the answer is the plain average $(2 + 4) / 2 = 3$. The second case is the worked example from Section 3. Run the lab with `python scripts/check.py 54-online-attention --exercise`.

<a name="chapter-section-5"></a>

## 5. Blocks: the same state, merged

Streaming one item at a time is correct, but real hardware does not work one item at a time. A GPU processes blocks: it loads a tile of scores and values into fast on-chip memory, reduces them, and moves on. The question is whether the block computation can reuse the same state, and the answer is yes — because the state $(m, z, u)$ of a block merges with the state of another block by exactly the same rescale logic.

For a block $A$, define its state as $(m_A, z_A, u_A)$:

- $m_A = \max_{i \in A} s_i$ is the maximum score inside block $A$.
- $z_A = \sum_{i \in A} \exp(s_i - m_A)$ is the block's running sum, shifted by the block's own maximum.
- $u_A = \sum_{i \in A} \exp(s_i - m_A) v_i$ is the block's running numerator, shifted the same way, where $v_i$ is the value of item $i$.

Here $A$ denotes one block (a contiguous group of items), $i \in A$ means item $i$ belongs to block $A$, and $s_i$ and $v_i$ are that item's score and value. A block's state is self-contained: it is everything you need to know about the block, and it costs $O(d)$ memory, where $d$ is the value dimension — the same size as the streaming state, no matter how many items the block holds.

Now take two blocks $A$ and $B$ with states $(m_A, z_A, u_A)$ and $(m_B, z_B, u_B)$. Their merged state is:

$$m' = \max(m_A, m_B)$$

Here $m'$ is the merged maximum, $m_A$ is block $A$'s maximum, and $m_B$ is block $B$'s maximum. The sums merge by rescaling each block onto the merged maximum's scale:

$$z' = z_A \exp(m_A - m') + z_B \exp(m_B - m')$$

Here $z'$ is the merged running sum, $z_A$ and $z_B$ are the blocks' running sums, and $\exp(m_A - m')$ and $\exp(m_B - m')$ are the rescale factors that convert each block's sums from its own maximum to the merged maximum. The numerator merges identically:

$$u' = u_A \exp(m_A - m') + u_B \exp(m_B - m')$$

Here $u'$ is the merged running numerator, $u_A$ and $u_B$ are the blocks' running numerators, and the two exponentials are the same rescale factors as in the $z'$ formula. The merged output is $u' / z'$, where $u'$ is the merged numerator and $z'$ is the merged sum.

This is the same idea as Section 4, applied to a whole block instead of a single item. The proof is one line of algebra per block: $\exp(s_i - m_A) \times \exp(m_A - m') = \exp(s_i - m')$, so every term in block $A$ is re-expressed relative to $m'$, and likewise for $B$. The merged state is exactly the state you would have computed by streaming all of $A$'s and $B$'s items one by one. No approximation is involved.

Work it on the two-item example. Block $A$ holds $(1000, 2)$ and block $B$ holds $(999, 4)$. Block $A$'s state is $(m_A, z_A, u_A) = (1000, 1, 2)$: its maximum is 1000, its sum is $\exp(0) = 1$, its numerator is $\exp(0) \times 2 = 2$. Block $B$'s state is $(m_B, z_B, u_B) = (999, 1, 4)$.

Merge: $m' = \max(1000, 999) = 1000$. The rescale factors are $\exp(1000 - 1000) = 1$ and $\exp(999 - 1000) = \exp(-1) \approx 0.3679$. So $z' = 1 \times 1 + 1 \times 0.3679 = 1.3679$ and $u' = 2 \times 1 + 4 \times 0.3679 = 3.4715$. Output: $3.4715 / 1.3679 = 2.5379$ — the same answer as streaming, and the same answer as the direct computation.

### Merge order does not matter (in exact arithmetic)

Merging is associative: merging $A$ and $B$ first and then $C$ gives the same state as merging $B$ and $C$ first and then $A$. In symbols, for blocks $A$, $B$, and $C$:

$$\text{merge}(\text{merge}(A, B), C) = \text{merge}(A, \text{merge}(B, C))$$

Here $\text{merge}$ is the block-merge operation defined above, and $A$, $B$, $C$ are three blocks. The equality is exact in real-number arithmetic, because both sides re-express every term relative to the same global maximum $\max(m_A, m_B, m_C)$. This matters because it licenses parallelism: blocks can be reduced in any order — sequentially, in reverse, or as a balanced tree across many GPU cores — and the mathematics guarantees the same result.

Floating point is the caveat. In exact arithmetic the order is irrelevant; in 64-bit floats, addition is not associative, so different merge orders can differ in the last few bits. The research code checks this directly: it merges three single-item blocks in both orders and requires the outputs to agree to within $10^{-12}$. That tolerance is a statement about roundoff, not about the mathematics — the mathematics is exact, and the experiment measures how far the floating-point implementation drifts from it.

> **Common mistake.** Concluding from a $10^{-16}$ difference between two merge orders that one of them is wrong. Both are right. Floating-point addition rounds after every operation, so the order of additions changes which roundings happen. A difference at the sixteenth decimal place is the expected signature of roundoff, not a bug. What would be a bug is a difference at the third decimal place.

![Two roads into one pot labelled (m, z, u): A to B to C in a line, and A and B joined first then merged with C](../../docs/diagrams/textbook/54-any-order.svg)

**Figure 54.5.** Two merge orders, one pot (m, z, u): A → B → C in a line, or A and B joined first and then merged with C.

<a name="chapter-section-6"></a>

## 6. The experiment: block size changes nothing (and that is the point)

The research code in [research.py](research.py) tests the claim that block size is irrelevant to the answer. It generates 1024 random pairs — scores uniform in $[-1000, 1000]$, values uniform in $[-10, 10]$, with seed 42 — computes a reference answer from the full block state, then recomputes it tiled with block sizes 1, 4, 16, 64, 256, and 1024.

The reference value is $0.8747722464184059$. Here 1024 is the number of random pairs, $[-1000, 1000]$ is the range the scores are drawn from, $[-10, 10]$ is the range the values are drawn from, 42 is the random seed (so the experiment is reproducible), and $0.8747722464184059$ is the reference output computed from the whole set at once.

Run it yourself from the repository root:

```bash
python lessons/54-online-attention/research.py
```

The output reports the absolute error of each tiled computation against the reference:

| Block size | Absolute error |
|---:|---:|
| 1 | 0.0 |
| 4 | 0.0 |
| 16 | 0.0 |
| 64 | 0.0 |
| 256 | $1.11 \times 10^{-16}$ |
| 1024 | 0.0 |

The largest error anywhere is $1.11 \times 10^{-16}$, which is one unit in the last place of a 64-bit float near 1 — pure roundoff. The verification in `verify()` requires every error to be below $10^{-10}$, and the experiment passes with six orders of magnitude to spare. Block size 1 is the pure streaming recurrence from Section 4; block size 1024 is a single block holding everything. They agree, which is the empirical version of the associativity proof in Section 5.

![Normalized softmax weights for the two-token example: 0.731 and 0.269](../../docs/diagrams/textbook/54-quantitative.svg)

**Figure 54.6.** Normalized weights for the worked example: $0.731$ and $0.269$. Analytic two-token weights, not GPU speed or memory measurements.

Read the figure carefully: it shows the *weights*, not a speedup. The two bars are $w_1 \approx 0.731$ and $w_2 \approx 0.269$, the normalized weights from Section 3. The experiment's claim is about correctness — tiled attention equals dense attention — and nothing in this chapter measures GPU speed. A bar chart of weights is not a benchmark, and the caption says so explicitly.

The same `verify()` also checks the worked example from Section 3: `tiled([(1000, 2), (999, 4)], 1)` must equal $2.53788284273999$ to within $10^{-10}$. The actual computed value is $2.5378828427399904$. Every number in this chapter that can be checked by running code has been checked by running code.

<a name="chapter-section-7"></a>

## 7. Everything that can go wrong

The recurrence is exact, but its contract has edges. The code in [solution.py](solution.py) and the tests in [test_lab.py](test_lab.py) pin down each one.

**Empty input.** There is no weighted average of zero items, and the code raises `ValueError("empty input")` rather than returning a division by zero or an empty list. The test asserts this: `attention([])` must raise `ValueError`.

**Non-finite scores or values.** A `nan` or `inf` score would make the running maximum meaningless and poison every later term, so the code rejects it up front with `ValueError("invalid score or value")`. This is a deliberate choice: fail loudly at the input, rather than return a silent `nan` that a downstream system might treat as a real answer.

**Dimension mismatch.** Values are vectors of dimension $d$, and $u$ accumulates them component by component. If the second item's value has a different length from the first's, the code raises `ValueError("dimension mismatch")`. There is no sensible way to average vectors of different lengths, and guessing — truncating, padding with zeros — would silently change the answer.

**All-masked rows.** In real attention, some positions are masked out (padding tokens, future tokens under a causal mask). The standard trick is to set masked scores to $-\infty$, so their exponentials are zero. But if *every* score in a row is masked, the running maximum stays $-\infty$, the running sum stays 0, and the final division is $0 / 0$.

The teaching code does not handle this case, because it never sees a masked score: it raises on non-finite inputs. A production implementation must define an explicit policy for all-masked rows — return a zero vector, return a uniform average, or raise a specific error — and the policy must be a decision, not an accident of `inf - inf` arithmetic.

**Extreme score gaps.** If one score exceeds the others by more than about 745, the smaller terms underflow to exactly 0.0 when shifted. That is correct behavior, not a bug: their true weights are below $10^{-323}$, far too small to affect the average in 64-bit arithmetic. What underflow must never do is touch the *largest* term, and it cannot: the largest term is always shifted to exactly 0, giving $\exp(0) = 1$.

**Precision.** Everything above is stated for 64-bit floats. In 16-bit floats (fp16), $\exp(x)$ overflows above about $x = 11$, and the running sums lose precision much faster. The recurrence's algebra is unchanged in lower precision, but the error tolerances are not: an error of $10^{-16}$ in float64 becomes an error of order $10^{-3}$ in fp16, and the merge-order differences from Section 5 grow accordingly.

Real kernels handle this with fp32 accumulators for $z$ and $u$ even when the inputs are fp16. That is a hardware detail, but it is the same principle as this chapter: keep the accumulation in a precision that can hold it.

<a name="chapter-section-8"></a>

## 8. Why GPUs care: the memory wall

So far this chapter has been about correctness — computing the same answer without overflowing. The reason the technique matters in practice is memory, and the reason is a simple count.

Standard attention materializes the score matrix. For a sequence of length $n$, where $n$ is the number of tokens, there are $n$ queries and $n$ keys, so the matrix has $n^2$ entries. At $n = 8192$, that is about 67 million scores; at 16-bit precision that is 134 MB for a single attention head, written to GPU memory and read back, for every layer, for every sequence in the batch. The arithmetic is not the bottleneck. Moving those numbers is.

FlashAttention (Dao et al., 2022) applies the block merge from Section 5 to avoid materializing the matrix at all. It tiles the queries and keys into blocks small enough to fit in the GPU's fast on-chip SRAM, computes each block's $(m, z, u)$ state there, merges the states with the rescale rule, and writes out only the final outputs — $O(n)$ numbers, where $n$ is the sequence length — instead of the $O(n^2)$ score matrix, where $n^2$ is the number of query-key pairs.

The mathematical content is exactly this chapter's recurrence. The engineering content — SRAM tile sizes, IO-aware scheduling, the backward pass — is beyond it, and this chapter does not pretend otherwise.

Two warnings keep the connection honest. First, the code in this chapter is a CPU teaching recurrence in pure Python. It demonstrates the mathematics; it measures nothing about GPU speed. Do not infer hardware performance from a Python loop's operation count — that requires a real kernel, warm-up runs, synchronized timing, and measured memory.

Second, the $O(d)$ state claim is about the *attention* state. A full transformer still stores keys and values for the whole sequence — $O(n)$ vectors — for later layers and for generation. Online softmax removes the $O(n^2)$ score matrix, not all $O(n)$ storage.

> **Key idea.** The score matrix was never part of the answer. It was an intermediate that the naive algorithm happened to materialize. Online softmax shows the answer needs only $O(d)$ running state, and tiled attention shows the computation needs only $O(d)$ state per block. The matrix was scaffolding, and scaffolding can be removed once the structure stands on its own.

<a name="chapter-section-9"></a>

## 9. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real debugging time.

> **Misunderstanding 1 — "Subtracting the maximum is an approximation."** No. It is exact. Multiplying the numerator and denominator of a fraction by the same nonzero factor $\exp(-m)$ changes neither the fraction nor, in exact arithmetic, the result. The shifted softmax equals the ordinary softmax to the last bit of the mathematics; only floating-point rounding can separate them, and by far less than $10^{-10}$ in the experiments here.

> **Misunderstanding 2 — "Online softmax changes the attention output."** No. The recurrence maintains the invariant that $u / z$ equals the exact softmax-weighted average of everything seen so far, after every item. The research experiment confirms it: block sizes from 1 to 1024 all reproduce the reference to within $1.11 \times 10^{-16}$. What changes is the memory footprint and the order of operations, not the result.

> **Misunderstanding 3 — "A tiny error between merge orders means one order is wrong."** No. Both orders are correct. Floating-point addition rounds, and the rounding depends on the order of the additions. A difference of $10^{-16}$ is roundoff; a difference of $10^{-3}$ would be a bug. Learn to tell them apart by magnitude, not by the mere fact that a difference exists.

> **Misunderstanding 4 — "Underflow to zero is as dangerous as overflow."** No. Overflow produces `inf` and then `nan`, which destroys the answer. Underflow produces 0.0 for a term whose true weight is below $10^{-323}$ — a term that could not have affected the average anyway. The asymmetry is the whole reason the max-shift works: it converts the dangerous failure (overflow of large terms) into the harmless one (underflow of negligible terms).

> **Misunderstanding 5 — "This Python code is FlashAttention."** No. This code is the mathematical recurrence that FlashAttention is built on, written as a CPU teaching loop. Real FlashAttention adds GPU tiling, SRAM management, IO-aware scheduling, and a backward pass. Confusing the recurrence with the kernel is like confusing the definition of a weighted average with a database that computes one.

<a name="chapter-section-10"></a>

## 10. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of deriving a formula by hand before trusting code that implements it.

### Q1 · Beginner: compute by hand

**Question.** Scores $[1000, 999]$, values $[2, 4]$. Compute the stable output step by step, and explain why the naive computation fails.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The naive computation evaluates $\exp(1000)$ directly. In Python, `math.exp(1000)` raises `OverflowError`, because $\exp(x)$ exceeds the largest finite 64-bit float once $x$ passes about $709.78$. In NumPy it returns `inf`, and the weights become `inf / inf = nan`. Either way there is no answer.

The stable computation shifts by the maximum $m = 1000$. The shifted exponentials are $\exp(0) = 1$ and $\exp(-1) \approx 0.3679$. The normalizer is $z = 1 + 0.3679 = 1.3679$. The weights are $w_1 = 1 / 1.3679 \approx 0.7311$ and $w_2 = 0.3679 / 1.3679 \approx 0.2689$. The output is $o = 0.7311 \times 2 + 0.2689 \times 4 \approx 2.5379$.

**Answer.** $2.5378828427399904$.

**What this teaches.** Softmax depends only on score differences. Shifting by the maximum preserves every difference exactly while moving every exponential argument to at most 0. The fix is algebra, not approximation.

</details>

### Q2 · Calculation: a new maximum arrives

**Question.** After the two items above, a third item arrives with score $1001$ and value $3$. Update the state $(m, z, u)$ by hand and compute the new output. Then verify against the direct stable computation.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The old state is $(m, z, u) = (1000, 1.3679, 3.4715)$. The new maximum is $m' = \max(1000, 1001) = 1001$. The rescale factor is $\exp(m - m') = \exp(-1) \approx 0.3679$. The new sum is $z' = 1.3679 \times 0.3679 + \exp(0) = 0.5032 + 1 = 1.5032$. The new numerator is $u' = 3.4715 \times 0.3679 + 1 \times 3 = 1.2771 + 3 = 4.2771$. The output is $u' / z' = 4.2771 / 1.5032 \approx 2.8453$.

Direct check: the shifted exponentials relative to $m' = 1001$ are $\exp(-1) \approx 0.3679$, $\exp(-2) \approx 0.1353$, and $\exp(0) = 1$. Their sum is $1.5032$. The numerator is $0.3679 \times 2 + 0.1353 \times 4 + 1 \times 3 = 0.7358 + 0.5413 + 3 = 4.2771$. Same numbers, same answer.

**Answer.** State $(1001, 1.5032, 4.2771)$, output $2.8453021021155824$.

**What this teaches.** The rescale factor converts old terms to the new scale exactly. You never need to revisit the old items; the state already contains everything about them, in rescaled form.

</details>

### Q3 · Coding: implement and test the guards

**Question.** Implement `attention(pairs)` from scratch, then write tests for the empty input, a non-finite score, and a dimension mismatch.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The implementation is the recurrence from Section 4 with the validation from [solution.py](solution.py). The key test technique is the same as in Lesson 06: assert that the right error is raised, and assert the exact output on the worked example.

```python
import math
from solution import attention

assert attention([(1000, [2]), (1000, [4])]) == [3.0]
assert abs(attention([(1000, [2]), (999, [4])])[0] - 2.5378828427399904) < 1e-12

for bad in ([], [(float("nan"), [1])], [(1, [1]), (2, [1, 2])]):
    try:
        attention(bad)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")
```

Trace the first assertion: equal scores give equal weights, so the output is the plain average $(2 + 4) / 2 = 3$. The second is the worked example. The loop tests three failures: empty input raises `"empty input"`, a `nan` score raises `"invalid score or value"`, and values of length 1 then 2 raise `"dimension mismatch"`. Each `try/except/else` turns "no error was raised" into a test failure — without the `else`, a silently passing call would look like a passing test.

**What this teaches.** Guards are part of the contract, not decoration. A streaming routine that returns `nan` instead of raising has failed just as surely as one that returns the wrong number — more so, because the failure is silent.

</details>

### Q4 · Intermediate: merge associativity

**Question.** Prove that block merging is associative in exact arithmetic, then verify it numerically and explain why the numerical check needs a tolerance.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Take three blocks $A$, $B$, $C$ with maxima $m_A$, $m_B$, $m_C$. Merging $A$ and $B$ first gives maximum $\max(m_A, m_B)$, then merging with $C$ gives $\max(m_A, m_B, m_C)$. Merging $B$ and $C$ first gives the same final maximum. For the sums: every term $\exp(s_i - m_A)$ in block $A$ is multiplied by $\exp(m_A - m')$ exactly once on either path, where $m' = \max(m_A, m_B, m_C)$ is the global maximum, so both paths produce $\sum_i \exp(s_i - m')$ and $\sum_i \exp(s_i - m') v_i$. The states are identical in exact arithmetic.

Numerically, run the check from [research.py](research.py):

```python
a, b, c = state([(100, 2)]), state([(99, 4)]), state([(101, 3)])
x, y = merge(merge(a, b), c), merge(a, merge(b, c))
assert math.isclose(x[2] / x[1], y[2] / y[1], abs_tol=1e-12)
```

Both orders give output $2.8453021021155824$. The tolerance $10^{-12}$ is needed because floating-point addition rounds after every operation, and the two orders round different intermediate sums. The tolerance bounds roundoff; it does not paper over a mathematical difference, because in exact arithmetic the difference is zero.

**What this teaches.** Associativity is what licenses parallel reduction. The tolerance in the test is a statement about floating-point arithmetic, and writing it down explicitly is part of the experiment's honesty.

</details>

### Q5 · Expert: design the production experiment

**Question.** How would you establish that a tiled attention implementation is correct and fast enough to replace the dense implementation?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Correctness first, on fixed seeds and fixed inputs: compare the tiled implementation against a dense stable softmax over random scores (including extreme ranges like $[-1000, 1000]$), vector values, and all merge orders (sequential, reversed, balanced tree). Report the maximum absolute error and the dtype. Define the all-masked-row policy explicitly and test it.

Then, and only then, measure speed — with a real kernel, warm-up runs, synchronized timing, and measured peak memory, on fixed shapes and dtypes. Report time and memory separately: a kernel can be faster in time but worse in memory, or the reverse.

**Limits.** This chapter's Python recurrence establishes the mathematics, not hardware performance. Operation counts in a Python loop say nothing about GPU kernel time, which depends on tiling, SRAM usage, occupancy, and memory bandwidth. Any speed claim without a measured kernel is a hypothesis, not a result. State the limits alongside the numbers.

</details>

<a name="chapter-section-11"></a>

## 11. Summary and next step

The chapter in six sentences.

Softmax is a weighted average whose naive form overflows, because $\exp(1000)$ exceeds the largest finite float — but softmax depends only on score differences, so shifting every score by the maximum $m$ preserves the weights exactly while keeping every exponential argument at most zero. A streaming routine keeps just three pieces of state, $(m, z, u)$, and repairs them with the rescale factor $\exp(m - m')$ whenever a new maximum arrives, so the answer $u / z$ stays exact after every item while the memory stays $O(d)$.

Blocks carry the same state and merge by the same rescale rule, and merging is associative in exact arithmetic, which is what lets hardware reduce blocks in any order — sequentially, in reverse, or as a parallel tree. The experiment confirms it: block sizes from 1 to 1024 reproduce the reference to within $1.11 \times 10^{-16}$, and the worked example $2.5378828427399904$ is checked by hand, by code, and by the test suite.

The same recurrence, tiled across GPU SRAM, is what lets FlashAttention skip materializing the $O(n^2)$ score matrix — the matrix was scaffolding, and the state was the structure all along.

**Self-check.** Can you derive the rescale factor $\exp(m - m')$ from the requirement that old terms be re-expressed relative to the new maximum? Can you trace the state $(m, z, u)$ through three items by hand, including one that sets a new maximum? Can you explain why a $10^{-16}$ difference between merge orders is roundoff and not a bug, and why an all-masked row needs an explicit policy rather than an arithmetic accident?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 54-online-attention --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into the full block derivation and the GPU experiment design. Lesson 55 turns from computing attention to using it — the point where the weighted average stops being the whole story and becomes one operation among several.
