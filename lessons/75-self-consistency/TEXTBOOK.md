# Self-consistency: let the model vote with itself

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 18 and 62, especially sampling (Lesson 18) and pass@k (Lesson 62)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have counted a vote by hand and in code, and you will know why the support is divided by all samples rather than by the votes cast.

Second pass: Sections 5–9, then read the [deep dive](DEEP_DIVE.md) and change one variable at a time. The mathematics in Sections 6 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the majority formula will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a vote](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the vote](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why does the majority help?](#chapter-section-6)
- [7. From code to the binomial tail](#chapter-section-7)
- [8. The mathematics of correlated errors](#chapter-section-8)
- [9. The cost of more voters](#chapter-section-9)
- [10. Self-consistency, pass@k, and best-of-N](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a vote

Five completions look different, but three express the same answer. What must happen before you count votes?

![Three-panel example: Extract and normalize — “4”, “ 4 ”, “4” → 4 — Avoid splitting equivalent votes / Abstain on invalid output — Three votes for 4, one for 5 — One sample could not be parsed / Keep the original denominator — 4 wins with support 3/5 — Support does not guarantee correctness](../../docs/diagrams/textbook/75-mobile-example.svg)
**Figure 75.1.** Support does not guarantee correctness.

Imagine you ask a model a question with a definite answer: "A shop sells 3 notebooks for 12 dollars. How much does one notebook cost?" The model reasons it out and answers "4". You ask again, with a little randomness. This time the reasoning takes a different path — it divides differently, checks its work differently — and it answers "4" again. A third time: "6". A fourth time: "4". A fifth time: it refuses to answer at all.

Five samples, three different outcomes: "4" three times, "6" once, silence once. Which answer do you ship?

The obvious answer is "4", because it appeared most often. That is self-consistency: sample several reasoning paths, normalize the final answers, and take the most common one. The method is almost embarrassingly simple, and it works surprisingly well — when it works. It works because different reasoning paths fail in different ways, so the correct answer, reached by several independent routes, outvotes any single mistake.

But the words "when it works" are doing heavy lifting. The method fails when the model fails the same way every time, when the answers cannot be compared, and when the vote is counted over the wrong denominator. This chapter is about the counting, because the counting is where the method quietly breaks.

> **Key idea.** Self-consistency is a vote, and a vote is only as good as its ballot. If "4", " 4 ", and "four" are counted as three different answers, the majority disappears. Normalize first, count second. If you remember one sentence from this chapter, remember that one.

The method needs no tests, no oracle, and no second model. That is its great advantage over pass@k, which needs to know which samples are correct, and over best-of-N, which needs a verifier to score them. Self-consistency needs only a way to say whether two answers are the same. But that "only" hides the whole difficulty: deciding that two answers are the same is a design decision, and a bad one silently destroys the vote.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the vote will look like a popularity contest.

### sample

A sample is one complete output from the model for one problem: a reasoning path plus a final answer. Here the reasoning path is the working shown, and the final answer is the short string the vote counts. Different samples may take different paths to the same answer, or the same path to different answers.

### normalized answer

A normalized answer is the final answer after a fixed, deterministic transformation: strip surrounding whitespace and fold case. Here "strip" means removing leading and trailing spaces, and "casefold" means converting to a canonical lowercase form. The strings `"2"`, `" 2 "`, and `"2"` after stripping are the same ballot; the strings `"B"` and `"b"` are the same ballot after casefolding. Normalization is declared before evaluation, never adjusted to fit the results.

### plurality

The plurality answer, or winner, is the normalized answer with the most votes. Here "most votes" means strictly more than any other answer, or tied for most with ties broken deterministically. Plurality is not a majority: a winner with 2 votes out of 5 is a plurality, not a majority. This chapter's code returns the plurality winner, and Section 8 explains why the distinction matters.

### support

Support is the winner's vote count divided by the total number of samples, including abstentions. In symbols, $\text{support} = \frac{\text{votes for winner}}{\text{total samples}}$, where the numerator counts only votes for the winner and the denominator counts every sample drawn, even the ones that abstained. A support of $0.5$ means half of all samples voted for the winner — not half of the votes cast.

### abstention

An abstention is a sample that contributes no vote: a missing answer, written `None`, or an empty or whitespace-only string. Here `None` means the model produced no final answer at all, and `""` or `"   "` means it produced only blank text. Abstentions are counted and reported, never silently dropped. A sample that abstains still counts in the denominator of support.

Notice what is missing from these definitions. There is no reasoning quality score, no confidence number, no verifier. That is deliberate. Self-consistency aggregates answers, not reasoning. It never reads the chain of thought to judge it. The vote counts final answers, and the reasoning paths matter only through the answers they produce.

One more distinction, because it prevents a common confusion later: self-consistency measures **agreement**, not **correctness**. A unanimous vote can be unanimously wrong. The vote tells you the model is consistent, and consistency is evidence for correctness only when the errors are independent. When the errors are correlated — when the model makes the same mistake down every path — the vote amplifies the mistake instead of correcting it. Section 8 makes this precise.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us count a vote by hand. Four samples, for one problem:

```python
["2", " 2 ", "3", None]
```

Here `"2"` is a plain answer, `" 2 "` is the same answer with surrounding spaces, `"3"` is a different answer, and `None` is an abstention. Walk through the counting slowly, because every later section refers back to this example.

First, normalize each sample. Strip whitespace and fold case. `"2"` stays `"2"`. `" 2 "` becomes `"2"` — the spaces were never part of the answer. `"3"` stays `"3"`. `None` has no answer to normalize; it is an abstention. After normalization there are two ballots for `"2"`, one ballot for `"3"`, and one abstention.

Second, count. The answer `"2"` has 2 votes. The answer `"3"` has 1 vote. The abstention count is 1. The total number of samples is 4.

Third, pick the winner. `"2"` has the most votes, so the winner is `"2"`. Its support is $2/4 = 0.5$: two votes out of four samples. The abstention count is 1. The function returns `("2", 0.5, 1)`: the winner, the support, and the abstentions, in that order.

![Counting ballots: 2 gets 2 votes, 3 gets 1, 1 abstains](../../docs/diagrams/textbook/75-ballot-count.svg)
**Figure 75.2.** Four samples normalize to two votes for "2", one for "3", and one abstention; the winner is "2" with support 2/4 = 0.5.

Now the details that make this example worth studying. The support is $0.5$, not $2/3$. The denominator is 4, the total number of samples, not 3, the number of votes cast. The abstention dilutes the support, and that is deliberate: a winner that convinced only half the samples is less trustworthy than a winner that convinced all of them, and the support number should show that. If the abstention were silently dropped, the support would read $2/3 \approx 0.667$, and the report would overstate the agreement.

The second detail is the tie rule. Consider two samples, `["b", "A"]`. After normalization the ballots are `"b"` and `"a"`, one vote each. There is no plurality winner by count alone, so the code breaks the tie deterministically: it picks the lexicographically smallest normalized answer, `"a"`. The function returns `("a", 0.5, 0)`.

The tie-break is arbitrary — `"a"` is not a better answer than `"b"`, it is just earlier in the alphabet — but it is deterministic: the same inputs always give the same winner, which is what a test can check and a production system can rely on.

The third detail is what normalization does not do. The strings `"2"`, `"2.0"`, and `"two"` are three different ballots after stripping and casefolding. The code will not merge them. Merging them needs a declared, domain-specific parser — a rule that says "these three spellings denote the same number" — and that parser is a separate component with its own failure modes.

The deep dive returns to this. The lesson is: **the normalizer you declare is the vote you get**. A weak normalizer splits the vote; a careless normalizer merges answers that should stay apart.

Two more runs, to fix the contract in your mind:

| Samples | Winner | Support | Abstentions |
|---|---|---|---|
| `["2", " 2 ", "3", None]` | `"2"` | 0.5 | 1 |
| `["b", "A"]` | `"a"` | 0.5 | 0 |
| `[None]` | `None` | 0.0 | 1 |
| `["x", "y", "x", "y", "z"]` | `"x"` | 0.4 | 0 |
| `["  ", "", "A"]` | `"a"` | 0.3333 | 2 |

Read the third row carefully: a single abstention gives winner `None`, support $0.0$, and 1 abstention. There is no winner when nobody votes. Read the fourth row: `"x"` and `"y"` tie at 2 votes each, and `"x"` wins the tie-break because `"x"` comes before `"y"` alphabetically. Its support is $2/5 = 0.4$. Read the fifth row: two whitespace-only samples abstain, one votes for `"a"`, and the support is $1/3 \approx 0.3333$ — one vote out of three samples, not one vote out of one.

<a name="chapter-section-4"></a>

## 4. Building the vote

Here is the complete reference implementation. It is thirteen lines long, and you should read every one of them, because there is nothing else hiding behind it — no model, no sampling loop, no hidden state.

```python
def vote(answers):
    from collections import Counter
    answers=list(answers)
    if not answers:raise ValueError("no samples")
    counts=Counter()
    abstain=0
    for a in answers:
        if a is None or isinstance(a,str) and not a.strip():abstain+=1
        elif isinstance(a,str):counts[a.strip().casefold()]+=1
        else:raise ValueError("invalid answer")
    if not counts:return None,0.,abstain
    winner=min(counts,key=lambda a:(-counts[a],a))
    return winner,counts[winner]/len(answers),abstain
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`answers=list(answers)` materializes the input into a list. The function accepts any iterable — a list, a tuple, a generator — and this line makes it concrete so it can be iterated and measured. The length of this list is the denominator of support, and it is fixed from here on.

`if not answers:raise ValueError("no samples")` rejects an empty input before any counting happens. Here "no samples" means the caller drew nothing at all. An empty vote has no winner, no support, and no meaning, and the function says so loudly instead of returning a plausible-looking `None`. The test in [test_lab.py](test_lab.py) checks this: `vote([])` must raise `ValueError`.

`counts=Counter()` and `abstain=0` set up the two tallies. The counter maps each normalized answer to its vote count. The abstention count is a plain integer, kept separate from the counter so that abstentions never compete for the win.

The loop is the heart of the function, and its condition deserves a slow reading:

```python
if a is None or isinstance(a,str) and not a.strip():abstain+=1
```

Python's `and` binds tighter than `or`, so this reads as `a is None or (isinstance(a, str) and not a.strip())`. A sample abstains if it is `None`, or if it is a string that is empty or whitespace-only after stripping. The `a.strip()` call does double duty: it tests whether anything remains, and the same strip is used for normalization in the next line.

A string like `"  "` strips to `""`, which is falsy, so it abstains. A string like `" 2 "` strips to `"2"`, which is truthy, so it votes.

The next line normalizes and counts: `elif isinstance(a,str):counts[a.strip().casefold()]+=1`. Here `strip()` removes surrounding whitespace and `casefold()` folds the case, so `"B"`, `"b"`, and `" b "` all become the ballot `"b"`. The `elif` matters: a sample that reached this line is a non-empty string, because the abstention branch already caught the empty ones. Casefold is stronger than `lower()`: it also folds characters like the German `ß` to `"ss"`, which is the right default for a ballot box that should treat spelling variants as one answer.

The `else` branch rejects anything that is neither `None` nor a string: `else:raise ValueError("invalid answer")`. A number like `2`, a float like `2.0`, or a boolean like `True` all raise here, because the function counts string ballots and cannot compare a number with a string. The guard exists so that a caller passing raw numbers fails loudly instead of getting a silently wrong vote.

After the loop, `if not counts:return None,0.,abstain` handles the all-abstain case. Here "no counts" means every sample abstained, so there is no winner. The function returns `None` as the winner, $0.0$ as the support, and the abstention count — which equals the total number of samples. Note the support is exactly $0.0$, not undefined: nobody voted, so the winner has no support, and the function says so plainly.

The last two lines pick the winner and compute the support:

```python
winner=min(counts,key=lambda a:(-counts[a],a))
return winner,counts[winner]/len(answers),abstain
```

The `min` call is doing two things at once. The key `(-counts[a], a)` sorts first by descending vote count — the minus sign flips the order, so the largest count becomes the smallest key — and then by the answer string itself, ascending. The first part finds the plurality winner.

The second part breaks ties lexicographically, which is why `["b", "A"]` returns `"a"`. The support is `counts[winner]/len(answers)`: the winner's votes divided by all samples, abstentions included. That denominator is the decision from Section 3, and it is the single most important line in the function.

### Trying it with the worked example

Run the values from Section 3 through the function and check that the answers match your hand computation:

```python
assert vote(["2", " 2 ", "3", None]) == ("2", 0.5, 1)
assert vote(["b", "A"]) == ("a", 0.5, 0)
assert vote([None]) == (None, 0.0, 1)
```

These assertions are the contract, written as checks. Note the first one: the support is $0.5$, the winner's 2 votes over all 4 samples, not over the 3 votes cast. If your implementation in [exercise.py](exercise.py) passes these, it agrees with the hand computation. Run them with `python scripts/check.py 75-self-consistency --exercise`.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A vote that only works when the ballots are clean is a demo. The interesting part of the design is the failure modes, because a sampling pipeline meets far more confusing inputs in production than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**No samples at all.** An empty input raises `ValueError("no samples")` before any counting. Here "no samples" means the caller drew nothing — not that every sample abstained, which is a different case with a different return value. The distinction matters: an empty input is a caller error, while all-abstain is a legitimate outcome that returns `(None, 0.0, n)`. Confusing the two would turn a bug in the sampling loop into a quiet `None` that looks like a measured result.

**Invalid answers.** A number, a float, a boolean, or a list element that is neither `None` nor a string raises `ValueError("invalid answer")`. Here the function counts string ballots, and a non-string ballot cannot be normalized or compared. The guard is strict on purpose: silently converting `2` to `"2"` would hide a caller that forgot to extract the final answer from a structured output, and the vote would then count answers the model never actually gave as its final answer.

**All abstentions.** When every sample abstains, the function returns `(None, 0.0, n)` where $n$ is the number of samples. Here the winner is `None`, the support is $0.0$, and the abstention count is the whole input. That is the correct answer, not a failure — but it is worth pausing on.

A vote with no ballots is not evidence for any answer, and the support of $0.0$ says exactly that. Downstream code must check for a `None` winner before using the answer, or it will treat "nobody answered" as an answer.

**Ties and the arbitrary winner.** A tie is broken lexicographically, and the winner is arbitrary in content but deterministic in behavior. Here "arbitrary" means the alphabet decides, not the evidence: `"a"` beats `"b"` because `"a"` comes first, not because it is more likely correct. With `["x", "y", "x", "y", "z"]`, the winner is `"x"` with support $0.4$, and `"y"` had exactly as many votes.

A report that quotes the winner without the support hides the tie, and a tie with support $0.4$ is a very different situation from a clear win with support $0.8$. Always report the support beside the winner, or the tie is invisible.

> **Common mistake.** Computing support over the votes cast instead of over all samples. With `["2", " 2 ", "3", None]`, the votes-cast denominator gives $2/3 \approx 0.667$ and the all-samples denominator gives $2/4 = 0.5$. The first number hides the abstention; the second prices it in. A system that drops abstentions from the denominator will report high support exactly when the model is refusing to answer, which is when high support is least trustworthy.

**The silent danger: the normalizer.** Nothing in this chapter's code checks whether the normalization is adequate for the task. Stripping and casefolding merge `"2"` and `" 2 "`, but they do not merge `"2"`, `"2.0"`, and `"two"`. If the model answers the same number in three spellings, the vote splits three ways and the true plurality disappears.

Conversely, a normalizer that is too aggressive — one that strips units, rounds numbers, or lowercases code — merges answers that should stay apart. The normalizer is a design decision with its own failure modes, and it is invisible to the vote count. Section 6 of the deep dive returns to it, because the choice of normalizer is the choice of what the vote means.

<a name="chapter-section-6"></a>

## 6. The hard question: why does the majority help?

So far we have used the vote. Now let us derive when it helps, because the derivation is where the method's limits stop looking like fine print.

Start with the simplest case: binary answers, independent samples, each correct with probability $p$. Here $p$ is the per-sample probability of being right, and "independent" means one sample's correctness tells you nothing about another's. With an odd number of samples $n$, the majority is correct when more than half the samples are correct. The probability of that is the binomial tail:

$$P(\text{majority correct}) = \sum_{j > n/2} \binom{n}{j} p^j (1-p)^{n-j}$$

Here $n$ is the number of samples, $j$ is the number of correct samples, $p$ is the per-sample success probability, $1 - p$ is the per-sample failure probability, and $\binom{n}{j}$ counts the ways to choose which $j$ samples are correct. The sum runs over all $j$ greater than $n/2$, because the majority needs strictly more than half.

Work it out for numbers you can feel. Take $p = 0.7$ and $n = 3$. The majority is correct when 2 or 3 samples are correct: $P = 3 \times 0.7^2 \times 0.3 + 0.7^3 = 0.441 + 0.343 = 0.784$. A single sample is right 70 percent of the time; the majority of three is right 78.4 percent of the time. The vote bought $0.084$.

Take $p = 0.6$ and $n = 5$. The majority needs 3, 4, or 5 correct: $P = \binom{5}{3} 0.6^3 0.4^2 + \binom{5}{4} 0.6^4 0.4 + \binom{5}{5} 0.6^5 = 0.3456 + 0.2592 + 0.07776 = 0.68256$. A single sample is right 60 percent of the time; the majority of five is right 68.256 percent of the time. The vote bought $0.08256$.

![Majority vote: 3 heads of 5 vs 2 heads of 5](../../docs/diagrams/textbook/75-majority-coins.svg)
**Figure 75.3.** Five coins with three heads give a correct majority; the same five coins with two heads give a wrong one. At p = 0.6 and n = 5 the majority is right 68.3% of the time (binomial tail, independent samples assumed).

Now the same table for a model that is worse than chance. Take $p = 0.4$ and $n = 5$: the majority is correct with probability $0.31744$. A single sample is right 40 percent of the time, and the majority of five is right only 31.744 percent of the time.

The vote made it worse. That is the Condorcet jury theorem in one line: **the majority amplifies whatever the individual tendency is**. When $p > 0.5$, more voters help. When $p < 0.5$, more voters hurt. When $p = 0.5$, the vote does nothing at all.

Watch the gain shrink as $n$ grows, for $p = 0.6$:

| $n$ | Majority correct | Gain over single sample |
|---|---|---|
| 1 | 0.6 | — |
| 3 | 0.648 | 0.048 |
| 5 | 0.68256 | 0.08256 |
| 9 | 0.73343232 | 0.13343232 |

All four values are computed from the binomial tail, not measured. The gain grows with $n$, but slowly: going from 5 to 9 voters buys $0.05087232$, less than going from 1 to 5 bought. And the gain depends sharply on $p$: with $p = 0.9$ and $n = 3$, the majority is already at $0.972$, so there is almost nothing left to gain; with $p = 0.55$ and $n = 5$, the majority is at $0.593126875$, a gain of only $0.043126875$ over the single sample. A model that is barely better than chance gains barely anything from voting.

> **Key idea.** The majority vote is a bet that the individual is better than chance and that the errors are independent. When $p > 0.5$ and the samples are independent, the vote helps, and more voters help more. When either condition fails — the model is worse than chance, or the errors are shared — the vote hurts or does nothing. No number of samples fixes a $p$ below $0.5$ or a shared mistake.

There is one more subtlety, and it is the reason the word "majority" needs care in this chapter. The formula above is for binary answers with an odd $n$, where a majority always exists. With multiple distinct answers, the code returns a plurality, and a plurality can be small: `"x"` wins `["x", "y", "x", "y", "z"]` with support $0.4$, which is not a majority of anything.

With an even $n$, a binary vote can tie 2–2, and the code's lexicographic tie-break decides. The binomial formula describes the ideal case. The code describes the real one, ties and all.

<a name="chapter-section-7"></a>

## 7. From code to the binomial tail

The formula from Section 6 has a name in probability theory, and the name is worth knowing because it connects this chapter to the Condorcet jury theorem of 1785. The theorem says: if each voter is independently correct with probability $p > 0.5$, then the probability that the majority is correct increases with the number of voters and approaches 1 as the number of voters grows. The binomial tail is the finite version of that claim.

Check the theorem's direction on the numbers from Section 6. For $p = 0.6$, the majority correctness rises from $0.6$ at $n = 1$ to $0.648$ at $n = 3$, $0.68256$ at $n = 5$, and $0.73343232$ at $n = 9$. It rises, as the theorem promises, but it rises slowly, and it is still far from 1 at $n = 9$. The theorem's limit is about infinity; the practice is about $n = 5$ or $n = 9$, where the gain is a few points, not a transformation.

The theorem also has a converse that the chapter's numbers already showed: if $p < 0.5$, the majority correctness decreases with $n$ and approaches 0. At $p = 0.4$ and $n = 5$, the majority is right $0.31744$ of the time — worse than the single sample's $0.4$. More voters do not fix a bad voter. They amplify the badness. That is why the first question about any voting system is never "how many voters" but "is each voter better than chance".

The binomial tail also gives the exact shape of the diminishing return. Each additional pair of voters adds less than the last, because the tail probability is a sum of terms that shrink as $j$ moves away from the mean. For $p = 0.6$, the jump from $n = 1$ to $n = 3$ is $0.048$; from $n = 3$ to $n = 5$ is $0.03456$; from $n = 5$ to $n = 9$ is $0.05087232$ over four added voters, or about $0.025$ per pair.

The curve bends toward its limit, and the limit for $p = 0.6$ is 1 only at infinity. In practice, the vote buys a few points for a few dollars of generation, and the honest question is whether those points are worth the cost. Section 9 prices it.

One more quantity the binomial view makes visible: the probability of a tie. With an even $n$ and binary answers, the vote can split exactly in half, and the code breaks the tie by alphabet rather than by evidence. For $p = 0.6$ and $n = 4$, the tie probability is $\binom{4}{2} 0.6^2 0.4^2 = 6 \times 0.36 \times 0.16 = 0.3456$ — more than a third of all votes end in a tie that the alphabet decides.

That is a strong argument for odd $n$ in practice: an odd number of voters cannot tie on a binary question, and the vote never has to fall back on lexicographic order. The code handles ties correctly. The better design avoids them.

<a name="chapter-section-8"></a>

## 8. The mathematics of correlated errors

Everything so far has assumed independence. Now step back and remove that assumption, because real samples are not independent, and the removal changes everything.

The assumption was: each sample is correct independently with probability $p$. Real models violate it in a specific way. A model that misunderstands a problem misunderstands it down every reasoning path: the same wrong formula, the same misread requirement, the same arithmetic slip, five times with different words. The errors share a latent cause, and a shared cause means the samples are correlated.

The extreme case makes the point cleanly. Suppose all samples share one latent outcome: either the model "gets" the problem, with probability $p$, and then every sample is correct, or it does not, with probability $1 - p$, and then every sample is wrong the same way. The majority is correct exactly when the latent outcome is correct, so the majority correctness is $p$ — no better than a single sample, no matter how large $n$ grows.

With $p = 0.7$, the majority of three is $0.784$ under independence and $0.7$ under perfect correlation. The $0.084$ gain from Section 6 evaporates entirely.

Between independence and perfect correlation lies the real world, and it can be modeled with one parameter. Let each sample's correctness be driven by a shared latent variable plus independent noise: with probability $\rho$ the samples inherit the same outcome, and with probability $1 - \rho$ they are independent. Here $\rho$ is the correlation strength, running from $0$ for full independence to $1$ for perfect correlation.

The majority correctness falls smoothly from the binomial tail at $\rho = 0$ to $p$ at $\rho = 1$. The deep dive simulates this sweep. The lesson is qualitative and worth memorizing: **correlation eats the voting gain**. The more the samples agree for the wrong reasons, the less the vote is worth.

That is also why diversity of reasoning paths matters, and why it matters more than the number of samples. Five paths that all start from the same mistaken premise are one vote, not five. Five paths that genuinely differ — different decompositions, different checks, different orders of operations — are five chances for the correct answer to appear.

The sampling temperature, the prompt variation, and the decoding strategy decide whether the pool is really five chances or one chance written five ways. The vote counts ballots. It cannot tell you whether they were independent.

The second mathematical question is plurality versus majority in the multiclass case. With three or more distinct answers, the plurality winner can hold a small share: `"x"` wins with support $0.4$ in `["x", "y", "x", "y", "z"]`. The binomial tail does not apply, because it assumes two outcomes. The multiclass plurality is weaker than the binary majority in a precise sense: the winner only needs to beat each rival individually, not to command half the votes.

A plurality of $0.4$ against two rivals at $0.4$ and $0.2$ is a tie broken by alphabet, not a consensus. When the answer space is large — free-form text, code, long explanations — the plurality can be small, the ties frequent, and the support the only number that says how much the win meant. Report it, always.

![Shared mistakes vs independent paths](../../docs/diagrams/textbook/75-shared-mistake.svg)
**Figure 75.4.** Five paths from the same wrong fork, each with its own excuse, all reach the same wrong house; five paths from different forks reach different houses, one of them correct. Correlated errors vote as one, not five.

<a name="chapter-section-9"></a>

## 9. The cost of more voters

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what extra voters cost, and what they buy.

The cost is simple: each sample costs one generation. Drawing $n = 5$ samples costs five times as much as drawing one, in tokens, time, and money. The reasoning paths are usually long — that is the point of sampling them — so the multiplier applies to the most expensive part of the output.

A vote over 9 samples costs 9 generations, and the only thing it buys is a few points of accuracy, as Section 6 measured: from $0.6$ to $0.73343232$ for $p = 0.6$, a gain of $0.13343232$ for nine times the generation cost.

The benefit is also capped by the abstention rate, and the cap is visible in the support number. Support is computed over all samples, so every abstention dilutes it. With `["  ", "", "A"]`, the support is $1/3 \approx 0.3333$ even though the only vote cast was unanimous. That dilution is information: a system whose model abstains two thirds of the time is not a system with a confident answer, and the support number should show that. A report that quotes the winner without the abstention count is hiding the denominator.

The same arithmetic governs the choice of $n$. Odd $n$ avoids binary ties, as Section 7 showed: at $p = 0.6$ and $n = 4$, more than a third of votes tie. Small $n$ — 3 or 5 — captures most of the gain for a model with $p$ well above $0.5$, because the binomial tail rises fastest early.

Large $n$ — 9, 11, 21 — buys a little more accuracy for a lot more generation, and only when the samples are actually independent. When they are correlated, the extra voters buy nothing at all, because the majority is already decided by the shared latent outcome.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a number that looks like a property of the vote — the majority gain, the support — turns out to depend on the independence of the samples and the size of the denominator, and the honest report states both. That is what aggregation engineering is: the vote gives you a winner, and the context tells you whether the win means anything.

<a name="chapter-section-10"></a>

## 10. Self-consistency, pass@k, and best-of-N

Three methods sit on the same shelf, and choosing between them is easier once you have seen the vote working. They differ in one thing: what they need to know about the samples.

**pass@k**, Lesson 62, asks whether a correct sample exists among $k$ tries. It needs a test suite or an oracle to know which samples are correct, and it reports availability: $1 - \binom{n-c}{k}/\binom{n}{k}$, where $n$ is the pool size, $c$ is the correct count, and $k$ is the tries kept. It is the ceiling: the best any selector could do on the pool. Its weakness is that it is not deployable without ground truth. Use it to learn what sampling can offer.

**Self-consistency**, this chapter, asks what the most common answer is among $k$ samples. It needs no tests and no oracle — only a normalizer that can say whether two answers are the same — and it reports the plurality winner and its support. It is deployable where pass@k is not, because it never needs to know which answer is right. Its weakness is the one Section 8 proved: correlated errors make the majority wrong with confidence, and the vote cannot detect that from the ballots alone.

**Best-of-N**, Lesson 76, asks which sample a verifier scores highest. It needs a verifier — a reward model, a test suite, or a second model — and it reports the selected sample. It is the deployable version of pass@k: pass@k is the oracle ceiling, best-of-N is what a real selector achieves, and the gap between them is the verifier's regret. Its weakness is selection bias: as $N$ grows, the verifier sees more chances to be fooled by a high-scoring wrong answer.

These three compose in a pipeline, not in competition: sample $n$ candidates, measure pass@k to learn the ceiling, then choose between majority vote and a verifier to actually pick one. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Use the vote when you have no verifier and no ground truth, and the answers can be normalized reliably. Use a verifier when you have one and its errors are different from the generator's. Measure pass@k in both cases, so you know how far your selector is from the ceiling — and whether the ceiling itself is the problem.

The common failure is the reverse: running a vote over answers that cannot be normalized — free-form text, code with different formatting, numbers in different units — and reporting the plurality as if it meant something. A vote over uncomparable ballots is not a measurement. It is a lottery with extra steps.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real deployments.

> **Misunderstanding 1 — "The majority is always right."** No. The majority amplifies the individual tendency. When each sample is correct with probability $p < 0.5$, the majority is worse than a single sample: at $p = 0.4$ and $n = 5$, the majority is right $0.31744$ of the time against the single sample's $0.4$. More voters do not fix a bad voter. They amplify the badness.

> **Misunderstanding 2 — "Unanimous means correct."** No. Unanimous means consistent, and consistency is evidence for correctness only when the errors are independent. Five samples that share one latent mistake are unanimously wrong, and the vote will report them with full support. Agreement is not accuracy. It is agreement.

> **Misunderstanding 3 — "Support is the fraction of votes cast."** No. Support is the winner's votes divided by all samples, abstentions included. With `["2", " 2 ", "3", None]`, the support is $2/4 = 0.5$, not $2/3 \approx 0.667$. A system that drops abstentions from the denominator reports high support exactly when the model is refusing to answer.

> **Misunderstanding 4 — "More samples always help."** No. More samples help when $p > 0.5$ and the errors are independent, and the gain shrinks with every added voter. Under perfect correlation, more samples help not at all: the majority stays at $p$ no matter how large $n$ grows. Sampling is not a substitute for diverse reasoning paths.

> **Misunderstanding 5 — "Normalization is a detail."** No. Normalization is the ballot. Stripping and casefolding merge `"2"` and `" 2 "`, but they do not merge `"2"`, `"2.0"`, and `"two"`. If the model answers the same number in three spellings, the vote splits three ways and the true plurality disappears. Declare the normalizer before evaluation, and test it on the answers your model actually produces.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of counting a vote by hand before trusting code.

### Q1 · Beginner: count the vote

**Question.** Samples are `["2", " 2 ", "3", None]`. What is the winner, the support, and the abstention count? Why is the support $0.5$ and not $2/3$?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Normalize first: `"2"` stays `"2"`, `" 2 "` strips to `"2"`, `"3"` stays `"3"`, and `None` abstains. Count: `"2"` has 2 votes, `"3"` has 1 vote, abstentions are 1, total samples are 4. The winner is `"2"`. The support is $2/4 = 0.5$, because the denominator is all 4 samples, abstentions included. The fraction $2/3$ would divide by the votes cast only, which hides the abstention.

**Answer.** Winner `"2"`, support $0.5$, abstentions $1$.

**What this teaches.** Normalize first, count second, and divide by all samples. The denominator is the decision that makes support honest. If you got $2/3$, you dropped the abstention from the denominator.

</details>

### Q2 · Calculation: the majority gain

**Question.** Five independent binary answers are each correct with probability $p = 0.6$. What is the probability the majority is correct? What if $p = 0.4$? Here $p$ is the per-sample success probability and $n = 5$ is the number of samples.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The majority needs 3, 4, or 5 correct. For $p = 0.6$: $\binom{5}{3} 0.6^3 0.4^2 + \binom{5}{4} 0.6^4 0.4 + \binom{5}{5} 0.6^5 = 10 \times 0.216 \times 0.16 + 5 \times 0.1296 \times 0.4 + 0.07776 = 0.3456 + 0.2592 + 0.07776 = 0.68256$. For $p = 0.4$: the same sum with $p$ and $1 - p$ swapped gives $0.31744$. Verify with code by summing the binomial tail, or check the deep dive's worked counterexample, which reports the same $0.68256$.

**Answer.** $0.68256$ for $p = 0.6$; $0.31744$ for $p = 0.4$.

**What this teaches.** The majority amplifies the individual tendency in both directions. A $p$ above $0.5$ gains from voting; a $p$ below $0.5$ loses. The first question about any voting system is whether each voter is better than chance.

</details>

### Q3 · Coding: implement and test the vote

**Question.** Implement `vote(answers)` and add tests for the worked values plus one invalid input.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): materialize the input, reject an empty list, count normalized ballots with a `Counter`, count abstentions separately, return `(None, 0.0, n)` when nobody votes, and pick the winner with `min(counts, key=lambda a: (-counts[a], a))`. The tests in [test_lab.py](test_lab.py) check `vote(["2", " 2 ", "3", None]) == ("2", 0.5, 1)`, `vote(["b", "A"]) == ("a", 0.5, 0)`, `vote([None]) == (None, 0.0, 1)`, and `vote([])` raising `ValueError`.

Add a test of your own for the invalid-answer guard: `vote([2])` must raise `ValueError`, because a number is neither `None` nor a string.

```python
def test_number_rejected(self):
    with self.assertRaises(ValueError):
        vote([2])
```

**What this teaches.** The guard clause is part of the contract, not decoration. A test that only checks correct values cannot catch an implementation that silently accepts impossible inputs. Negative tests — tests that something *must* fail — are how you prove the guard works.

</details>

### Q4 · Intermediate: the tie that the alphabet decides

**Question.** Samples are `["x", "y", "x", "y", "z"]`. What does `vote` return, and why? What would change if the tie-break were by first appearance instead of lexicographic order? Here the samples are normalized answers, and the tie-break is the rule that decides equal vote counts.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Normalize: the ballots are `"x"`, `"y"`, `"x"`, `"y"`, `"z"`. Counts are `"x": 2`, `"y": 2`, `"z": 1`. The top count is 2, shared by `"x"` and `"y"`. The key `(-counts[a], a)` sorts by descending count, then by the answer string ascending, so `"x"` wins because `"x"` comes before `"y"` alphabetically.

The support is $2/5 = 0.4$ and abstentions are 0, so the function returns `("x", 0.4, 0)`. Verify by running it: `vote(["x", "y", "x", "y", "z"])` returns `("x", 0.4, 0)`. If the tie-break were by first appearance, the winner would still be `"x"`, because `"x"` appears first in the input — but the reason would be order of arrival rather than alphabet, and shuffling the input would change the winner. The lexicographic rule is order-independent: the same ballots always give the same winner, however they arrive.

**Answer.** `("x", 0.4, 0)`. The alphabet decides the tie; first appearance would also give `"x"` here, but would make the winner depend on input order.

**What this teaches.** A tie-break must be deterministic, and deterministic is not the same as meaningful. The alphabet is arbitrary but stable. Report the support beside the winner, so a tie is visible instead of hidden.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that self-consistency actually helps on your task, rather than merely adding generation cost?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a task set with short, normalizable answers and a fixed sampling temperature. For each task, draw $n = 1, 3, 5, 9$ samples with fixed seeds, and record the first-sample accuracy, the plurality accuracy, the plurality support, the abstention rate, and the token cost at each $n$.

Then repeat with a second seed and check that the accuracy ranking across $n$ is stable. Add a correlation probe: cluster the reasoning paths by their first step, and check whether errors concentrate in one cluster — if they do, the samples are not independent, and the measured gain overstates what voting buys on new tasks. Compare the plurality against a verifier on the same pools at matched cost, and report both.

**Limits.** This experiment measures aggregation on a frozen suite with short answers, not live-model quality. Free-form answers need a declared normalizer, and the normalizer's errors become the vote's errors. Correlated samples can make the measured gain optimistic, and a macro average over easy tasks can hide failure on hard ones. State these limits in the report, alongside the results, and do not present a plurality accuracy without the support and the abstention rate beside it.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Self-consistency samples several reasoning paths, normalizes the final answers, and takes the plurality winner, with support measured over all samples including abstentions. The vote helps when each sample is better than chance and the errors are independent — at $p = 0.6$ and $n = 5$, the majority is right $0.68256$ of the time against the single sample's $0.6$ — and it hurts when $p < 0.5$ or the errors are shared, because the majority amplifies whatever the individual tendency is.

Normalization is the ballot: stripping and casefolding merge `"2"` and `" 2 "`, but not `"2"`, `"2.0"`, and `"two"`, and a weak normalizer splits the vote. Ties are broken lexicographically, which is deterministic but arbitrary, so the support must be reported beside the winner or the tie is invisible. Each extra voter costs a generation and buys less than the last, and under perfect correlation extra voters buy nothing at all. And the vote measures agreement, not correctness: a unanimous vote can be unanimously wrong.

**Self-check.** Can you count the vote for `["2", " 2 ", "3", None]` by hand and explain why the support is $0.5$? Can you compute the majority probability for $p = 0.6$ and $n = 5$ from the binomial tail? Can you explain why a tie at $n = 4$ argues for odd sample counts?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 75-self-consistency --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into correlated errors, answer normalization, and a layered experiment. Lesson 76 turns from voting over answers to scoring them with a verifier — the point where agreement stops being the only signal and a second opinion enters the room.
