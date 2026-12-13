# Cosine geometry: direction, length, and why you must divide

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** L1 · **Suggested time:** 90–180 minutes with the exercises · **Prerequisites:** Lesson 09, especially retrieval

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have computed cosine similarity by hand and in code, and you will know exactly what the division by the norms removes. Second pass: Sections 5–9, then read the [deep dive](DEEP_DIVE.md) and change one variable at a time.

The mathematics in Sections 6 and 8 is the reason the code in Section 4 scales before it divides. Read them in that order and the scaling will feel earned rather than fussy.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs an angle](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the cosine](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: what does the division remove?](#chapter-section-6)
- [7. From code to geometry](#chapter-section-7)
- [8. The mathematics of the angle](#chapter-section-8)
- [9. The cost of a stable norm](#chapter-section-9)
- [10. Cosine, dot product, and Euclidean distance](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs an angle

A vector index receives an all-zero embedding. Is it orthogonal to the query, so cosine should naturally be zero?

![Three-panel example: Valid perpendicular vectors — (1,0) and (0,1) — Dot product zero, both norms nonzero / Compare with the zero vector — (1,0) and (0,0) — Zero denominator; no direction / Handle explicitly — Reject or define a convention — A fallback is not geometric cosine](../../docs/diagrams/textbook/68-mobile-example.svg)
**Figure 68.1.** A fallback is not geometric cosine.

Imagine you build a help chatbot for a small company. A customer asks how to reset the office router. Your retriever turns the question into an arrow — a list of numbers pointing in some direction — and turns every document into an arrow too. Then it asks: which document arrow points most nearly the same way as the question arrow?

That question sounds simple, and it hides a trap. Arrows have two properties: a direction and a length. Two arrows can point the same way and have wildly different lengths — one short, one a hundred times longer. Should they count as the same? A search engine that says yes is measuring direction only.

A search engine that says no is measuring direction and length together. Both answers are defensible, and they rank documents differently. This chapter is about the number that measures direction only, why it needs a division, and what breaks when the division is skipped or done carelessly.

The number is called cosine similarity. It is the dot product of two vectors divided by the product of their lengths. The division is the whole idea: it cancels the lengths and leaves the angle. A cosine of $1$ means the arrows point the same way. A cosine of $0$ means they point at right angles.

A cosine of $-1$ means they point in opposite directions. Everything in this chapter is a consequence of that one division, including the failures — the zero vector that has no direction, the overflow that breaks the lengths, and the ranking that changes when you forget to normalize.

> **Key idea.** The dot product mixes direction and length; cosine similarity divides the length away and keeps the direction. If you remember one sentence from this chapter, remember that one.

The idea is small — a dot product, two lengths, one division — and the consequences are not. The division is undefined for a zero vector, the lengths overflow for very large numbers and underflow for very small ones, and the choice between cosine and dot product decides what your retriever rewards. Each of those consequences is a section of this chapter, and each one has a number attached to it.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the norms will look like decoration, which they are not.

### vector

A vector is a list of numbers, written $\mathbf{u} = [u_1, u_2, \ldots, u_d]$, where $d$ is the dimension — the count of numbers in the list — and $u_t$ is the $t$-th number. Here a vector is an arrow: its entries say how far it reaches in each of $d$ directions. Two vectors in one computation must have the same dimension.

### dot product

The dot product of two vectors is the sum of their elementwise products. In symbols, $\mathbf{u} \cdot \mathbf{v} = \sum_{t=1}^{d} u_t v_t$, where $d$ is the dimension, $u_t$ is the $t$-th number of $\mathbf{u}$, and $v_t$ is the $t$-th number of $\mathbf{v}$. Here the dot product is large when the vectors are long and point the same way, and small or negative otherwise. It mixes direction and length in one number.

### L2 norm

The L2 norm, or length, of a vector is the square root of the sum of its squared entries. In symbols, $\|\mathbf{u}\|_2 = \sqrt{\sum_{t=1}^{d} u_t^2}$, where $d$ is the dimension and $u_t$ is the $t$-th entry. Here $\|\mathbf{u}\|_2$ is the length of the arrow, and the subscript $2$ records that the entries are squared before they are added. A vector of all zeros has norm $0$ and no direction.

### unit vector

A unit vector is a vector whose L2 norm is $1$. Any nonzero vector $\mathbf{u}$ can be turned into a unit vector by dividing by its own norm: $\hat{\mathbf{u}} = \frac{\mathbf{u}}{\|\mathbf{u}\|_2}$, where $\hat{\mathbf{u}}$ is the normalized vector, $\mathbf{u}$ is the original vector, and $\|\mathbf{u}\|_2$ is its norm. Here the hat marks the normalized version: $\hat{\mathbf{u}}$ points the same way as $\mathbf{u}$ and has length $1$.

### cosine similarity

Cosine similarity is the dot product of two vectors divided by the product of their L2 norms. In symbols, $\cos(\mathbf{u}, \mathbf{v}) = \frac{\mathbf{u} \cdot \mathbf{v}}{\|\mathbf{u}\|_2 \|\mathbf{v}\|_2}$, where $\mathbf{u} \cdot \mathbf{v}$ is the dot product and $\|\mathbf{u}\|_2$ and $\|\mathbf{v}\|_2$ are the two norms. Here $\cos(\mathbf{u}, \mathbf{v})$ is the cosine of the angle between the two arrows, and it always lies between $-1$ and $1$. The angle itself is $\theta = \arccos(\cos(\mathbf{u}, \mathbf{v}))$, where $\theta$ is the angle and $\arccos$ is the inverse cosine.

![A long arrow and a short arrow pointing the same way give different dot products, q·a = 1 and q·b = 2; divided by their lengths, both cosines are 0.7071 at 45 degrees](../../docs/diagrams/textbook/68-dot-vs-cosine.svg)
**Figure 68.2.** A long arrow and a short arrow pointing the same way give different dot products, q·a = 1 and q·b = 2; divided by their lengths, both cosines are 0.7071 at 45°.

Notice what is missing from these definitions. There is no mention of how the vectors are produced — no encoder, no training, no particular model. That is deliberate. Cosine similarity is a geometric operation: it takes vectors as given and returns a number. Where the vectors come from is a separate chapter, and the geometry does not depend on the answer.

One more distinction, because it prevents a common confusion later: **the dot product and the cosine are different numbers with different units of meaning**. The dot product grows when either vector gets longer, even if the direction never changes. The cosine does not. If you compare two dot products from vectors of different lengths, you are comparing lengths as much as directions, whether you meant to or not.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us compute cosine similarity by hand, slowly, because every later section refers back to these numbers. Take the vectors one pair at a time.

**Pair 1 — same direction, different lengths.** Let $\mathbf{u} = [3, 4]$ and $\mathbf{v} = [6, 8]$. Here the dimension is $d = 2$.

- Dot product: $\mathbf{u} \cdot \mathbf{v} = 3 \times 6 + 4 \times 8 = 18 + 32 = 50$.
- Norms: $\|\mathbf{u}\|_2 = \sqrt{3^2 + 4^2} = \sqrt{9 + 16} = \sqrt{25} = 5$, and $\|\mathbf{v}\|_2 = \sqrt{6^2 + 8^2} = \sqrt{36 + 64} = \sqrt{100} = 10$.
- Cosine: $\cos(\mathbf{u}, \mathbf{v}) = \frac{50}{5 \times 10} = \frac{50}{50} = 1$.

A cosine of $1$ means the angle is $0$: the two arrows point exactly the same way. The lengths $5$ and $10$ differ by a factor of $2$, and the cosine does not care. The normalized vectors confirm it: $\hat{\mathbf{u}} = [\frac{3}{5}, \frac{4}{5}] = [0.6, 0.8]$ and $\hat{\mathbf{v}} = [\frac{6}{10}, \frac{8}{10}] = [0.6, 0.8]$. They coincide exactly.

**Pair 2 — right angles.** Let $\mathbf{u} = [1, 0]$ and $\mathbf{v} = [0, 1]$.

- Dot product: $\mathbf{u} \cdot \mathbf{v} = 1 \times 0 + 0 \times 1 = 0$.
- Norms: $\|\mathbf{u}\|_2 = 1$ and $\|\mathbf{v}\|_2 = 1$.
- Cosine: $\cos(\mathbf{u}, \mathbf{v}) = \frac{0}{1 \times 1} = 0$.

A cosine of $0$ means the angle is $90^\circ$: the arrows are perpendicular, sharing nothing. A zero dot product is the only way to get a zero cosine, and it means the two vectors have no component in common.

**Pair 3 — the ranking trap.** Let the query be $\mathbf{q} = [1, 0]$, and two documents $\mathbf{a} = [1, 1]$ and $\mathbf{b} = [2, 2]$.

- Dot products: $\mathbf{q} \cdot \mathbf{a} = 1 \times 1 + 0 \times 1 = 1$, and $\mathbf{q} \cdot \mathbf{b} = 1 \times 2 + 0 \times 2 = 2$.
- Norms: $\|\mathbf{q}\|_2 = 1$, $\|\mathbf{a}\|_2 = \sqrt{1^2 + 1^2} = \sqrt{2} \approx 1.4142$, and $\|\mathbf{b}\|_2 = \sqrt{2^2 + 2^2} = \sqrt{8} \approx 2.8284$.
- Cosines: $\cos(\mathbf{q}, \mathbf{a}) = \frac{1}{1 \times 1.4142} \approx 0.7071$, and $\cos(\mathbf{q}, \mathbf{b}) = \frac{2}{1 \times 2.8284} \approx 0.7071$.

The dot products rank $\mathbf{b}$ above $\mathbf{a}$, $2$ against $1$. The cosines tie them at $0.7071$, an angle of $45^\circ$ each. The two documents point the same way — $\mathbf{b}$ is just $\mathbf{a}$ stretched by a factor of $2$ — so the cosine correctly says they are equally good matches in direction, while the dot product rewards $\mathbf{b}$ for being longer. Which ranking is right depends on whether length means anything, and Section 6 takes that question apart.

**Pair 4 — three dimensions.** Let $\mathbf{u} = [1, 2, 3]$ and $\mathbf{v} = [4, 5, 6]$.

- Dot product: $\mathbf{u} \cdot \mathbf{v} = 1 \times 4 + 2 \times 5 + 3 \times 6 = 4 + 10 + 18 = 32$.
- Norms: $\|\mathbf{u}\|_2 = \sqrt{1 + 4 + 9} = \sqrt{14} \approx 3.7417$, and $\|\mathbf{v}\|_2 = \sqrt{16 + 25 + 36} = \sqrt{77} \approx 8.7750$.
- Cosine: $\cos(\mathbf{u}, \mathbf{v}) = \frac{32}{3.7417 \times 8.7750} = \frac{32}{32.8329} \approx 0.9746$.

A cosine of $0.9746$ means the angle is about $12.93^\circ$: the two arrows point nearly the same way in three dimensions, just as the formula works in two. The dimension $d$ changes the arithmetic, not the idea.

Three things in these examples deserve attention.

First, **the cosine is scale-invariant for positive scaling**. Doubling a vector doubles its norm and doubles its dot products with everything, and the two doublings cancel in the division. Section 6 proves it in general; Pair 1 and Pair 3 are the numbers that make the proof feel true.

Second, **the cosine is bounded, and the bound is informative**. It always lies between $-1$ and $1$, because the dot product can never exceed the product of the norms — that is the Cauchy–Schwarz inequality, and Section 8 states it. A cosine near $1$ means nearly the same direction, a cosine near $0$ means nearly unrelated, and a cosine near $-1$ means nearly opposite. The number carries its own scale: no calibration table is needed to read it.

Third, **the angle is the human-readable form of the cosine**. A cosine of $0.7071$ is $45^\circ$. A cosine of $0.6$ is about $53.13^\circ$. A cosine of $0.9746$ is about $12.93^\circ$. When you report a similarity to a human, give the angle alongside the cosine: degrees are easier to feel than a decimal between $-1$ and $1$.

<a name="chapter-section-4"></a>

## 4. Building the cosine

Here is the complete teaching implementation. It is short, and you should read every line of it, because there is nothing else hiding behind it — no index, no model, no hidden state.

```python
def cosine(u,v):
    import math
    if not u or len(u)!=len(v) or not all(math.isfinite(x) for x in (*u,*v)):
        raise ValueError("invalid vectors")
    a=max(map(abs,u));b=max(map(abs,v))
    if not a or not b:raise ValueError("zero vector")
    x=[z/a for z in u];y=[z/b for z in v]
    return max(-1.,min(1.,sum(i*j for i,j in zip(x,y))/(math.hypot(*x)*math.hypot(*y))))
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause checks the inputs before any arithmetic happens. `if not u or len(u)!=len(v) or not all(math.isfinite(x) for x in (*u,*v))` rejects three kinds of bad input: here `not u` means the first vector is empty, `len(u)!=len(v)` means the two vectors have different dimensions, and `not all(math.isfinite(x) for x in (*u,*v))` means some entry is an infinity or a `NaN`, because a single non-finite number would silently poison the dot product and both norms. Anything failing these checks raises `ValueError("invalid vectors")` before a number is ever returned.

The next two lines are the heart of the implementation, and they are the reason this chapter exists. `a=max(map(abs,u));b=max(map(abs,v))` computes the largest absolute entry of each vector: here $a$ is the scale of $\mathbf{u}$ and $b$ is the scale of $\mathbf{v}$. `if not a or not b:raise ValueError("zero vector")` rejects a vector whose largest entry is $0$ — which means every entry is $0$ — because a zero vector has no direction, and its cosine is undefined, not zero.

Then `x=[z/a for z in u];y=[z/b for z in v]` divides each vector by its own largest entry: here $\mathbf{x}$ is $\mathbf{u}$ scaled so its largest entry is $1$, and $\mathbf{y}$ is $\mathbf{v}$ scaled the same way. The scaling is the numerical trick of the whole function, and Section 5 explains what it protects against.

The last line computes the cosine from the scaled vectors. `sum(i*j for i,j in zip(x,y))` is the dot product $\mathbf{x} \cdot \mathbf{y}$ of the scaled vectors. `math.hypot(*x)` and `math.hypot(*y)` are the norms $\|\mathbf{x}\|_2$ and $\|\mathbf{y}\|_2$, computed by a routine that is itself careful about overflow. The division gives $\frac{\mathbf{x} \cdot \mathbf{y}}{\|\mathbf{x}\|_2 \|\mathbf{y}\|_2}$, which equals $\frac{\mathbf{u} \cdot \mathbf{v}}{\|\mathbf{u}\|_2 \|\mathbf{v}\|_2}$ exactly, because scaling $\mathbf{u}$ by $\frac{1}{a}$ and $\mathbf{v}$ by $\frac{1}{b}$ divides both the numerator and the denominator by $ab$, and the two cancel.

Finally `max(-1.,min(1.,...))` clamps the result into $[-1, 1]$: here the clamp guards against floating-point rounding that can produce $1.0000000000000002$ for two identical directions, a value that is mathematically impossible and would break any later call to $\arccos$.

### Trying it with the worked examples

Run the Section 3 examples through the function and check that the answers match your hand computation:

```python
assert cosine([3,4],[6,8]) == 1
assert cosine([1,0],[0,1]) == 0
assert abs(cosine([1e300,1e300],[1,1]) - 1) < 1e-12
```

The first assertion is Pair 1: same direction, cosine exactly $1$. The second is Pair 2: perpendicular, cosine exactly $0$. The third is the extreme-magnitude case from Section 5: the vectors $[10^{300}, 10^{300}]$ and $[1, 1]$ point the same way, and the function returns $0.9999999999999998$ — within $10^{-12}$ of $1$, but not exactly $1$, because the scaled computation rounds.

That tiny gap is honest: it says the arithmetic is approximate, and the clamp keeps the approximation inside the legal range. These assertions are the contract, written as checks. Run them with `python scripts/check.py 68-cosine-geometry --exercise`.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A function that only works when the inputs are clean is a demo. The interesting part of the design is the failure modes, because a real retriever meets far more confusing inputs than clean ones. There are five failure modes in this chapter, and one silent danger outside the code.

**Zero vector.** A vector of all zeros has no direction, so its cosine is undefined. The lab raises `ValueError("zero vector")`. Here the formula would divide by zero, since $\|\mathbf{0}\|_2 = 0$, and there is no number that makes the division meaningful. The test in [test_lab.py](test_lab.py) checks exactly this: `cosine([0],[1])` must raise `ValueError`.

Note the choice the lab does not make: it does not return $0$ for a zero vector, because $0$ is a meaningful cosine — perpendicular — and returning it would conflate "no direction" with "perpendicular". An undefined value must fail loudly, not masquerade as a measured one.

**Length mismatch and non-finite values.** Vectors of different lengths, and vectors containing an infinity or a `NaN`, all raise `ValueError("invalid vectors")`. Here a mismatched `zip` would silently truncate to the shorter vector, computing a cosine over fewer dimensions and returning a number that looks normal. A `NaN` entry would make the dot product `NaN` and the norm `NaN`, and the division would return `NaN` — a value that poisons every ranking it touches, since `NaN` compares false against everything, including itself.

The guard clause exists so that a broken caller fails loudly at the kernel, instead of quietly producing a score that sorts unpredictably.

**Overflow.** The naive norm squares every entry and adds them: for $\mathbf{u} = [10^{300}, 10^{300}]$, the squares are $10^{600}$ each, which no double-precision float can hold. In Python, `math.sqrt((1e300)**2 + (1e300)**2)` raises `OverflowError`, and in other languages the squares silently become infinity and the norm becomes infinity, so the cosine becomes $0$ divided by infinity — $0$ — for two vectors that point the same way.

The lab avoids this by scaling first: the largest entry is $10^{300}$, so the scaled vector is $[1, 1]$, its norm is $\sqrt{2} \approx 1.4142$, and the computation never squares a large number. The measured result is $0.9999999999999998$, not exactly $1$, and Section 4 already said why that gap is honest rather than a bug.

**Underflow.** The same failure happens at the other end of the scale. For $\mathbf{u} = [10^{-200}, 10^{-200}]$, the naive squares are $10^{-400}$ each, which underflows to $0.0$ in double precision, so the naive norm is $0$ and the cosine divides by zero — for a perfectly ordinary vector. The lab's scaling handles it the same way: the largest entry is $10^{-200}$, the scaled vector is $[1, 1]$, and the measured result is again $0.9999999999999998$ against $[1, 1]$.

Scaling once, by the largest entry, protects both ends of the scale with one line of code.

**Rounding past the bound.** Even with scaling, floating-point arithmetic can return a cosine slightly outside $[-1, 1]$, such as $1.0000000000000002$ for two identical directions. The lab clamps the result with `max(-1.,min(1.,...))`. Here the clamp is not cosmetic: the inverse cosine $\arccos$ is undefined outside $[-1, 1]$, so an unclamped $1.0000000000000002$ would crash any code that converts the cosine back to an angle. The clamp enforces a mathematical fact — the cosine cannot exceed $1$ — that the arithmetic can only approximate.

> **Common mistake.** Computing the norm as `sqrt(sum(x*x))` and calling it done. That line overflows above $10^{154}$ and underflows below $10^{-154}$, in both cases for vectors that are geometrically unremarkable. Use the scale-then-norm pattern from Section 4, or a library routine such as `math.hypot`, which does the scaling internally. The naive formula is correct mathematics and broken arithmetic.

**The silent danger: the vectors are the score.** Nothing in this chapter's code checks whether the vectors mean anything. If the encoder maps every document to nearly the same direction, every cosine will be near $1$, and the ranking will be decided by rounding noise. If the encoder's lengths carry the real signal — a confident document gets a longer vector — then cosine throws that signal away, and the ranking will be worse than a dot product's.

A kernel measures geometry. It does not measure whether the geometry is any good. That is why Section 12 asks you to compare cosine and dot-product rankings on the same vectors: the comparison is where a mismatched metric shows up.

<a name="chapter-section-6"></a>

## 6. The hard question: what does the division remove?

So far we have used the formula. Now let us derive the behavior from it, because the derivation is where the division stops looking like bookkeeping and starts looking like a decision.

Start with the dot product and ask what it measures. For two vectors $\mathbf{u}$ and $\mathbf{v}$ with angle $\theta$ between them, the dot product obeys:

$$\mathbf{u} \cdot \mathbf{v} = \|\mathbf{u}\|_2 \|\mathbf{v}\|_2 \cos \theta$$

Here $\mathbf{u} \cdot \mathbf{v}$ is the dot product, $\|\mathbf{u}\|_2$ and $\|\mathbf{v}\|_2$ are the two lengths, $\theta$ is the angle between the arrows, and $\cos \theta$ is its cosine. The dot product is three things multiplied together: two lengths and one direction. If either vector doubles in length, the dot product doubles, even though the angle never changed. If the angle changes, the dot product changes too. The dot product cannot tell you which of the three factors moved.

Now divide both sides by the product of the norms:

$$\frac{\mathbf{u} \cdot \mathbf{v}}{\|\mathbf{u}\|_2 \|\mathbf{v}\|_2} = \cos \theta$$

Here the left side is exactly the definition of cosine similarity from Section 2, and the right side is the cosine of the angle. The division cancels the two lengths and leaves the direction. That is the whole derivation: cosine similarity is the dot product with the lengths divided out, and the angle is what remains.

The cancellation has a precise consequence, worth proving once. Scale $\mathbf{u}$ by a positive constant $c > 0$:

$$\cos(c\mathbf{u}, \mathbf{v}) = \frac{(c\mathbf{u}) \cdot \mathbf{v}}{\|c\mathbf{u}\|_2 \|\mathbf{v}\|_2} = \frac{c(\mathbf{u} \cdot \mathbf{v})}{c\|\mathbf{u}\|_2 \|\mathbf{v}\|_2} = \frac{\mathbf{u} \cdot \mathbf{v}}{\|\mathbf{u}\|_2 \|\mathbf{v}\|_2} = \cos(\mathbf{u}, \mathbf{v})$$

Here $c\mathbf{u}$ is the vector $\mathbf{u}$ stretched by the factor $c$, $(c\mathbf{u}) \cdot \mathbf{v} = c(\mathbf{u} \cdot \mathbf{v})$ because the dot product is linear, and $\|c\mathbf{u}\|_2 = c\|\mathbf{u}\|_2$ because $c$ is positive. The factor $c$ appears once in the numerator and once in the denominator, and it cancels. Positive scaling does not change the cosine. That is scale invariance, proved in four steps.

Now scale by a negative constant, $c = -1$:

$$\cos(-\mathbf{u}, \mathbf{v}) = \frac{(-\mathbf{u}) \cdot \mathbf{v}}{\|-\mathbf{u}\|_2 \|\mathbf{v}\|_2} = \frac{-(\mathbf{u} \cdot \mathbf{v})}{\|\mathbf{u}\|_2 \|\mathbf{v}\|_2} = -\cos(\mathbf{u}, \mathbf{v})$$

Here $-\mathbf{u}$ is the vector $\mathbf{u}$ flipped to point the opposite way, and $\|-\mathbf{u}\|_2 = \|\mathbf{u}\|_2$ because the norm ignores sign. The minus sign survives in the numerator but not in the denominator, so the cosine flips sign. A positive scaling preserves the cosine; a negative scaling negates it. The difference is the difference between stretching an arrow and reversing it, and the formula knows which one you did.

The division removes exactly the lengths, and nothing else. It does not remove the dimension, the sparsity, or the distribution of the entries. Two vectors can have cosine $1$ while differing in every entry — Pair 1 showed $[3, 4]$ and $[6, 8]$ — because the cosine only sees the direction.

And two vectors can have cosine $0$ while sharing most of their entries, if the shared parts cancel. The cosine is a summary, and like every summary it discards information. The question is never whether it discards information; it always does. The question is whether the discarded information mattered, and Section 10 is about deciding that.

> **Key idea.** The dot product is length times length times direction; the cosine is the dot product with the lengths divided out. Positive scaling cancels; negative scaling flips the sign. If you remember one paragraph from this chapter, remember that one.

![Two arrows from one dot, short u and three-times-longer 3u, plus a flipped arrow -u](../../docs/diagrams/textbook/68-scale-flip.svg)

**Figure 68.3.** Stretching u to 3u leaves the angle — and the cosine — unchanged, while flipping it to −u flips the sign of the cosine. Cosine sees direction, not length.

<a name="chapter-section-7"></a>

## 7. From code to geometry

The formula from Section 2 is a shape, and the shape is worth seeing. The cleanest view comes from unit vectors, because for unit vectors the dot product is the cosine, the Euclidean distance is a function of the cosine, and all three ways of ranking agree.

Start with the distance. For unit vectors $\hat{\mathbf{u}}$ and $\hat{\mathbf{v}}$, the squared Euclidean distance is:

$$\|\hat{\mathbf{u}} - \hat{\mathbf{v}}\|_2^2 = \|\hat{\mathbf{u}}\|_2^2 + \|\hat{\mathbf{v}}\|_2^2 - 2(\hat{\mathbf{u}} \cdot \hat{\mathbf{v}}) = 1 + 1 - 2\cos(\mathbf{u}, \mathbf{v}) = 2 - 2\cos(\mathbf{u}, \mathbf{v})$$

Here $\|\hat{\mathbf{u}} - \hat{\mathbf{v}}\|_2^2$ is the squared distance between the two unit vectors, $\|\hat{\mathbf{u}}\|_2^2 = 1$ and $\|\hat{\mathbf{v}}\|_2^2 = 1$ because both are unit vectors, and $\hat{\mathbf{u}} \cdot \hat{\mathbf{v}} = \cos(\mathbf{u}, \mathbf{v})$ because the dot product of unit vectors is their cosine. The middle step expands the squared distance: the cross term is $-2$ times the dot product, and the two squared norms are each $1$. The result is one line that ties three ideas together: distance, dot product, and cosine are the same geometry in three notations.

Check the identity on numbers you can feel. Take $\hat{\mathbf{u}} = [1, 0]$ and $\hat{\mathbf{v}} = [0, 1]$: the cosine is $0$, so the formula gives $2 - 2 \times 0 = 2$. Directly, the difference is $[1, -1]$, and its squared norm is $1^2 + (-1)^2 = 2$. They agree.

Take $\hat{\mathbf{u}} = [1, 0]$ and $\hat{\mathbf{v}} = [0.6, 0.8]$: the cosine is $0.6$, so the formula gives $2 - 2 \times 0.6 = 0.8$. Directly, the difference is $[0.4, -0.8]$, and its squared norm is $0.4^2 + (-0.8)^2 = 0.16 + 0.64 = 0.8$. They agree again. And for identical unit vectors the cosine is $1$, the formula gives $2 - 2 = 0$, and the distance is $0$ — the same point on the sphere.

Now the ranking consequence. For unit vectors, the dot product equals the cosine, and the squared distance equals $2 - 2\cos$. So ranking documents by descending cosine is the same as ranking by descending dot product, and the same as ranking by ascending Euclidean distance. All three orders agree, because all three are monotone functions of the same number.

That is the ranking equivalence, and it holds only under normalization. For unnormalized vectors it fails: Pair 3 showed the dot product ranking $\mathbf{b}$ above $\mathbf{a}$ while the cosine tied them, and the Euclidean distance would rank them differently again, because $\|\mathbf{q} - \mathbf{a}\|_2^2 = 1$ while $\|\mathbf{q} - \mathbf{b}\|_2^2 = 5$. The three scorers agree only when the lengths are fixed, and normalization is what fixes them.

Two geometric facts follow from this section, and they are worth memorizing:

- **Unit vectors live on a sphere, and cosine is closeness on that sphere.** A cosine of $1$ means the same point, a cosine of $0$ means a quarter-turn apart, and a cosine of $-1$ means the opposite point. The squared distance $2 - 2\cos$ is the straight-line distance through the sphere, and it runs from $0$ to $4$.
- **Normalization is what makes scorers interchangeable.** If you normalize every vector once, at index time, then dot product, cosine, and Euclidean distance all rank the same way, and you can use whichever your index supports fastest. If you do not normalize, the three disagree, and the choice between them is a modeling decision, not an implementation detail.

<a name="chapter-section-8"></a>

## 8. The mathematics of the angle

Everything so far has been about computing the cosine. Now step back and derive the two properties that make it trustworthy: it always lies between $-1$ and $1$, and it is $1$ exactly when the vectors point the same way.

Start with the bound. The Cauchy–Schwarz inequality says that for any two vectors:

$$|\mathbf{u} \cdot \mathbf{v}| \leq \|\mathbf{u}\|_2 \|\mathbf{v}\|_2$$

Here $|\mathbf{u} \cdot \mathbf{v}|$ is the absolute value of the dot product, and $\|\mathbf{u}\|_2 \|\mathbf{v}\|_2$ is the product of the two norms. The inequality says the dot product can never exceed the product of the lengths: the most aligned two vectors can be is fully aligned, and then the dot product equals the product of the lengths exactly. Dividing both sides by the positive number $\|\mathbf{u}\|_2 \|\mathbf{v}\|_2$ gives:

$$-1 \leq \frac{\mathbf{u} \cdot \mathbf{v}}{\|\mathbf{u}\|_2 \|\mathbf{v}\|_2} \leq 1$$

Here the middle term is exactly the cosine similarity. So $-1 \leq \cos(\mathbf{u}, \mathbf{v}) \leq 1$ for every pair of nonzero vectors, with no assumption about the dimension, the entries, or the encoder. The clamp in Section 4 enforces a fact the mathematics already guarantees; the arithmetic can only approximate it, and the clamp repairs the approximation.

Now the equality case. The cosine equals $1$ exactly when the dot product equals the product of the norms, which happens exactly when the vectors are positive multiples of each other: $\mathbf{v} = c\mathbf{u}$ for some $c > 0$. Here $c$ is a positive stretching factor, and $c > 0$ is what keeps the direction the same.

Pair 1 is the example: $[6, 8] = 2 \times [3, 4]$, with $c = 2$, and the cosine is exactly $1$. The cosine equals $-1$ exactly when $\mathbf{v} = c\mathbf{u}$ for some $c < 0$: the vectors are negative multiples, pointing in opposite directions. And the cosine equals $0$ exactly when the dot product is $0$: the vectors are perpendicular, sharing no component.

![Three pairs of arrows from the same dot: same direction with cos = 1, opposite ways with cos = −1, right angle with cos = 0](../../docs/diagrams/textbook/68-three-pairs.svg)
**Figure 68.4.** Three pairs of arrows from the same dot: one pair pointing the same way, cos = 1; one pair pointing opposite ways, cos = −1; one pair at a right angle, cos = 0.

One more derivation, because it connects the cosine to something you already know. The law of cosines for a triangle with sides $\|\mathbf{u}\|_2$, $\|\mathbf{v}\|_2$, and $\|\mathbf{u} - \mathbf{v}\|_2$ says:

$$\|\mathbf{u} - \mathbf{v}\|_2^2 = \|\mathbf{u}\|_2^2 + \|\mathbf{v}\|_2^2 - 2\|\mathbf{u}\|_2 \|\mathbf{v}\|_2 \cos \theta$$

Here $\theta$ is the angle between the two vectors, and $\cos \theta$ is its cosine. Expand the left side directly: $\|\mathbf{u} - \mathbf{v}\|_2^2 = \|\mathbf{u}\|_2^2 + \|\mathbf{v}\|_2^2 - 2(\mathbf{u} \cdot \mathbf{v})$. Comparing the two expressions, the $\|\mathbf{u}\|_2^2 + \|\mathbf{v}\|_2^2$ terms cancel, and what remains is $\mathbf{u} \cdot \mathbf{v} = \|\mathbf{u}\|_2 \|\mathbf{v}\|_2 \cos \theta$ — the identity from Section 6. The cosine similarity is the law of cosines, rearranged. The geometry you learned for triangles is the geometry of embeddings, with the same formula and the same meaning.

One more property, because it prevents a common error: cosine similarity is **not** a probability, a percentage, or a calibrated confidence. A cosine of $0.9$ does not mean the document is $90\%$ relevant, and a cosine of $0.5$ does not mean it is half relevant. The number measures an angle, and angles need a threshold chosen on labeled data before they mean anything about relevance.

Report the cosine, report the threshold, and report how the threshold was chosen — the three together are a claim, and the cosine alone is not.

<a name="chapter-section-9"></a>

## 9. The cost of a stable norm

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what a stable norm costs, and what an unstable one silently destroys.

Computing the cosine costs time proportional to the dimension: one pass to find the largest entry, one pass to scale, one pass for the dot product, and one pass inside `math.hypot` for the norms. In symbols, the cost is $O(d)$ per pair, where $d$ is the dimension and $O(d)$ means the work grows linearly with $d$.

For $d = 1{,}024$ and $1{,}000{,}000$ candidate documents, that is about $10^9$ elementary steps — a billion — which is why production systems do not score every document with a fresh cosine. They normalize once at index time, store unit vectors, and score with a single dot product per pair, because for unit vectors the dot product is the cosine and the norms never need recomputing.

The scaling trick of Section 4 is for the single computation; the system-level trick is to pay the normalization once, not once per query.

The stability arithmetic is worth doing once, concretely. The largest double-precision float is about $1.8 \times 10^{308}$. A naive norm squares its entries first, so it overflows when any entry exceeds about $10^{154}$ — because $(10^{154})^2 = 10^{308}$, and two such squares exceed the maximum. The scaled computation never squares anything larger than $1$, so it works up to the largest representable entry.

At the small end, the smallest normal double is about $2.2 \times 10^{-308}$, and a naive norm underflows when the entries fall below about $10^{-154}$ — because $(10^{-154})^2 = 10^{-308}$, at the edge of representability, and smaller squares become $0$. The scaled computation divides by the largest entry first, so the squares are always near $1$.

One line of scaling buys about $150$ orders of magnitude of extra range in both directions, for the price of one extra pass over the vector.

Quantization is the same story at a smaller scale, and it deserves a warning rather than a number. Production indexes often store vectors rounded to one byte per entry instead of eight, to save room. Rounding moves each vector by a little, and the cosine moves by a little too — usually.

The danger is near-ties: two documents whose cosines differ by less than the rounding error can swap order after quantization, and the swap is silent, because the stored vectors look the same. This chapter does not measure that error — it depends on the encoder, the rounding scheme, and the score distribution, none of which the lab fixes — so treat it as a teaching caution, not a measured result: if your ranking has many near-ties, measure the quantization error on your own vectors before trusting the rounded index.

<a name="chapter-section-10"></a>

## 10. Cosine, dot product, and Euclidean distance

Three scorers sit on the same spectrum, and choosing between them is easier once you have seen the cosine working. They differ in one thing: what they do with length.

**Cosine similarity** divides the dot product by both norms and keeps the direction only. It is bounded between $-1$ and $1$, it is scale-invariant for positive scaling, and it is the right tool when length is noise: embeddings whose lengths vary with document length, token count, or encoder quirks, and where only the direction carries the meaning. Its weakness is the one from Section 6: it throws length away, so if length carries signal — a confident embedding, a strong match — the cosine cannot see it.

**Dot product** keeps direction and length together. It is unbounded, it grows when either vector gets longer, and it is the right tool when length carries meaning: encoders trained with a dot-product objective, where a longer vector is a deliberate statement of confidence or importance. Its weakness is the mirror image: when length is noise, the dot product rewards long vectors for being long, and Pair 3 showed a stretched copy outranking the original by $2$ to $1$ on the strength of length alone.

The choice between dot product and cosine is a choice about the encoder's training contract, and the contract must be read, not guessed.

**Euclidean distance** measures the straight-line gap between the vectors, $\|\mathbf{u} - \mathbf{v}\|_2$, and smaller is closer. It mixes direction and length in a third way: two vectors can be far apart because they point differently or because one is much longer, and the distance does not say which. It is the right tool when the vectors live in a space where the gap itself is meaningful — clustered embeddings, prototype comparison — and the wrong tool when the lengths vary for irrelevant reasons.

For unit vectors, the squared distance is $2 - 2\cos$, so the three scorers agree; for unnormalized vectors they disagree, and Section 7 showed the numbers.

| Scorer | Keeps | Bounded | Best when |
|---|---|---|---|
| Cosine similarity | Direction only | $[-1, 1]$ | Length is noise |
| Dot product | Direction and length | No | Length carries meaning |
| Euclidean distance | The gap between vectors | No, $0$ is closest | The gap itself is meaningful |

These three compose in a system, not in a single number: normalize once at index time, and the three rank the same way; skip normalization, and the choice between them is a modeling decision with measurable consequences. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Match the scorer to the encoder's contract. If the encoder was trained to make direction meaningful and length irrelevant, use cosine. If it was trained with a dot product, use the dot product. Never choose by habit, and never switch scorers without re-measuring the ranking.

The common failure is the reverse: normalizing vectors that were trained for dot product, or taking dot products of vectors that were trained for cosine, and concluding that "the retriever got worse" when the scorer broke the contract. The defense is the Section 12 experiment: rank the same documents both ways on the same vectors, and read the queries where the two rankings disagree. The disagreement is where the contract lives.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real ranking quality.

> **Misunderstanding 1 — "Cosine similarity is a percentage."** No. A cosine of $0.9$ does not mean $90\%$ similar or $90\%$ relevant. It means the angle is about $25.84^\circ$. Percentages imply a scale from nothing to everything; the cosine is a geometric quantity, and it needs a threshold chosen on labeled data before it means anything about relevance.

> **Misunderstanding 2 — "A cosine of 0 means the vectors have nothing in common."** No. A cosine of $0$ means the vectors are perpendicular: they share no component in the direction of each other. They can still share entries, share tokens, and share most of their structure, as long as the shared parts cancel in the dot product. Perpendicular is a geometric fact, not a statement about content.

> **Misunderstanding 3 — "Normalizing never hurts."** No. Normalizing throws length away. If the encoder put signal into length — confidence, importance, match strength — then normalizing deletes that signal, and the cosine ranking will be worse than the dot-product ranking. Do not normalize blindly; check whether length means anything first.

> **Misunderstanding 4 — "The naive norm formula is fine."** No. Squaring first overflows above $10^{154}$ and underflows below $10^{-154}$, for vectors that are geometrically unremarkable. The naive formula is correct mathematics and broken arithmetic. Scale first, or use `math.hypot`.

> **Misunderstanding 5 — "Cosine similarity is a probability."** No. It is the cosine of an angle, between $-1$ and $1$. It is not calibrated, it does not sum to $1$ over documents, and it cannot be read as the chance that a document is relevant. Interpreting a similarity as a probability without calibration is how confident-looking rankings get shipped with no evidence behind them.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing a cosine by hand before trusting code.

### Q1 · Beginner: same direction, different lengths

**Question.** Let $\mathbf{a} = [3, 4]$, $\mathbf{b} = [6, 8]$, and $\mathbf{q} = [1, 0]$. Here the vectors are two-dimensional, and $\mathbf{q}$ is the query. Compute $\cos(\mathbf{a}, \mathbf{q})$ and $\cos(\mathbf{b}, \mathbf{q})$, and the dot products $\mathbf{a} \cdot \mathbf{q}$ and $\mathbf{b} \cdot \mathbf{q}$.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The dot products are $\mathbf{a} \cdot \mathbf{q} = 3 \times 1 + 4 \times 0 = 3$ and $\mathbf{b} \cdot \mathbf{q} = 6 \times 1 + 8 \times 0 = 6$. The norms are $\|\mathbf{a}\|_2 = \sqrt{9 + 16} = 5$, $\|\mathbf{b}\|_2 = \sqrt{36 + 64} = 10$, and $\|\mathbf{q}\|_2 = 1$. The cosines are $\cos(\mathbf{a}, \mathbf{q}) = \frac{3}{5 \times 1} = 0.6$ and $\cos(\mathbf{b}, \mathbf{q}) = \frac{6}{10 \times 1} = 0.6$. Both are $0.6$, an angle of about $53.13^\circ$.

**Answer.** Both cosines are $0.6$; the dot products are $3$ and $6$.

**What this teaches.** The dot products rank $\mathbf{b}$ above $\mathbf{a}$, $6$ against $3$, for the sole reason that $\mathbf{b}$ is twice as long. The cosines tie them, because $\mathbf{b}$ is $\mathbf{a}$ stretched by a factor of $2$ and the cosine divides the stretch away. If you got different cosines, you probably divided by only one norm instead of both.

</details>

### Q2 · Calculation: from cosine to angle and distance

**Question.** The unit vectors $\hat{\mathbf{u}} = [1, 0]$ and $\hat{\mathbf{v}} = [0.6, 0.8]$ have cosine $0.6$. Here the vectors are unit vectors, so their norms are $1$. Compute the angle between them and their squared Euclidean distance, two ways.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The angle is $\theta = \arccos(0.6) \approx 53.13^\circ$. The squared distance from the identity is $2 - 2\cos = 2 - 2 \times 0.6 = 2 - 1.2 = 0.8$. Directly, the difference is $[1 - 0.6, 0 - 0.8] = [0.4, -0.8]$, and its squared norm is $0.4^2 + (-0.8)^2 = 0.16 + 0.64 = 0.8$. Both ways agree.

**Answer.** Angle about $53.13^\circ$, squared distance $0.8$.

**What this teaches.** For unit vectors, distance and cosine are the same geometry: $2 - 2\cos$ is the squared distance, and the angle is the inverse cosine. If the two computations disagreed, one of them would be wrong — the identity is a check you can run on any pair of unit vectors, by hand, in seconds.

</details>

### Q3 · Coding: implement and test the cosine

**Question.** Implement `cosine(u, v)` and add tests for the worked examples plus one invalid input.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): reject empty, mismatched, or non-finite inputs; scale each vector by its largest absolute entry; reject a zero vector; return the clamped dot product of the scaled vectors divided by the product of their `math.hypot` norms. The tests in [test_lab.py](test_lab.py) check the worked examples — `cosine([3,4],[6,8])` is $1$, `cosine([1,0],[0,1])` is $0$, and `cosine([1e300,1e300],[1,1])` is approximately $1$ — plus one invalid input: `cosine([0],[1])` must raise `ValueError`, because the first vector is the zero vector and has no direction. Add a second invalid-input test of your own:

```python
def test_mismatched_lengths(self):
    with self.assertRaises(ValueError):
        cosine([1, 2], [1])
```

**What this teaches.** The guard clause is part of the contract, not decoration. A test that only checks correct values cannot catch an implementation that divides by zero on a zero vector, truncates a mismatched `zip`, or returns `NaN` for a non-finite entry. Negative tests — tests that something *must* fail — are how you prove the guard works.

</details>

### Q4 · Intermediate: the ranking that changes

**Question.** The query is $\mathbf{q} = [1, 0]$, document $\mathbf{a} = [1, 1]$, document $\mathbf{b} = [2, 2]$. Here $\mathbf{b}$ is $\mathbf{a}$ stretched by a factor of $2$. Compute the dot-product ranking and the cosine ranking, and explain which one changes if the encoder's lengths are noise.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The dot products are $\mathbf{q} \cdot \mathbf{a} = 1$ and $\mathbf{q} \cdot \mathbf{b} = 2$, so the dot product ranks $\mathbf{b}$ first. The cosines are both $\frac{1}{\sqrt{2}} \approx 0.7071$: $\cos(\mathbf{q}, \mathbf{a}) = \frac{1}{1 \times 1.4142} \approx 0.7071$ and $\cos(\mathbf{q}, \mathbf{b}) = \frac{2}{1 \times 2.8284} \approx 0.7071$, so the cosine ties them. Verify with code: `cosine([1,0],[1,1])` and `cosine([1,0],[2,2])` both return $0.7071067811865475$.

**Answer.** Dot product ranks $\mathbf{b}$ above $\mathbf{a}$; cosine ties them at $0.7071$.

**What this teaches.** The dot-product ranking rewards $\mathbf{b}$ purely for being longer. If the lengths are noise — if $\mathbf{b}$ is long because its document is long, not because it matches better — then the dot-product ranking is wrong and the cosine ranking is right. If the lengths carry signal, the reverse holds. The ranking cannot be judged without knowing what the lengths mean.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish whether cosine or dot product is the right scorer for your embeddings, rather than assuming one?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a labeled corpus and one set of embeddings, so the comparison measures the scorer and not the encoder. Rank the same documents with cosine similarity and with raw dot product, and report recall and nDCG from Lesson 24 on the same qrels for both, so the comparison is in retrieval quality and not in raw score size.

Add the edge cases to the test set: unit-normalized vectors, opposite and perpendicular vectors, zero vectors, and extreme magnitudes such as $10^{300}$ and $10^{-200}$, checking that the stable norm returns the same cosine as the exact computation on small cases. Simulate low-bit rounding on a copy of the vectors and count how many near-ties change order, reporting the score error alongside the retrieval numbers.

Test the scale invariance directly: multiply a document vector by $2$ and by $-1$ and confirm the cosine is unchanged and then negated.

**Limits.** A frozen corpus establishes agreement with past judgments, not truth about the collection, and the experiment shows which scorer ranks better on these embeddings, not which scorer is right in general. A different encoder, a different normalization at training time, or a drifted collection can reverse the verdict. The quantization simulation is a teaching approximation, not a measurement of any production index. State these limits in the report, alongside the results, and do not present offline numbers as evidence about a live system.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

The dot product mixes direction and length, and cosine similarity divides the length away: $\cos(\mathbf{u}, \mathbf{v}) = \frac{\mathbf{u} \cdot \mathbf{v}}{\|\mathbf{u}\|_2 \|\mathbf{v}\|_2}$, so a cosine of $1$ means the same direction, $0$ means perpendicular, and $-1$ means opposite. Positive scaling cancels in the division and negative scaling flips the sign, which is why $[3, 4]$ and $[6, 8]$ have cosine $1$ while $[1, 0]$ and $[2, 2]$ tie at $0.7071$ under cosine and rank $2$ to $1$ under dot product.

For unit vectors the squared distance is $2 - 2\cos$, so cosine, dot product, and Euclidean distance all rank the same way — and only for unit vectors. The naive norm overflows above $10^{154}$ and underflows below $10^{-154}$, and one line of max-absolute scaling protects both ends, which is why the lab returns $0.9999999999999998$ instead of crashing on $[10^{300}, 10^{300}]$.

The zero vector has no direction and must fail loudly, and the clamp keeps floating-point rounding inside $[-1, 1]$ so the angle stays computable. And the choice between cosine and dot product is a choice about the encoder's contract: use cosine when length is noise, use the dot product when length carries meaning, and never switch without re-measuring the ranking.

**Self-check.** Can you compute a cosine by hand, without looking at the code, and say the angle in degrees? Can you explain why $[3, 4]$ and $[6, 8]$ have cosine $1$, why the dot product ranks $[2, 2]$ above $[1, 1]$ against $[1, 0]$, and why the naive norm fails at $10^{300}$? Can you write a new test — a zero vector, a mismatched length, an extreme magnitude — and show it failing on an incorrect implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 68-cosine-geometry --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into normalization, distance equivalence, and numerical pitfalls, with a worked counterexample where two documents tie at cosine $0.7071$ while their dot products are $1$ and $2$. Lesson 63 turns the dot product into a token-level score — the point where the geometry of this chapter meets the retrieval of MaxSim.
